import contextlib
import io
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import audit
import waist
from compare import match_shots
from sound import counts
from waist import crossing,paired_strength

RESULTS=Path(__file__).with_name('results')

class Controls(unittest.TestCase):
    def test_synthetic_opaque_surface(self):
        # A uniformly opaque plane with two brighter painted regions.
        a=np.full((150,200),30.0)
        a[69:81,50:72]=90
        a[69:81,128:150]=90
        self.assertEqual(crossing(a[75],100,160,1.5),(71,128))
        self.assertGreater(paired_strength(a,100,75,160),0)
        self.assertIsNone(crossing(a[48],100,160,1.5))

    def test_shift_control(self):
        hits=counts(np.array([.15,.33,.74]),np.array([.15,.33,.74]),1,.025)
        self.assertEqual(hits[0],3)
        self.assertLess(hits.mean(),1)
        self.assertEqual(hits[-1],3)
        self.assertEqual(hits[100],0)

    def test_sequence_order(self):
        b=np.eye(70,dtype=np.float32)
        a=b[7:50].copy()
        self.assertEqual(list(match_shots(a,b,[0,len(a)]))[0][:4],(0,43,7,43))
        self.assertFalse(list(match_shots(a[::-1],b,[0,len(a)])))

class Widths(unittest.TestCase):
    def setUp(self):
        self.a=np.full((150,200),30.0)
        self.a[69:81,50:72]=90
        self.a[69:81,128:150]=90

    def test_settings_that_miss_an_edge_are_counted(self):
        # Rows 67 and 83 fall outside the light markings, so 3 of 5 rows work.
        self.assertEqual(waist.width_summary(self.a,100,75,160),(.3563,12,.3563,.3563))

    def test_unmeasurable_frame_is_kept_as_blank(self):
        self.assertEqual(waist.width_summary(self.a,100,30,160),('',0,'',''))

    def test_gap_reading_ignores_a_sheen_that_stops_the_detector(self):
        row=np.full(300,15.0)
        row[:110]=row[190:]=70
        row[125:130]=30
        self.assertEqual(crossing(row,150,160,1.5),(129,190))
        self.assertEqual(waist.gap_edges(row,150),(109,190))

    def test_gap_reading_is_blank_when_one_side_stays_dark(self):
        row=np.full(300,15.0)
        row[190:]=70
        self.assertIsNone(waist.gap_edges(row,150))

    def test_gap_reading_is_blank_when_a_glint_comes_first(self):
        row=np.full(300,15.0)
        row[:60]=row[190:]=70
        row[100:110]=70
        self.assertIsNone(waist.gap_edges(row,150))

class Audit(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'results'
        shutil.copytree(RESULTS,self.root)
        quiet=contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__,None,None,None)

    def edit(self,name,old,new):
        text=(self.root/name).read_bytes().decode()
        self.assertEqual(text.count(old),1)
        (self.root/name).write_bytes(text.replace(old,new).encode())

    def test_published_results_pass(self):
        audit.audit(self.root)

    def test_wrong_event_table_is_reported_and_not_overwritten(self):
        self.edit('events.csv','168,185,7.70833,7.23,-478.33,0','168,185,7.70833,7.23,-478.33,1')
        before=(self.root/'events.csv').read_bytes()
        with self.assertRaisesRegex(ValueError,'events.csv'):
            audit.audit(self.root)
        self.assertEqual((self.root/'events.csv').read_bytes(),before)

    def test_wrong_fraction_outside_the_headline_rows_is_reported(self):
        self.edit('profiles.csv','162,1082,1.3,2655,2815,2707,2756,0.3063','162,1082,1.3,2655,2815,2707,2756,0.3963')
        with self.assertRaisesRegex(ValueError,'profiles.csv'):
            audit.audit(self.root)

    def test_wrong_hit_count_is_reported_at_every_tolerance(self):
        path=self.root/'audio.json'
        for i in range(4):
            a=json.loads((RESULTS/'audio.json').read_text())
            a['tests'][i]['by_window'][0]+=1
            path.write_text(json.dumps(a))
            with self.subTest(ms=a['tests'][i]['ms']),self.assertRaisesRegex(ValueError,'audio.json'):
                audit.audit(self.root)

    def test_width_table_must_agree_with_the_sensitivity_grid(self):
        rows=(self.root/'widths.csv').read_text()
        self.assertIn('outdoor,162,2730,1074,160,0.35,17,',rows)
        self.edit('widths.csv','outdoor,162,2730,1074,160,0.35,17,','outdoor,162,2730,1074,160,0.35,20,')
        with self.assertRaisesRegex(ValueError,'widths.csv'):
            audit.audit(self.root)

    def test_wrong_joint_share_is_reported(self):
        line=(self.root/'joint.csv').read_text().splitlines()[-1]
        self.edit('joint.csv',line,line+'9')
        with self.assertRaisesRegex(ValueError,'joint.csv'):
            audit.audit(self.root)

if __name__=='__main__':
    unittest.main()
