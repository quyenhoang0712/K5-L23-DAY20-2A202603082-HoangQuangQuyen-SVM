"""Prepare frames, source evidence, edge cases and private QC2 without altering V4."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

from final_qc import CLIPS, MANUAL, SEED, build, frame_integrity, read_csv
from iaa_video import OVERLAP
from prelabel_acceptance import acceptance, track_index

TODO = 'TODO(người)'
V4 = Path('results/prelabel_v4')
HISTORICAL = Path('results/final_qc_remediated/qc2_sheet.csv')
SCENES = ('giao lộ có đèn', 'vạch rõ', 'hẻm–vạch mờ', 'nhiều biển')
WORKING = 'results/working_labels'
PATTERN = '{clip}/{clip}_remediated.xml'


def canonical(clip):
    return f'c{int(clip[1:]):02}'


def dump_csv(path, rows, fields=None):
    data = io.StringIO(newline='')
    writer = csv.DictWriter(data, fieldnames=fields or list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(data.getvalue(), encoding='utf-8', newline='')
    tmp.replace(path)


def dump_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def group(clip):
    return 'overlap' if canonical(clip) in OVERLAP else 'private'


def frame_outputs(root, frame_map, write):
    assigned, renamed, hashes = [], [], set()
    for (clip, frame), row in sorted(frame_map.items(), key=lambda item: (canonical(item[0][0]),item[0][1])):
        name = canonical(clip)
        assigned.append(dict(row, group=group(clip)))
        old = Path('frames')/row['source_path']
        new = Path('frames_std')/name/f'BTSD_{name}_{frame+1:03}.jpg'
        data = (root/old).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes:
            raise ValueError(f'Trùng SHA-256 JPG: {old}')
        hashes.add(digest)
        if write:
            (root/new).parent.mkdir(parents=True, exist_ok=True)
            if not (root/new).exists():
                (root/new).write_bytes(data)
        if (root/new).read_bytes() != data:
            raise ValueError(f'Bản sao JPG không khớp: {new}')
        renamed.append(dict(old=old.as_posix(), new=new.as_posix(), sha256=digest))
    actual = {p.relative_to(root).as_posix() for p in (root/'frames_std').rglob('*.jpg')}
    if actual != {r['new'] for r in renamed}:
        raise ValueError('frames_std có ảnh ngoài rename_map')
    return assigned, renamed


def hms(seconds):
    seconds = int(seconds)
    return f'{seconds//3600:02d}:{seconds%3600//60:02d}:{seconds%60:02d}'


def sources(root, frames, candidates):
    by_source = {canonical(clip):row for (clip, f),row in frames.items() if f == 0}
    mapping = {}
    for candidate in candidates:
        if candidate['clip_mapping'] in by_source:
            clip = candidate['clip_mapping']
            if clip in mapping:
                raise ValueError(f'Nhiều nguồn ứng viên đã gán cho {clip}')
            mapping[clip] = candidate
    rows = read_csv(root/'sources.csv')
    if len(rows) != len(by_source) or {r['clip_id'] for r in rows} != set(by_source):
        raise ValueError('sources.csv sai số dòng hoặc ID')
    for row in rows:
        clip = row['clip_id']
        for key in ('video_file','source_type','url_or_owner','licence_or_consent',
                    'recorded_date','location','scene','conditions'):
            if not row[key].strip():
                row[key] = f'{TODO}: xác minh {key}'
        if clip in mapping:
            candidate = mapping[clip]
            if row['url_or_owner'].startswith(TODO):
                row['url_or_owner'] = candidate['url']
            licence = candidate['licence']
            kind = {'CC BY': 'creative_commons', 'Standard YouTube License': 'youtube_standard'}.get(licence)
            if kind and row['source_type'].startswith(TODO):
                row['source_type'] = kind
            if kind and row['licence_or_consent'].startswith(TODO):
                row['licence_or_consent'] = f'{licence} | chỉ dùng nội bộ lớp học'
        row.update(overlap='yes' if group(clip)=='overlap' else 'no',
                   start_time=hms(int(by_source[clip]['source_index'])/5),
                   note=f"Frame gốc #{int(by_source[clip]['source_index'])}; giả định trích 5 fps.")
    return rows


def source_checks(rows):
    missing = [r['clip_id'] for r in rows if any(not r[k] or r[k].startswith(TODO)
               for k in ('source_type','licence_or_consent','url_or_owner'))]
    rejected = [r['clip_id'] for r in rows if r['source_type']=='youtube_standard']
    allowed = {'tu_quay','dashcam_nguoi_than','creative_commons','youtube_standard'}
    if any(r['source_type'] not in allowed and not r['source_type'].startswith(TODO) for r in rows):
        raise ValueError('source_type ngoài danh mục')
    counts = Counter(scene for r in rows for scene in {v.strip().casefold() for v in r['scene'].split('|')})
    scenes = [dict(scene=s, required=2, verified=counts[s], short=max(0,2-counts[s])) for s in SCENES]
    return dict(missing=missing,rejected=rejected,scenes=scenes,
                verified_types=dict(Counter(r['source_type'] for r in rows if r['clip_id'] not in missing)))


def recheck(rows):
    flagged = []
    for r in rows:
        attrs = json.loads(r['attributes'])
        label = r['label']
        default = (label=='traffic_light' and attrs.get('color')=='unknown'
                   or label=='traffic_sign' and attrs.get('group')=='other'
                   or label=='lane' and all(attrs.get(k)==v for k,v in
                                            dict(style='solid',color='white',kind='single').items()))
        if r['manual_attributes']=='PASS' and default:
            known = (r['clip'], r['frame'], r['track_id']) == ('c5','5','19')
            reason = ('Đã đối chiếu ảnh: đèn xanh, XML ghi unknown.' if known
                      else f'{TODO}: đối chiếu thuộc tính mặc định trên ảnh.')
            flagged.append(dict(r, recheck_reason=reason))
    return flagged


def private_sample(root):
    clips = tuple(clip for clip in CLIPS if group(clip)=='private')
    rows, _, summary = build(root, WORKING, PATTERN, sample_clips=clips)
    return [
        r | dict.fromkeys(MANUAL,'') | {'clip_group': 'private'}
        for r in rows
    ], summary


def carry_review(fresh, old, reviewer_columns):
    def key(row):
        return tuple((k,str(v)) for k,v in row.items() if k not in reviewer_columns)
    index = {key(row):row for row in old}
    return [r | {k:index[key(r)][k] for k in reviewer_columns} if key(r) in index else r for r in fresh]


def edge_cases(root, frames, result, old_cases):
    cases = []
    for original in old_cases:
        if original['ec_id'].startswith('EC-C02-'):
            continue
        row = original.copy()
        row['ec_kind'] = 'geometry_fix' if row['flag']=='INVALID_GEOMETRY' else 'prelabel_flag'
        row['cr_id'] = {'CR-DAY20-01':'CR-BTSD-01','CR-DAY20-02':'CR-DAY20-02'}.get(row.get('cr_id_draft'),row.get('cr_id',''))
        for k in ('annotator_b','type_candidate','confirmed_type'):
            if not row[k] or row[k].startswith('N/A') or '?' in row[k]:
                row[k] = f'{TODO}: đối chiếu sau ann2'
        cases.append(row)
    rel = V4/'c2/c2_autofix.xml'
    tracks = track_index(root/rel)
    by_id = {r['ec_id']:r for r in old_cases}

    def add(tid, note, cr, flag, kind):
        evidence = rel if tid != 24 else Path('cvat_export/c02/c02_ann1.xml')
        track = tracks[tid] if tid != 24 else track_index(root/evidence)[tid]
        visible = [s.get('frame') for s in track if s.get('outside')=='0']
        frame = visible[0] if tid!=24 else '7'
        ec_id = f'EC-C02-{tid}'
        row = dict.fromkeys(cases[0],'')
        row.update(ec_id=ec_id, clip='c2', frame=frame, track_id=str(tid), label=track.get('label'),
                   flag=flag, visible_frames=';'.join(visible), description=note,
                   source_path='frames/'+frames['c2',int(frame)]['source_path'],
                   annotator_a='Xem c02_ann1_edits.json', ec_kind=kind,
                   evidence_file=evidence.as_posix(), cr_id=cr, status='PENDING_VISUAL_REVIEW')
        for k in ('annotator_b','type_candidate','confirmed_type','reviewer','verdict'):
            row[k] = by_id.get(ec_id,{}).get(k) or f'{TODO}: đối chiếu sau ann2'
        for k in ('status','annotator_a','proposed_action'):
            row[k] = by_id.get(ec_id,{}).get(k) or row[k]
        cases.append(row)

    codes = {12:'CR-BTSD-03',155:'CR-BTSD-03',80:'CR-BTSD-02',17:'CR-DAY20-02'}
    for row in result['open_cases']:
        tid = row['track']
        add(tid,row['note'],codes.get(tid,''),'OPEN_CASE','prelabel_flag')
    edits = json.loads((root/'cvat_export/c02/c02_ann1_edits.json').read_text(encoding='utf-8-sig'))
    for label, entries in edits['delete'].items():
        for tid,note in entries.items():
            cr = {'traffic_sign':'CR-BTSD-03','drivable':'CR-DAY20-02'}.get(label,'')
            add(int(tid),note,cr,'DELETE_CANDIDATE','prelabel_flag')
    add(24,'Box biển P.102 lệch ở f7–f8. Cần chỉnh tay trên ann1.',
        'CR-BTSD-01','BOX_REVIEW','geometry_fix')
    for pair in cases:
        pair.pop('cr_id_draft',None)
    return cases


def prepare(root):
    frames, integrity = frame_integrity(root, root/V4)
    assigned, renamed = frame_outputs(root, frames, write=True)
    candidates = read_csv(root/'source_candidates.csv')
    source_rows = sources(root, frames, candidates)
    old = read_csv(root/'qc2_sheet.csv')
    old_names = {'Hoàng Quảng Quyền':'Hoàng Quang Quyền'}
    historical = read_csv(root/HISTORICAL)
    fresh, summary = private_sample(root)
    private = carry_review(fresh, old, MANUAL)
    flagged = recheck(historical)
    recheck_path = root/'results/qc2_recheck.csv'
    reviewer_columns = ('recheck_reviewer','recheck_verdict','recheck_note')
    flagged = [dict(r, reviewer=old_names.get(r['reviewer'],r['reviewer'])) | dict.fromkeys(reviewer_columns,'')
               for r in flagged]
    if recheck_path.exists():
        flagged = carry_review(flagged, read_csv(recheck_path), reviewer_columns)

    result = acceptance(root,'c02')
    cases = edge_cases(root, frames, result, read_csv(root/'edge_cases.csv'))
    clip_tracks = {canonical(c):dict(Counter(t.get('label') for t in track_index(root/V4/c/f'{c}_autofix.xml').values()))
                   for c in integrity}
    stats = dict(clips=len(integrity),frames=len(renamed),clip_tracks=clip_tracks,
                 class_tracks=dict(sum((Counter(v) for v in clip_tracks.values()),Counter())),
                 overlaps=list(OVERLAP), private_clips=sorted({canonical(r['clip']) for r in private}),
                 sources=source_checks(source_rows), candidates=len(candidates),
                 unmapped_candidates=sum(r['clip_mapping'] not in clip_tracks for r in candidates),
                 standard_candidate_licences=sum(r['licence']=='Standard YouTube License' for r in candidates),
                 unverified_candidate_licences=sum(r['licence']=='Unverified' or r['licence'].startswith(TODO) for r in candidates),
                 models=json.loads((root/V4/'model_status.json').read_text(encoding='utf-8'))['status'],
                 qc2=dict(seed=SEED,sampled=len(private),by_class=dict(Counter(r['label'] for r in private)),
                          historical=len(historical),recheck=len(flagged)),
                 cases=dict(Counter(r['ec_kind'] for r in cases)),
                 historical_flags=dict(Counter(r['reason'] for r in read_csv(root/V4/'qc_flags.csv'))),
                 working_qc=dict(observations=summary['counts']['visible'], errors=summary['levels'].get('ERROR',0),
                                 original_geometry_errors=sum(r['check']=='INVALID_GEOMETRY'
                                     for r in read_csv(root/'results/final_qc/findings.csv'))))
    dump_csv(root/'frame_map_assigned.csv',assigned)
    dump_csv(root/'rename_map.csv',renamed)
    dump_csv(root/'sources.csv',source_rows)
    dump_csv(root/'qc2_sheet.csv',private)
    dump_csv(recheck_path, flagged, [*historical[0],'recheck_reason',*reviewer_columns])
    dump_csv(root/'edge_cases.csv',cases)
    dump_csv(root/'results/source_scene_gaps.csv',stats['sources']['scenes'])
    dump_json(root/'results/package_stats.json',stats)
    dump_json(root/'results/prelabel_acceptance_c02.json',result)
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    stats = prepare(args.root)
    for r in stats['sources']['scenes']:
        print(f"{r['scene']}: đã xác minh {r['verified']}/{r['required']}, thiếu {r['short']}")


if __name__ == '__main__':
    main()

