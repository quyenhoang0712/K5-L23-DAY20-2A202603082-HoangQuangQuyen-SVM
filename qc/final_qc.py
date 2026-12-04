"""Read-only audit of dense Day 20 V4 CVAT tracks and their source images."""
import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image
from shapely.geometry import LineString, Polygon
from shapely.validation import explain_validity

CLIPS = tuple(f'c{i}' for i in range(1, 11))
KINDS = {'lane': 'polyline', 'road_curb': 'polyline', 'drivable': 'polygon',
         'traffic_light': 'box', 'traffic_sign': 'box'}
DIMENSIONS = ('taxonomy', 'attributes', 'geometry', 'tracking', 'occlusion', 'flickering')
FINDING_FIELDS = ('clip', 'track_id', 'frame', 'label', 'outside', 'dimension', 'level', 'check', 'detail')
MANUAL = ('manual_taxonomy', 'manual_attributes', 'manual_geometry', 'manual_tracking',
          'manual_occlusion', 'manual_flickering', 'manual_verdict', 'qc_code', 'severity',
          'reviewer', 'evidence_note')
SEED = 20


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f'{path}: missing/duplicate header')
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f'{path}: inconsistent row width')
        return rows


def write_csv(path, rows, fields):
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def frame_integrity(root, v4):
    rows = read_csv(v4 / 'frame_map.csv')
    paths = {p.relative_to(root / 'frames').as_posix() for p in (root / 'frames').rglob('*')
             if p.is_file() and not p.name.startswith('.')}
    wanted = {r['source_path'] for r in rows}
    if paths != wanted:
        raise ValueError(f'frame_map vs disk: missing={sorted(wanted-paths)}, extra={sorted(paths-wanted)}')
    frames, hashes, counts = {}, {}, {}
    for row in rows:
        clip, f, rel = row['clip_id'], int(row['cvat_frame']), row['source_path']
        key = clip, f
        if clip not in CLIPS or not re.fullmatch(rf'{clip}/frame_\d{{6}}\.jpg', rel):
            raise ValueError(f'invalid clip or source path: {rel}')
        if key in frames or int(Path(rel).stem[6:]) != int(row['source_index']):
            raise ValueError(f'duplicate frame or wrong source index: {key}')
        with Image.open(root / 'frames' / rel) as im:
            width, height = im.size
            if im.format != 'JPEG' or width != 1280 or (width,height) != (int(row['width']),int(row['height'])):
                raise ValueError(f'image format/dimensions: {rel}')
            # V4 hashed cv2.imread(...).tobytes(), i.e. decoded BGR, not JPEG bytes.
            digest = hashlib.sha256(im.convert('RGB').tobytes('raw', 'BGR')).hexdigest()
        if digest != row['pixel_sha256'] or digest in hashes:
            raise ValueError(f'hash mismatch or duplicate pixels: {rel}, previous={hashes.get(digest)}')
        frames[key] = row
        hashes[digest] = rel
    for clip in CLIPS:
        local = sorted(f for c,f in frames if c == clip)
        if local != list(range(20)):
            raise ValueError(f'{clip}: expected frames 0..19, got {local}')
        seq = [frames[clip, f] for f in local]
        start = int(seq[0]['source_index'])
        if any(int(r['source_index']) != start+i or (r['width'],r['height']) != (seq[0]['width'],seq[0]['height']) for i,r in enumerate(seq)):
            raise ValueError(f'{clip}: discontinuous source indices or changed dimensions')
        counts[clip] = dict(frames=len(seq), first=start, last=start+19, width=int(seq[0]['width']), height=int(seq[0]['height']))
    return frames, counts


def geometry(shape, width, height):
    if shape.tag == 'box':
        a,b,c,d = (float(shape.attrib[k]) for k in ('xtl','ytl','xbr','ybr'))
        pts = [(a,b),(c,d)]
        if c <= a or d <= b:
            raise ValueError('empty or reversed box')
    elif shape.tag in ('polyline','polygon'):
        pts = [tuple(map(float, p.split(','))) for p in shape.attrib['points'].split(';')]
        if len(set(pts)) < (3 if shape.tag == 'polygon' else 2):
            raise ValueError('too few distinct vertices')
    else:
        raise ValueError(f'unsupported geometry {shape.tag}')
    if not all(math.isfinite(x) and math.isfinite(y) and 0 <= x < width and 0 <= y < height for x,y in pts):
        raise ValueError('non-finite or out-of-bounds coordinates')
    if shape.tag == 'polygon':
        poly = Polygon(pts)
        if not poly.is_valid or poly.area == 0:
            raise ValueError(explain_validity(poly))
        return poly.boundary
    if shape.tag == 'polyline':
        return LineString(pts)
    return None


def check_metadata(xml, clip, width, height, schema):
    task = xml.find('meta/task')
    expected = {'name':clip, 'size':'20', 'mode':'interpolation','start_frame':'0', 'stop_frame':'19',
                'original_size/width':str(width), 'original_size/height':str(height)}
    if (xml.tag != 'annotations' or xml.findtext('version') != '1.1' or task is None or xml.findall('image')
        or any(task.findtext(k) != v for k,v in expected.items()) or task.findtext('frame_filter') not in ('',None,'step=1')):
        raise ValueError(f'{clip}: wrong CVAT version, task, dimensions or frame range')
    declared = task.findall('labels/label')
    if len(declared) != len(schema) or {l.findtext('name') for l in declared} != set(schema):
        raise ValueError(f'{clip}: XML taxonomy differs from labels.json')
    for label in declared:
        spec = schema[label.findtext('name')]
        attrs = label.findall('attributes/attribute')
        actual = {a.findtext('name'):(a.findtext('values','').splitlines(),a.findtext('mutable'),a.findtext('default_value'),a.findtext('input_type')) for a in attrs}
        expected_attrs = {a['name']:(a['values'],str(a['mutable']).lower(),a['default_value'],a['input_type']) for a in spec['attributes']}
        if label.findtext('type') != spec['type'] or len(attrs) != len(actual) or actual != expected_attrs:
            raise ValueError(f'{clip}: XML label metadata differs for {spec["name"]}')


def audit_xml(xml, clip, frames, schema):
    sample, findings, stats = [], [], Counter()
    width, height = (int(frames[clip,0][k]) for k in ('width','height'))
    check_metadata(xml, clip, width, height, schema)
    ids = set()
    for track in xml.findall('track'):
        tid, label = track.get('id',''), track.get('label','')
        visibility = ''
        def issue(frame, dimension, level, check, detail):
            findings.append(dict(clip=clip, track_id=tid, frame=frame, label=label,
                                 outside=visibility, dimension=dimension, level=level, check=check, detail=detail))
        if not tid.isdecimal() or tid in ids:
            issue('', 'tracking','ERROR','TRACK_ID','missing, nonnumeric or duplicate')
        ids.add(tid)
        if label not in schema:
            issue('', 'taxonomy','ERROR','UNKNOWN_CLASS',label)
        required = {a['name']:a for a in schema.get(label,{}).get('attributes',[])}
        fixed, previous, last, visible_frames = {}, None, -1, []
        stats['tracks'] += 1
        for shape in track:
            # V4 is a dense export with attributes on each shape, including outside markers.
            if shape.tag == 'attribute':
                continue
            visibility = shape.get('outside','')
            try:
                f = int(shape.get('frame',''))
            except ValueError:
                issue('', 'tracking','ERROR','FRAME_INVALID',str(shape.get('frame')))
                continue
            if not 0 <= f < 20 or f <= last:
                issue(f,'tracking','ERROR','FRAME_ORDER','out of range, duplicate or unordered')
            if previous and f > last + 1:
                issue(f,'tracking','ERROR','DENSE_GAP','missing explicit shape or outside marker')
            last = f
            if shape.tag != KINDS.get(label):
                issue(f,'taxonomy','ERROR','CLASS_GEOMETRY',shape.tag)
            for field, dimension in [('occluded','occlusion'),('outside','tracking'),('keyframe','tracking')]:
                if shape.get(field) not in ('0','1'):
                    issue(f,dimension,'ERROR',field.upper()+'_INVALID',str(shape.get(field)))
            try:
                geo = geometry(shape,width,height)
            except (ValueError,KeyError,TypeError) as err:
                issue(f,'geometry','ERROR','INVALID_GEOMETRY',str(err))
                geo = None
            available = shape.findall('attribute')
            attrs = {a.get('name'):a.text or '' for a in available}
            if len(attrs) != len(available) or set(attrs) != set(required):
                issue(f,'attributes','ERROR','ATTRIBUTE_KEYS','missing, extra or duplicate fields')
            for key,value in attrs.items():
                rule = required.get(key)
                if rule and value not in rule['values']:
                    issue(f,'attributes','ERROR','ATTRIBUTE_VALUE',f'{key}={value}')
                if rule and not rule['mutable'] and fixed.setdefault(key,value) != value:
                    issue(f,'attributes','ERROR','IMMUTABLE_CHANGE',key)
            if shape.get('outside') == '1':
                if shape.get('occluded') == '1':
                    issue(f,'occlusion','REVIEW','OUTSIDE_OCCLUDED','check visibility and lifecycle')
                previous = None
                continue
            if shape.get('outside') != '0' or (clip,f) not in frames:
                previous = None
                continue
            if visible_frames and f > visible_frames[-1]+1:
                issue(f,'occlusion','REVIEW','REAPPEARANCE',f'previous visible frame {visible_frames[-1]}')
            visible_frames.append(f)
            if previous and previous[0] == f-1:
                stats['adjacent_visible_pairs'] += 1
                _, old_attrs, old_geo, old_occ = previous
                for key in sorted(attrs.keys() & old_attrs.keys()):
                    stats['adjacent_attribute_pairs'] += 1
                    if attrs[key] != old_attrs[key]:
                        issue(f,'flickering','REVIEW','ATTRIBUTE_TRANSITION',f'{key}: {old_attrs[key]} -> {attrs[key]}')
                if shape.get('occluded') != old_occ:
                    issue(f,'occlusion','REVIEW','OCCLUSION_TRANSITION',f'{old_occ} -> {shape.get("occluded")}')
                if old_geo is not None and geo is not None:
                    distance = old_geo.hausdorff_distance(geo)
                    if distance > 10:
                        issue(f,'geometry','REVIEW','SHAPE_JUMP',f'Hausdorff {distance:.2f} px; verify camera motion')
            previous = (f,attrs,geo,shape.get('occluded'))
            stats['visible'] += 1
            stats['occluded_visible'] += int(shape.get('occluded') == '1')
            sample.append(dict(clip=clip,frame=f,source_path='frames/'+frames[clip,f]['source_path'],track_id=tid,
                               label=label,shape=shape.tag,geometry=shape.get('points') or ','.join(shape.get(k,'') for k in ('xtl','ytl','xbr','ybr')),
                               attributes=json.dumps(attrs,ensure_ascii=False,sort_keys=True),occluded=shape.get('occluded')))
        if previous and last < 19:
            issue(last,'tracking','ERROR','MISSING_END','dense track lacks closing outside marker')
        if len(visible_frames) == 1:
            stats['singletons'] += 1
            issue(visible_frames[0],'tracking','REVIEW','SINGLE_FRAME','verify first and last visible frame')
        if not visible_frames:
            issue('','tracking','ERROR','EMPTY_TRACK','no visible observation')
    return sample, findings, stats


def stratify(rows, clips=CLIPS):
    rng = random.Random(SEED)
    chosen = []
    for clip in clips:
        groups = defaultdict(list)
        for row in rows:
            if row['clip'] == clip:
                groups[row['label']].append(row)
        active = sorted(groups)
        rng.shuffle(active)
        for group in groups.values():
            group.sort(key=lambda r:(r['frame'], (0,int(r['track_id'])) if r['track_id'].isdecimal() else (1,r['track_id'])))
            rng.shuffle(group)
        if sum(map(len,groups.values())) < 8:
            raise ValueError(f'{clip}: fewer than eight visible labels')
        picked = 0
        while picked < 8:
            for label in active:
                if groups[label] and picked < 8:
                    chosen.append(groups[label].pop())
                    picked += 1
    return chosen


def build(root, candidate_dir=None, candidate_pattern='{clip}/{clip}_autofix.xml', sample_clips=CLIPS):
    v4 = root/'results/prelabel_v4'
    cand_root = root/candidate_dir if candidate_dir is not None else v4
    frames, integrity = frame_integrity(root,v4)
    specs = json.loads((v4/'labels.json').read_text())
    schema = {s['name']:s for s in specs}
    if len(schema) != len(specs) or set(schema) != set(KINDS) or any(KINDS[k] != {'rectangle':'box'}.get(s['type'],s['type']) for k,s in schema.items()):
        raise ValueError('labels.json: unexpected Day 20 taxonomy')
    all_rows, findings, per_clip = [], [], {}
    for clip in CLIPS:
        xml = ET.parse(cand_root/candidate_pattern.format(clip=clip)).getroot()
        rows, issues, counts = audit_xml(xml,clip,frames,schema)
        all_rows.extend(rows)
        findings.extend(issues)
        per_clip[clip] = dict(counts)
    local = defaultdict(list)
    for issue in findings:
        local[issue['clip'],issue['track_id'],str(issue['frame'])].append(issue)
    v4_flags = defaultdict(set)
    for r in read_csv(v4/'qc_flags.csv'):
        v4_flags[r['clip'],r['track_id'],r['frame']].add(r['reason'])
    sample = stratify(all_rows, sample_clips)
    for r in sample:
        clip,tid,f = r['clip'],r['track_id'],str(r['frame'])
        issues = local[clip,tid,f]+local[clip,tid,'']
        for dim in DIMENSIONS:
            levels = {i['level'] for i in issues if i['dimension']==dim}
            r['auto_'+dim] = 'ERROR' if 'ERROR' in levels else 'REVIEW' if levels else 'NO_FLAG'
        r['auto_checks'] = '|'.join(sorted({i['check'] for i in issues}))
        r['v4_flags'] = '|'.join(sorted(v4_flags[clip,tid,f] | v4_flags[clip,tid,'']))
        r['clip_group'] = frames[clip,int(f)]['group']
        r.update(dict.fromkeys(MANUAL,''))
        r['manual_verdict'] = 'PENDING'
    rel_cand = Path(candidate_dir).as_posix() if candidate_dir is not None else 'results/prelabel_v4'
    summary = dict(candidate=f'{rel_cand}/{candidate_pattern}',seed=SEED,frames=integrity,
                   per_clip=per_clip,counts={k:sum(c.get(k,0) for c in per_clip.values()) for k in sorted(set().union(*per_clip.values()))},
                   findings=dict(Counter(i['check'] for i in findings)), levels=dict(Counter(i['level'] for i in findings)),
                   sample_size=len(sample), sample_by_class=dict(Counter(r['label'] for r in sample)))
    return sample, findings, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--candidate-dir',type=Path,default=None,help='relative path to candidate XML root (default: results/prelabel_v4)')
    parser.add_argument('--candidate-pattern',default='{clip}/{clip}_autofix.xml',help='pattern relative to candidate-dir')
    parser.add_argument('--out',type=Path,required=True,help='new directory for the QC run')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('--out already exists; choose a new directory to preserve prior reviews')
    try:
        sample, findings, summary = build(args.root, args.candidate_dir, args.candidate_pattern)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
            stage = Path(temp)/'run'
            stage.mkdir()
            write_csv(stage/'qc2_sheet.csv',sample,list(sample[0]))
            write_csv(stage/'findings.csv',findings,FINDING_FIELDS)
            (stage/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            stage.rename(args.out)
        print(json.dumps(summary['levels']), f'{len(sample)} sampled')
        return int(bool(summary['levels'].get('ERROR')))
    except (OSError, ValueError, KeyError, csv.Error, ET.ParseError) as err:
        print(f'QC input/output error: {err}',file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
