"""Check the submission inventory, stored comparisons and reproducibility of Final QC."""
import argparse
import ast
import json
import re
import sys
import warnings
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import nbformat
from PIL import Image
from pypdf import PdfReader

from final_qc import CLIPS, KINDS, MANUAL, build, read_csv

REQUIRED = {
    'sources.csv','contact_sheet.jpg','guideline_v0.pdf','guideline_v1.pdf','changelog.md',
    'iaa_report.md','prelabel_report.md','edge_cases.csv','qc2_sheet.csv','decision.md','present.pdf',
}
V4_GLOBAL = ('summary.json','actions.csv','qc_flags.csv','frame_map.csv','labels.json','run_config.json','model_status.json')
V4_CLIP = ('summary.json','qc_flags.csv','review_original.csv','missed_original.csv','review_tracks.csv')
IAA_CLIP = ('settings.json','iaa_report.md','attributes.csv','matches.csv','flicker_metrics.csv',
            'flicker_review.csv','top3_disagreements.csv','id_switch_candidates.csv','pairwise_metrics.csv')
SUPPORT = {'source_candidates.csv','.gitignore','requirements.txt','README.md','final_report.md','validation_report.md','FINAL_AUDIT_REPORT.md',
           'qc/final_qc.py','qc/validate_package.py','qc/fix_polygons.py',
           'tests/test_final_qc.py','prelabel/notebooks/Day20_Auto_Prelabel_Colab.ipynb',
           'results/final_qc/findings.csv','results/final_qc/summary.json',
           'results/final_qc/geometry_fix_log.csv','results/final_qc/geometry_fix_log.md',
           'results/final_qc_remediated/findings.csv','results/final_qc_remediated/summary.json',
           'results/final_qc_remediated/qc2_sheet.csv'}
SUPPORT.update('calibration/'+n for n in ('guideline_v1_DRAFT.md','calibration_report.md','changelog.md',
                                         'edge_cases.csv','change_requests_DRAFT.csv'))
SOURCES = 'clip_id video_file source_type url_or_owner licence_or_consent recorded_date location start_time scene conditions overlap note'.split()


def ensure(test, message):
    if not test:
        raise ValueError(message)


def inventory(root):
    expected = set(REQUIRED | SUPPORT)
    expected.update('results/prelabel_v4/'+f for f in V4_GLOBAL)
    expected.update('frames/'+r['source_path'] for r in read_csv(root/'results/prelabel_v4/frame_map.csv'))
    for clip in CLIPS:
        expected.update(f'results/iaa/{clip}/{f}' for f in IAA_CLIP)
        expected.update(f'results/prelabel_v4/{clip}/{f}' for f in (*V4_CLIP,clip+'_original.xml',clip+'_autofix.xml'))
        expected.add(f'results/working_labels/{clip}/{clip}_remediated.xml')
    files = [p for base in root.iterdir() if base.name not in ('.venv','.git','.pytest_cache','.venv-qc')
             for p in ([base] if base.is_file() else base.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
    names = {p.relative_to(root).as_posix() for p in files}
    extra = sorted(p for p in names-expected if not p.startswith('cvat_export/'))
    missing = sorted(expected-names)
    if not (root/'cvat_export').is_dir():
        missing.append('cvat_export/')
    return files, missing, extra


def check_formats(files):
    errors, counts = [], Counter()
    for p in files:
        ext = p.suffix.lower()
        try:
            if ext == '.csv':
                read_csv(p)
            elif ext == '.json':
                json.loads(p.read_text(encoding='utf-8'))
            elif ext == '.xml':
                ensure(ET.parse(p).findtext('version')=='1.1','CVAT version')
            elif ext == '.ipynb':
                with warnings.catch_warnings(record=True) as w:
                    warnings.simplefilter('always')
                    nbformat.validate(nbformat.reads(p.read_text(),as_version=4))
                for warning in set(str(item.message) for item in w):
                    errors.append(f'{p.name}: {warning}')
            elif ext in ('.md','.py'):
                s = p.read_text(encoding='utf-8')
                ensure(s.strip(),'empty document')
                if ext == '.py':
                    ast.parse(s)
            elif ext == '.pdf':
                pages = PdfReader(p,strict=True).pages
                ensure(len(pages)>0 and all(page.extract_text().strip() for page in pages),'empty PDF')
                if p.name in ('present.pdf','guideline_v0.pdf'):
                    ensure(len(pages)==(5 if p.name=='present.pdf' else 1),'page count')
            elif ext == '.jpg':
                with Image.open(p) as im:
                    ensure(im.format=='JPEG','expected JPEG')
                    im.load()
            else:
                continue
            counts[ext] += 1
        except Exception as err:
            errors.append(f'{p}: {err}')
    return counts,errors


def verify_evidence(root, summary):
    v4 = root/'results/prelabel_v4'
    global_summary = json.loads((v4/'summary.json').read_text())
    action = Counter(r['clip'] for r in read_csv(v4/'actions.csv') if r['action']=='track_stitched')
    all_flags = read_csv(v4/'qc_flags.csv')
    joined_flags = []
    for s in global_summary:
        clip = s['clip']
        d, iaa = v4/clip, root/'results/iaa'/clip
        ensure(s==json.loads((d/'summary.json').read_text()),f'{clip} local summary')
        joined_flags.extend(read_csv(d/'qc_flags.csv'))
        for version,period in [('original','before'),('autofix','after')]:
            tracks = ET.parse(d/f'{clip}_{version}.xml').findall('track')
            seen = Counter({t.get('id'):sum(e.get('outside')=='0' for e in t) for t in tracks})
            ensure((len(tracks),sum(seen.values()),sum(n==1 for n in seen.values()))==
                   tuple(s[k+'_'+period] for k in ('tracks','visible','singletons')),f'{clip}/{version} totals')
            review = read_csv(d/('review_original.csv' if version=='original' else 'review_tracks.csv'))
            ensure(len(review)==len(tracks) and {r['track_id']:int(r['visible_frames']) for r in review}==dict(seen),f'{clip}/{version} review rows')
        counts = summary['per_clip'][clip]
        ensure(counts['visible']==s['visible_after'] and action[clip]==s['stitched'] and
               len(read_csv(d/'qc_flags.csv'))==s['qc_flags'],f'{clip} operations')
        settings = json.loads((iaa/'settings.json').read_text())
        ensure(settings['frames']==list(range(20)) and settings['annotators']==[clip+'_original',clip+'_autofix']
               and settings['iou_thr']==.5 and settings['dev_thr']==5,f'{clip} comparison provenance')
        pairs = read_csv(iaa/'pairwise_metrics.csv')
        matches = read_csv(iaa/'matches.csv')
        ensure({r['label'] for r in pairs}==set(KINDS) and all(r['pair']==f'{clip}_original vs {clip}_autofix' for r in pairs),f'{clip} comparison labels')
        ensure(sum(int(r['matched']) for r in pairs)==sum(r['status']=='matched' for r in matches)
               and sum(int(r['n_a']) for r in pairs)==s['visible_before'] and sum(int(r['n_b']) for r in pairs)==s['visible_after'],f'{clip} comparison counts')
        ensure(sum(int(r['id_switch_candidates']) for r in pairs)==len(read_csv(iaa/'id_switch_candidates.csv')),f'{clip} mapping counts')
    ensure({s['clip'] for s in global_summary}==set(CLIPS) and len(global_summary)==10,'summary clip list')
    ensure(joined_flags==all_flags,'global and per-clip V4 flags differ')


def compare_rows(actual, expected, ignored=()):
    def normalize(rows):
        return [{k:str(v) for k,v in r.items() if k not in ignored} for r in rows]
    return normalize(actual)==normalize(expected)


def check_review(rows):
    for r in rows:
        verdict = r['manual_verdict']
        ensure(verdict in ('PENDING','PASS','FAIL'), 'invalid manual_verdict')
        if verdict != 'PENDING':
            ensure(r['reviewer'].strip() and r['evidence_note'].strip() and
                   all(r[k] in ('PASS','FAIL','N/A') for k in MANUAL[:6]), 'incomplete signed review')
            if verdict == 'FAIL':
                ensure('FAIL' in [r[k] for k in MANUAL[:6]] and r['qc_code'] and r['severity'] in ('heavy','major','minor'),'incomplete defect')
            else:
                ensure(all(r[k]!='FAIL' for k in MANUAL[:6]) and not r['severity'] and not r['qc_code'],'conflicting PASS')


def check_cases(root):
    cases = read_csv(root/'edge_cases.csv')
    ensure(len(cases)>=5 and len({r['ec_id'] for r in cases})==len(cases),'case count/IDs')
    frames = {(r['clip_id'],r['cvat_frame']):'frames/'+r['source_path'] for r in read_csv(root/'results/prelabel_v4/frame_map.csv')}
    cr_ids = {r['cr_id'] for r in read_csv(root/'calibration/change_requests_DRAFT.csv')}
    for r in cases:
        c,f,t = r['clip'],r['frame'],r['track_id']
        ensure(r['source_path']==frames[c,f] and r['evidence_file']==f'results/prelabel_v4/{c}/{c}_autofix.xml','case evidence path')
        track = ET.parse(root/r['evidence_file']).find(f'track[@id="{t}"]')
        ensure(track is not None and track.get('label')==r['label'],'case track')
        visible = [s.get('frame') for s in track if s.get('outside')=='0']
        ensure(f in visible and ';'.join(visible)==r['visible_frames'],'case visible frames')
        if r['cr_id_draft']:
            ensure(r['cr_id_draft'] in cr_ids,'case form reference')
        if r['auto_check']=='TRACK_FRAME_FLAG_LINKED':
            flags = read_csv(root/f'results/prelabel_v4/{c}/qc_flags.csv')
            ensure(any(a['track_id']==t and a['reason']==r['flag'] and a['frame'] in ('',f) for a in flags),'case flag')


def run(root):
    files,missing,extras = inventory(root)
    counts,errors = check_formats(files)
    print('Parsed files:',dict(sorted(counts.items())))
    print('Missing inventory:',missing)
    print('Additional inventory:',extras)
    print('Format diagnostics:',errors)
    sample,findings,summary = build(root)
    snapshot = root/'results/final_qc'
    ensure(json.loads((snapshot/'summary.json').read_text())==summary,'stale QC summary')
    ensure(compare_rows(read_csv(snapshot/'findings.csv'),findings),'stale findings')
    _,rem_findings,rem_summary = build(root,'results/working_labels','{clip}/{clip}_remediated.xml')
    rem_snapshot = root/'results/final_qc_remediated'
    ensure(json.loads((rem_snapshot/'summary.json').read_text())==rem_summary,'stale remediated QC summary')
    ensure(compare_rows(read_csv(rem_snapshot/'findings.csv'),rem_findings),'stale remediated findings')
    ensure(rem_summary['levels'].get('ERROR',0)==0,'working labels still have geometry errors')
    fix_log = read_csv(snapshot/'geometry_fix_log.csv')
    ensure(len(fix_log)==7 and all(r['after_valid']=='True' for r in fix_log),'invalid geometry_fix_log.csv')
    sheet = read_csv(root/'qc2_sheet.csv')
    ensure(compare_rows(sheet,sample,MANUAL),'QC2 selection, evidence or automatic columns differ')
    check_review(sheet)
    check_cases(root)
    verify_evidence(root,summary)
    sources = read_csv(root/'sources.csv')
    ensure(len(sources)==10 and all(list(r)==SOURCES for r in sources) and
           {r['clip_id'] for r in sources}=={f'c{i:02}' for i in range(1,11)},'sources schema/IDs')
    undocumented = [r['clip_id'] for r in sources if not all(r[k].strip() for k in ('source_type','url_or_owner','licence_or_consent'))]
    exports = list((root/'cvat_export').rglob('*.xml'))
    by_clip = {r['clip_id']:set() for r in sources}
    invalid_names = []
    for path in exports:
        match = re.fullmatch(r'.+_(c(?:0[1-9]|10))_([^_]+)',path.stem)
        if match:
            by_clip[match[1]].add(match[2].lower())
        else:
            invalid_names.append(path.name)
    incomplete = []
    for r in sources:
        roles = by_clip[r['clip_id']]
        gold = roles & {'gold','team-gold','teamgold'}
        if r['overlap'] not in ('yes','no') or not roles-gold or (r['overlap']=='yes' and (not gold or len(roles-gold)<2)):
            incomplete.append(r['clip_id'])
    unassigned = [r['clip_id'] for r in sources if r['overlap'] not in ('yes','no')]
    split_valid = not unassigned and sum(r['overlap']=='yes' for r in sources)==2
    private = {f'c{int(r["clip_id"][1:])}' for r in sources if r['overlap']=='no'}
    signed_private = sum(r['clip'] in private and r['manual_verdict']!='PENDING' for r in sheet)
    naming = sum(not re.fullmatch(r'[^/]+_c(?:0[1-9]|10)_\d{3}\.jpg',Path(r['source_path']).name)
                 for r in read_csv(root/'results/prelabel_v4/frame_map.csv'))
    print('Evidence joins and QC snapshot: OK')
    print('V4 baseline QC errors / review events:', summary['levels'])
    print('Remediated working-copy QC errors / review events:', rem_summary['levels'])
    print('QCD-25 missing source evidence:',undocumented)
    print('Export XMLs / unresolved clip packages / invalid filenames:',len(exports),incomplete,invalid_names)
    print('QCD-27 course naming deviations:',naming)
    print('Confirmed 2/8 role split:',split_valid,'; signed private labels:',signed_private)
    print('QC2 verdicts:',dict(Counter(r['manual_verdict'] for r in sheet)))
    # Exit 0 only means these technical checks passed. Coach and gold are separate evidence gates.
    return int(bool(missing or errors or undocumented or not exports or summary['levels'].get('ERROR')
                    or incomplete or invalid_names or not split_valid or signed_private<60 or naming))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    try:
        sys.exit(run(parser.parse_args().root))
    except (OSError, ValueError, KeyError, ET.ParseError) as err:
        print('Validation error:',err,file=sys.stderr)
        sys.exit(2)
