import copy
import csv
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'qc'))
from final_qc import CLIPS, audit_xml, build, frame_integrity, geometry, read_csv, stratify
from validate_package import check_review


class FinalQcTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = ROOT/'results/prelabel_v4'
        cls.frame_map = {(r['clip_id'],int(r['cvat_frame'])):r for r in read_csv(p/'frame_map.csv')}
        cls.schema = {s['name']:s for s in json.loads((p/'labels.json').read_text())}
        cls.base = ET.parse(p/'c1/c1_autofix.xml').getroot()
        for t in cls.base.findall('track'):
            cls.base.remove(t)

    def inspect(self, frames, label='traffic_light', second_id=None):
        xml = copy.deepcopy(self.base)
        t = ET.SubElement(xml,'track',id='1',label=label)
        for f,out,occ,color in frames:
            e = ET.SubElement(t,'box',frame=str(f),outside=out,occluded=occ,keyframe='1',xtl='1',ytl='1',xbr='3',ybr='4')
            for k,v in [('type','vehicle'),('color',color)]:
                ET.SubElement(e,'attribute',name=k).text=v
        if second_id is not None:
            duplicate = copy.deepcopy(t)
            duplicate.set('id', second_id)
            xml.append(duplicate)
        return audit_xml(xml,'c1',self.frame_map,self.schema)

    def test_real_transition_requires_review(self):
        rows, issues,_ = self.inspect([(18,'0','0','red'),(19,'0','1','green')])
        self.assertEqual(len(rows),2)
        self.assertEqual({x['check'] for x in issues},{'OCCLUSION_TRANSITION','ATTRIBUTE_TRANSITION'})
        self.assertTrue(all(x['level']=='REVIEW' for x in issues))

    def test_outside_breaks_adjacency(self):
        rows,issues,stats = self.inspect([(0,'0','0','green'),(1,'1','0','green'),(4,'0','0','red'),(5,'1','0','red')])
        self.assertEqual([r['frame'] for r in rows],[0,4])
        self.assertEqual(stats['adjacent_attribute_pairs'],0)
        self.assertEqual([i['check'] for i in issues],['REAPPEARANCE'])

    def test_dense_gap_and_missing_end(self):
        _,issues,_ = self.inspect([(0,'0','0','red'),(2,'0','0','red')])
        self.assertTrue({'DENSE_GAP','MISSING_END'} <= {i['check'] for i in issues})

    def test_invalid_enum_duplicate_id_and_boolean(self):
        _,issues,_ = self.inspect([(19,'0','yes','blue')],second_id='1')
        self.assertTrue({'TRACK_ID','ATTRIBUTE_VALUE','OCCLUDED_INVALID'} <= {i['check'] for i in issues if i['level']=='ERROR'})

    def test_class_shape_mismatch(self):
        _,issues,_ = self.inspect([(19,'0','0','red')],label='unknown')
        self.assertTrue({'ATTRIBUTE_KEYS','CLASS_GEOMETRY','UNKNOWN_CLASS'} <= {i['check'] for i in issues})

    def test_immutable_change(self):
        xml = copy.deepcopy(self.base)
        t = ET.SubElement(xml,'track',id='1',label='drivable')
        for f,area in [(18,'alternative'),(19,'direct')]:
            e = ET.SubElement(t,'polygon',frame=str(f),outside='0',occluded='0',keyframe='1',points='0,0;1,0;1,1')
            ET.SubElement(e,'attribute',name='area_type').text=area
        _,issues,_ = audit_xml(xml,'c1',self.frame_map,self.schema)
        self.assertTrue({'IMMUTABLE_CHANGE','ATTRIBUTE_TRANSITION'} <= {i['check'] for i in issues})

    def test_bad_shapes(self):
        for s in ['<polygon points="0,0;3,3;0,3;3,0"/>','<polyline points="0,0;0,0"/>',
                  '<box xtl="1" ytl="1" xbr="0" ybr="2"/>','<polyline points="0,0;nan,1"/>',
                  '<polyline points="0,0;1280,0"/>']:
            with self.subTest(s=s), self.assertRaises(ValueError):
                geometry(ET.fromstring(s),1280,720)

    def test_sample_is_unique_reproducible_and_covers_strata(self):
        rows = [dict(clip=c,label=k,frame=f,track_id=str(i)) for c in CLIPS
                for i,k in enumerate(self.schema) for f in range(7)]
        sample = stratify(rows)
        self.assertEqual(sample,stratify(rows))
        self.assertEqual(Counter(r['clip'] for r in sample),Counter(dict.fromkeys(CLIPS,8)))
        self.assertEqual(len({tuple(r.items()) for r in sample}),80)
        self.assertEqual({(r['clip'],r['label']) for r in sample},{(r['clip'],r['label']) for r in rows})

    def test_pixel_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            v4 = Path(d)
            data = [r.copy() for r in self.frame_map.values()]
            data[0]['pixel_sha256'] = '0'*64
            with (v4/'frame_map.csv').open('w',newline='') as f:
                w = csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                frame_integrity(ROOT,v4)

    def test_unsigned_pass_is_rejected(self):
        row = read_csv(ROOT/'qc2_sheet.csv')[0]
        row['manual_verdict']='PASS'
        with self.assertRaisesRegex(ValueError,'incomplete signed review'):
            check_review([row])

    def test_working_labels_have_zero_geometry_errors(self):
        _, _, rem_summary = build(ROOT, 'results/working_labels', '{clip}/{clip}_remediated.xml')
        self.assertEqual(rem_summary['levels'].get('ERROR', 0), 0)
        self.assertEqual(rem_summary['counts']['visible'], 2872)
        self.assertEqual(rem_summary['counts']['tracks'], 1084)
        log_rows = read_csv(ROOT/'results/final_qc/geometry_fix_log.csv')
        self.assertEqual(len(log_rows), 7)
        self.assertTrue(all(r['after_valid'] == 'True' for r in log_rows))


if __name__=='__main__':
    unittest.main()
