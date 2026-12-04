"""Validate Lab Day 20 technical artifacts and list pending human evidence."""
import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image
from pypdf import PdfReader

from final_qc import MANUAL, frame_integrity, read_csv
from gold_compare import evaluate
from iaa_video import OVERLAP, measure
from prelabel_acceptance import acceptance, track_index
from prepare_package import (HISTORICAL, TODO, V4, canonical, frame_outputs,
                             private_sample, recheck, source_checks, sources)
from render_package import read_json, read_md

FORM_IDS = ('CR-BTSD-01','CR-BTSD-02','CR-BTSD-03')


def ensure(test, message):
    if not test:
        raise ValueError(message)


def check_review(rows):
    for row in rows:
        verdict = row['manual_verdict']
        ensure(verdict in ('','PENDING','PASS','FAIL','REVIEW'),'manual_verdict không hợp lệ')
        if verdict in ('PASS','FAIL','REVIEW'):
            criteria = [row[k] for k in MANUAL[:6]]
            ensure(row['reviewer'].strip() and row['evidence_note'].strip()
                   and all(v in ('PASS','FAIL','N/A','REVIEW') for v in criteria)
                   and (verdict != 'PASS' or 'REVIEW' not in criteria),
                   'incomplete signed review')
            if verdict == 'FAIL':
                ensure('FAIL' in criteria and row['severity'] in ('heavy','major','minor')
                       and (re.fullmatch(r'QC(?:1|2|V|D)-\d{2}',row['qc_code'])
                       or row['qc_code'] in ('LOCAL-TAXONOMY','LOCAL-ATTRIBUTES','LOCAL-GEOMETRY')), 'Thiếu mã hoặc mức lỗi')
            elif verdict == 'REVIEW':
                ensure('REVIEW' in criteria and 'FAIL' not in criteria and not row['qc_code'] and not row['severity'],
                       'Xung đột kết quả REVIEW')
            else:
                ensure('REVIEW' not in criteria and 'FAIL' not in criteria and not row['qc_code'] and not row['severity'],
                       'Xung đột kết quả PASS')


def compare_rows(actual, expected, ignored=()):
    def normalized(rows):
        return [{k:str(v) for k,v in r.items() if k not in ignored} for r in rows]
    return normalized(actual)==normalized(expected)


def documents(root, gold):
    expected = ('README.md','final_report.md','decision.md','prelabel_report.md','iaa_report.md',
                'TODO_NGUOI.md','changelog.md','guideline_v0.md','guideline_v1.md',
                'cvat_export/README.md','forms/README.md')
    for name in expected:
        value = read_md(root/name)
        ensure(value.strip() and 'QC2_REVIEW_UPDATE' not in value and 'Hoàng Quảng Quyền' not in value,
               f'Nội dung tài liệu lỗi hoặc còn khối lặp: {name}')
    for name in ('validation_report.md','FINAL_AUDIT_REPORT.md'):
        ensure(not (root/name).exists(),f'Còn báo cáo lặp: {name}')
    for name in ('cvat_export/','forms/'):
        ensure(f']({name})' in read_md(root/'README.md'),f'Thiếu link {name}')
    labels = ('Nhóm:','Mẫu kiểm:','Đồng thuận (','Quyết định:','Rủi ro còn lại:')
    memo = read_md(root/'decision.md').splitlines()
    ensure(len(memo)>=6 and not memo[5].strip() and all(line.startswith(k) for k,line in zip(labels,memo)),
           'Memo chưa đúng mẫu 5 dòng')
    ensure(gold['decision']['verdict'] in memo[3] and gold['decision']['reason'] in memo[3],
           'Memo lệch gold_compare')
    for name, n in [('guideline_v0.pdf',1),('guideline_v1.pdf',1),('present.pdf',5)]:
        pages = PdfReader(root/name,strict=True).pages
        ensure(len(pages)==n and all(p.extract_text().strip() for p in pages), f'Số trang hoặc nội dung PDF: {name}')
        if name=='present.pdf':
            ensure(all(not list(p.images) for p in pages), 'Slide hiện dùng chữ và bảng, phát hiện ảnh ngoài thiết kế')


def validate_cases(root, frames, forms):
    cases = read_csv(root/'edge_cases.csv')
    ensure(len(cases)>=5 and len({r['ec_id'] for r in cases})==len(cases),'Thiếu hoặc trùng edge case')
    cache = {}
    for r in cases:
        raw_clip = f"c{int(r['clip'][1:])}"
        key = raw_clip,int(r['frame'])
        ensure(r['ec_kind'] in {'disagreement','geometry_fix','prelabel_flag'},f"ec_kind: {r['ec_id']}")
        ensure(not r['cr_id'] or r['cr_id'] in forms,f"cr_id: {r['ec_id']}")
        evidence = r['evidence_file']
        if evidence not in cache:
            cache[evidence] = track_index(root/evidence)
        track = cache[evidence].get(int(r['track_id']))
        ensure(track is not None and track.get('label')==r['label'],f"Track ca khó: {r['ec_id']}")
        visible = [s.get('frame') for s in track if s.get('outside')=='0']
        ensure(r['frame'] in visible and r['visible_frames']==';'.join(visible)
               and r['source_path']=='frames/'+frames[key]['source_path'],f"Frame ca khó: {r['ec_id']}")
    return cases


def check_forms(root):
    forms = read_csv(root/'forms/change_requests.csv')
    ensure(tuple(r['cr_id'] for r in forms)==FORM_IDS,'Sai danh sách 3 form chính')
    optional = read_csv(root/'calibration/change_requests_DRAFT.csv')
    ensure([r['cr_id'] for r in optional]==['CR-DAY20-02'],'Sai danh sách form tùy chọn')
    for r in forms:
        for field in ('proposer','evidence','current_rule','problem','proposed_rule','impact','status',
                      'coach_note','class_form_id'):
            ensure(r[field].strip(),f"Thiếu {field} ở {r['cr_id']}")
        if r['status'] in ('đã duyệt','từ chối'):
            ensure(not any(r[k].startswith(TODO) for k in ('proposer','class_form_id','coach_note')),
                   f"Kết quả form chưa có bằng chứng: {r['cr_id']}")
        ensure(r['cr_id'] in read_md(root/'guideline_v1.md') and r['cr_id'] in read_md(root/'changelog.md'),
               f"Thiếu form trong tài liệu: {r['cr_id']}")
    for i in range(1,4):
        with Image.open(root/f'forms/evidence/CR-0{i}_c02.jpg') as photo:
            photo.verify()
    return forms


def run(root):
    frames, _ = frame_integrity(root,root/V4)
    assigned, renamed = frame_outputs(root,frames,write=False)
    ensure(read_csv(root/'frame_map_assigned.csv')==assigned,'Map phân nhóm không khớp')
    ensure(read_csv(root/'rename_map.csv')==renamed,'Rename map hoặc SHA-256 không khớp')
    sheet = read_csv(root/'qc2_sheet.csv')
    expected, summary = private_sample(root)
    ensure(len(sheet)>=60 and {canonical(r['clip']) for r in sheet}=={canonical(r['clip_id']) for r in assigned
           if r['group']=='private'},'QC2 chưa đủ mẫu private')
    ensure(compare_rows(sheet,expected,MANUAL),'QC2 lệch mẫu phân tầng hoặc bằng chứng XML')
    check_review(sheet)
    ensure(summary['levels'].get('ERROR',0)==0,'Working labels còn lỗi cấu trúc')
    historical = recheck(read_csv(root/HISTORICAL))
    for row in historical:
        if row['reviewer']=='Hoàng Quảng Quyền':
            row['reviewer'] = 'Hoàng Quang Quyền'
    rechecks = read_csv(root/'results/qc2_recheck.csv')
    ensure(compare_rows(rechecks,historical,('recheck_verdict','recheck_note','recheck_reviewer')),
           'Danh sách rà thuộc tính chưa khớp phiếu lịch sử')

    source_rows = read_csv(root/'sources.csv')
    ensure(source_rows==sources(root,frames),'sources.csv chưa đồng bộ')
    ensure({r['clip_id'] for r in source_rows if r['overlap']=='yes'}==set(OVERLAP),'Sai overlap')
    source_status = source_checks(source_rows)
    ensure(compare_rows(read_csv(root/'results/source_scene_gaps.csv'),source_status['scenes']),'Bảng thiếu cảnh đã cũ')
    forms = check_forms(root)
    cases = validate_cases(root,frames,{*FORM_IDS,'CR-DAY20-02'})
    accepted = acceptance(root,'c02')
    ensure(accepted==read_json(root/'results/prelabel_acceptance_c02.json'),'Kết quả pre-label đã cũ')
    iaa = measure(root)
    ensure(iaa==read_json(root/'results/iaa_video.json'),'Kết quả IAA đã cũ')
    gold = evaluate(root)
    ensure(gold==read_json(root/'results/gold_compare.json'),'Kết quả team-gold hoặc quyết định đã cũ')
    stats = read_json(root/'results/package_stats.json')
    ensure(stats['frames']==len(renamed) and stats['qc2']['sampled']==len(sheet)
           and stats['qc2']['recheck']==len(rechecks) and stats['sources']==source_status,
           'Số liệu gói nộp đã cũ')
    documents(root,gold)

    pending = {}
    if source_status['missing'] or source_status['rejected'] or any(s['short'] for s in source_status['scenes']):
        pending['SRC'] = f"{len(source_status['missing'])} clip thiếu hồ sơ. Xem results/source_scene_gaps.csv."
    for version, code in [('v0','R1'),('v1','R2')]:
        missing = [name for d in iaa[version].values() for name in d.get('missing',[])]
        if missing:
            pending[code] = ', '.join(missing)
    if 'lượt rà từ ann1' in read_md(root/'cvat_export/README.md'):
        pending.setdefault('R1', 'Đã có bản rà kỹ thuật. Chỉ dùng export độc lập để đo IAA người–người.')
    missing_gold = [name for d in gold['clips'].values() for name in d.get('missing',[]) if name.endswith('_gold.xml')]
    if missing_gold:
        pending['GOLD'] = ', '.join(missing_gold)
    if any(r['ec_id']=='EC-C02-24' and r['status'] not in ('RESOLVED','CLOSED') for r in cases):
        pending['BOX'] = 'c02 f7–f8 track 24 cần chỉnh tay và xác nhận.'
    if gold['decision']['unresolved_cases']:
        pending['EDGE'] = f"{gold['decision']['unresolved_cases']} ca chưa chốt."
    if gold['decision']['pending_forms'] or not any(r['status']=='đã duyệt' for r in forms):
        pending['FORM'] = f"{gold['decision']['pending_forms']} form chưa có kết quả. Cần ít nhất 1 form được duyệt."
    n = gold['decision']['reviewed']
    nr = sum(not all(r[k].strip() and not r[k].startswith(TODO)
                    for k in ('recheck_reviewer','recheck_verdict','recheck_note')) for r in rechecks)
    if n < 60 or nr or gold['decision']['review_pending']:
        pending['QC2'] = f'{gold['decision']['visual_reviewed']}/{len(sheet)} đã rà ảnh, {n} dòng có kết quả rà, {gold['decision']['review_pending']} dòng cần đối chiếu. {nr} dòng lịch sử cần xem lại.'
    if any(not (root/name).is_file() or TODO in read_md(root/name) or not read_md(root/name).strip()
           for name in ('exit_ticket.md','retro.md')):
        pending['EXIT'] = 'Thiếu bản trả lời exit ticket hoặc retro.'
    elif 'Trạng thái: đã nộp form lớp' not in read_md(root/'exit_ticket.md'):
        pending['EXIT'] = 'Đã có bản trả lời và retro. Chờ xác nhận nộp qua form lớp.'
    for code, detail in pending.items():
        ensure(f'| {code} |' in read_md(root/'TODO_NGUOI.md'),f'Thiếu mục {code} trong TODO_NGUOI.md')
        print(f'{TODO} [{code}] {detail}')
    print(f"Đạt kiểm tra kỹ thuật. QCD-27: {len(renamed)} frame. QC2: {len(sheet)} dòng private.")
    return pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        run(args.root)
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        parser.exit(1,f'Lỗi gói nộp: {error}\n')


if __name__ == '__main__':
    main()
