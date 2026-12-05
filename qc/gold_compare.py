"""Compare submitted annotations to team-gold and apply the ordered Lab decision."""
import argparse
from collections import Counter
from pathlib import Path
import re

from final_qc import read_csv
from iaa_video import OVERLAP, compare, ratio, shapes
from prepare_package import TODO, dump_json, source_checks


def reviewed_rows(rows):
    return [r for r in rows if r['manual_verdict'] in ('PASS','FAIL','REVIEW') and r['reviewer'].strip()
            and r['evidence_note'].strip() and r['clip_group']=='private']


def decision(rows, sources, forms, cases):
    reviewed = reviewed_rows(rows)
    visual = [r for r in rows if r.get('evidence_note','').startswith('Rà ảnh ')]
    visual_flagged = sum(any(r.get('manual_'+k)=='FAIL' for k in
                             ('taxonomy','attributes','geometry','tracking','occlusion','flickering'))
                         for r in visual)
    verdict_counts = Counter(r['manual_verdict'] for r in reviewed)
    errors = Counter(r['severity'] for r in reviewed if r['manual_verdict']=='FAIL')
    major = ratio(errors['major'],len(reviewed))
    checks = source_checks(sources)
    pending = [r['cr_id'] for r in forms if r['status'] not in ('đã duyệt','từ chối')]
    unresolved = [r['ec_id'] for r in cases
                  if r['status'] not in ('RESOLVED','CLOSED')]
    scene_short = sum(s['short'] for s in checks['scenes'])
    if len(reviewed) < 60:
        verdict, reason = 'Hold', f"Reviewer đã chốt {len(reviewed)}/60 nhãn. Cần hoàn tất QC2."
    elif errors['heavy'] or checks['rejected']:
        verdict, reason = 'Rework', f"Lỗi nặng {errors['heavy']}. Nguồn cần loại {len(checks['rejected'])}."
    elif checks['missing']:
        verdict, reason = 'Hold', f"QCD-25 thiếu hồ sơ của {len(checks['missing'])} clip."
    elif major > .05:
        verdict, reason = 'Rework', f"Lỗi chính {major:.1%}, vượt 5%."
    elif any(r['manual_verdict']=='REVIEW' for r in reviewed):
        verdict, reason = 'Hold', 'Mẫu QC2 còn dòng cần đối chiếu trước bàn giao.'
    elif pending or unresolved:
        verdict, reason = 'Hold', f"{len(pending)} form và {len(unresolved)} ca chưa chốt."
    elif scene_short:
        verdict, reason = 'Hold', f"Thiếu {scene_short} lượt cảnh bắt buộc đã xác minh."
    else:
        verdict, reason = 'Release', f"{len(reviewed)} nhãn đã kiểm, lỗi nặng 0, lỗi chính {major:.1%}."
    return dict(verdict=verdict,reason=reason,reviewed=len(reviewed),errors=dict(errors),
                qc2_verdicts=dict(verdict_counts),
                visual_reviewed=len(visual),visual_flagged=visual_flagged,
                review_pending=sum(r['manual_verdict']=='REVIEW' for r in reviewed),
                major_rate=major,qcd25_missing=len(checks['missing']),qcd25_rejected=len(checks['rejected']),
                scene_short=scene_short,pending_forms=len(pending),unresolved_cases=len(unresolved))


def evaluate(root):
    clips = {}
    for clip in OVERLAP:
        folder = root/'cvat_export'/clip
        gold = folder/f'{clip}_gold.xml'
        expected = [folder/f'{clip}_ann{i}.xml' for i in (1,2)]
        missing = [p.relative_to(root).as_posix() for p in [gold,*expected] if not p.is_file()]
        result = {'missing':missing} if missing else {}
        if gold.is_file():
            truth = shapes(gold)
            for directory in (folder,root/'cvat_export/v1'/clip):
                for ann in sorted(directory.glob(f'{clip}_ann*.xml')):
                    if re.fullmatch(rf'{clip}_ann[1-9][0-9]*\.xml',ann.name):
                        classes = compare(shapes(ann),truth)
                        tp, count = sum(c['matched'] for c in classes.values()), sum(c['a']+c['b'] for c in classes.values())
                        result[ann.relative_to(root).as_posix()] = dict(
                            f1_micro=ratio(2*tp,count), f1_by_class={k:r['f1'] for k,r in classes.items()})
        clips[clip] = result
    return dict(clips=clips,decision=decision(*(read_csv(root/p) for p in
                ('qc2_sheet.csv','sources.csv','forms/change_requests.csv','edge_cases.csv'))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = evaluate(args.root)
    dump_json(args.root/'results/gold_compare.json',result)
    for clip, row in result['clips'].items():
        if 'missing' in row:
            print(f"{clip} {TODO} — thiếu "+', '.join(row['missing']))
    print(result['decision']['verdict'],result['decision']['reason'])


if __name__ == '__main__':
    main()
