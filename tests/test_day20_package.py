import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'qc'))

from final_qc import read_csv
from gold_compare import decision
from iaa_video import compare, geometry, kappa, match, measure, shapes
from prelabel_acceptance import acceptance
from prepare_package import HISTORICAL, SCENES, TODO, frame_outputs, recheck, source_checks
from render_package import overlap_summary, table


def light(f, color, x=0, outside=0):
    return (f'<box frame="{f}" outside="{outside}" xtl="{x}" ytl="0" '
            f'xbr="{x+10}" ybr="10"><attribute name="color">{color}</attribute></box>')


def track(tid, label, *keys):
    return f'<track id="{tid}" label="{label}">' + ''.join(keys) + '</track>'


def xml(folder, name, *tracks):
    path = folder/name
    path.write_text('<annotations><version>1.1</version><meta><task><stop_frame>2</stop_frame>'
                    '</task></meta>'+''.join(tracks)+'</annotations>',encoding='utf-8')
    return path


class Day20Tests(unittest.TestCase):
    def test_synthetic_video_metrics(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            a = xml(folder,'a.xml',track(0,'traffic_light',light(0,'red'),light(1,'green'),light(2,'green')),
                    track(1,'lane','<polyline frame="0" points="0,20;10,20"/>'))
            b = xml(folder,'b.xml',
                    track(5,'traffic_light',light(0,'red'),light(1,'red'),light(2,'red',outside=1)),
                    track(6,'traffic_light',light(2,'green')),
                    track(7,'traffic_light',light(2,'green',x=20)),
                    track(8,'lane','<polyline frame="0" points="10,23;0,23"/>'))
            results = compare(shapes(a),shapes(b))
        lights = results['traffic_light']
        self.assertEqual((lights['a'],lights['b'],lights['matched']),(3,4,3))
        self.assertAlmostEqual(lights['f1'],6/7)
        self.assertAlmostEqual(lights['kappa']['color']['value'],.4)
        self.assertEqual(lights['id_switch'],{'a':0,'b':1})
        self.assertEqual([r['frame'] for r in lights['flicker']['a']],[1])
        self.assertEqual(lights['flicker']['b'],[])
        self.assertEqual(results['lane']['polyline_mean_px'],3)
        self.assertEqual(results['lane']['f1'],1)

    def test_sparse_box_and_outside(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            path = xml(folder,'a.xml',track(2,'traffic_light',light(0,'red',x=0),
                                           light(2,'green',x=4,outside=1)))
            found = shapes(path)
        self.assertEqual(found['traffic_light',1]['2'][0].bounds,(2,0,12,10))
        self.assertEqual(found['traffic_light',1]['2'][1],{'color':'red'})
        self.assertNotIn(('traffic_light',2),found)

    def test_matching_thresholds(self):
        def item(kind, coords):
            return geometry(kind,coords),{},kind
        a = {'x':item('box',[0,0,10,10])}
        self.assertEqual(len(match(a,{'y':item('box',[0,0,5,10])})),1)
        self.assertEqual(match(a,{'y':item('box',[0,0,4,10])}),[])
        a = {'x':item('polyline',[0,0,10,0])}
        self.assertEqual(len(match(a,{'y':item('polyline',[10,5,0,5])})),1)
        self.assertEqual(match(a,{'y':item('polyline',[10,6,0,6])}),[])
        a = {'x':item('polygon',[0,0,10,0,10,10,0,10])}
        self.assertEqual(len(match(a,{'y':item('polygon',[0,0,5,0,5,10,0,10])})),1)
        self.assertIsNone(kappa([('red','red')]))

    def test_missing_exports_have_no_metrics(self):
        with tempfile.TemporaryDirectory() as temp:
            summary = measure(Path(temp))
        self.assertEqual(set(summary['v0']['c02']),{'missing'})
        self.assertTrue(all(TODO in item for item in overlap_summary(summary,'v1')))
        self.assertIn('| F1 |',table(('F1',),[(.5,)]))

    def test_synthetic_acceptance_actions(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            clip = root/'cvat_export/c02'
            clip.mkdir(parents=True)
            original = [track(i,'traffic_light',light(0,'red')) for i in range(5)]
            xml(root,'base.xml',*original)
            xml(clip,'c02_ann1.xml',*original[:2],track(2,'traffic_light',light(0,'green')))
            (clip/'c02_ann1_edits.json').write_text(json.dumps({
                'base':'base.xml', 'merge':[{'target':1,'sources':[3]}],
                'relabel':[], 'attrs':{'1':{'color':'green'},'2':{'color':'green'}},
                'delete':{'traffic_light':{'4':'artifact'}},
                'missed':[{'label':'lane','where':'fixture'}], 'open_cases':[],
            }), encoding='utf-8')
            (clip/'c02_ann1_track_log.csv').write_text(
                'track_id,label,action,detail\n0,traffic_light,keep,\n'
                '1,traffic_light,merge_target,\n1,traffic_light,attr,\n2,traffic_light,attr,\n'
                '3,traffic_light,merge,\n4,traffic_light,delete,\n',encoding='utf-8')
            result = acceptance(root,'c02')
            self.assertEqual(result['counts'],dict(keep=1,edit=2,merge=1,delete=1))
            self.assertEqual((result['missed'],result['final_tracks']),(1,3))

    def test_scene_counts_multi_category_once_per_clip(self):
        rows = [dict(clip_id='c01',scene=f'{SCENES[0]} | {SCENES[1]} | {SCENES[0]}',
                     source_type='youtube_standard',url_or_owner='fixture',licence_or_consent='standard')]
        result = source_checks(rows)
        self.assertEqual(result['rejected'],['c01'])
        self.assertEqual([r['verified'] for r in result['scenes']],[1,1,0,0])

    def test_prelabel_counts_and_groups(self):
        result = acceptance(ROOT,'c02')
        self.assertEqual(result['counts'],dict(keep=4,edit=19,merge=60,delete=55))
        self.assertEqual((result['total'],result['missed'],result['final_tracks']),(138,3,23))
        self.assertEqual([len(v) for v in result['error_groups'].values()],[2,6,3])

    def test_recheck_preserves_existing_pass(self):
        history = read_csv(ROOT/HISTORICAL)
        before = copy.deepcopy(history)
        rows = recheck(history)
        self.assertEqual(history,before)
        self.assertEqual(len(rows),46)
        known = next(r for r in rows if (r['clip'],r['frame'],r['track_id'])==('c5','5','19'))
        self.assertEqual(known['manual_attributes'],'PASS')
        self.assertIn('đèn xanh',known['recheck_reason'])

    def test_copy_and_hash_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'frames/c2').mkdir(parents=True)
            (root/'frames/c2/a.jpg').write_bytes(b'fixture')
            rows = {('c2',0):{'source_path':'c2/a.jpg','group':'unassigned'}}
            assigned, renamed = frame_outputs(root,rows,True)
            self.assertEqual(assigned[0]['group'],'overlap')
            self.assertEqual(renamed[0]['new'],'frames_std/c02/BTSD_c02_001.jpg')
            (root/renamed[0]['new']).write_bytes(b'bad bytes')
            with self.assertRaisesRegex(ValueError,'không khớp'):
                frame_outputs(root,rows,False)

    def test_decision_uses_signed_sample_and_order(self):
        good = dict(manual_verdict='PASS',reviewer='Fixture reviewer', evidence_note='Fixture',
                    clip_group='private',severity='')
        review = [dict(good) for _ in range(60)]
        sources = [dict(clip_id=f'c{i:02}',scene=s,source_type='creative_commons',
                        url_or_owner=f'source{i}',licence_or_consent='CC BY')
                   for i,s in enumerate(SCENES*2,1)]
        forms = [dict(cr_id='fixture',status='đã duyệt')]
        self.assertEqual(decision(review,sources,forms,[])['verdict'],'Release')
        for r in review[:3]:
            r.update(manual_verdict='FAIL',severity='major')
        self.assertEqual(decision(review,sources,forms,[])['verdict'],'Release')
        review[3].update(manual_verdict='FAIL',severity='major')
        self.assertEqual(decision(review,sources,forms,[])['verdict'],'Rework')
        sources[0]['licence_or_consent']=TODO
        self.assertEqual(decision(review,sources,forms,[])['verdict'],'Hold')
        review[0]['severity']='heavy'
        self.assertEqual(decision(review,sources,forms,[])['verdict'],'Rework')
        self.assertIn('59/60',decision(review[:-1],sources,forms,[])['reason'])


if __name__ == '__main__':
    unittest.main()
