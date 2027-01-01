"""Known-answer tests. Run from movement/: python -m unittest discover -s tests. Needs pandas too"""
import sys, unittest, pathlib, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from estimators import envelope_ratio, gravity, peak_speed
from common import runs, warp, overlap
from figure3d import human, joints, view, keypoints
from posescreen import measure, flags
class T(unittest.TestCase):
    def test_ratio_without_noise(self):
        r = np.random.default_rng(0); c = np.repeat(np.arange(20), 200); a, b = (np.cos(r.uniform(-1, 1, 4000)) for _ in 'ab'); self.assertAlmostEqual(envelope_ratio(1.3*a, b, c)[0], 1.3, delta=.01)
    def test_ratio_ignores_image_scale(self):
        r = np.random.default_rng(1); c = np.repeat(np.arange(20), 200); s = np.repeat(r.uniform(.3, 3, 20), 200); a, b = (np.cos(r.uniform(-1, 1, 4000)) for _ in 'ab'); self.assertAlmostEqual(envelope_ratio(a*s, b*s, c)[0], envelope_ratio(a, b, c)[0], places=9)
    def test_gravity_real_time_and_sped_up(self):
        t = np.arange(12)/24
        for k in (1, 1.25): y = 500-900*t*k+.5*9.81*(100/.22)*(k*t)**2; self.assertAlmostEqual(gravity(t, y, np.full(12, 100.)), 9.81*k*k, places=6)
    def test_peak_speed_constant(self): self.assertAlmostEqual(peak_speed(np.arange(20)*10.), 240)
    def test_runs(self): self.assertEqual(runs(np.array([0, 1, 1, 0, 1], bool)), [(1, 3), (4, 5)])
    def test_overlap(self):
        K = np.zeros((2, 1, 2, 2)); K[0, 0] = [[0, 0], [10, 10]]; K[1, 0] = [[5, 0], [15, 10]]; self.assertAlmostEqual(overlap(K)[0], .5)
    def test_hidden_player_keeps_overlap(self):
        K = np.zeros((2, 4, 2, 2)); K[0, :] = [[0, 0], [10, 10]]; K[1, :] = [[5, 0], [15, 10]]; K[1, 1:3] = np.nan; self.assertTrue(np.allclose(overlap(K), .5))
    def test_backward_knee_side_view(self):
        r = np.random.default_rng(5); p = human(r); p.update(pelvis=90, chest=90, head=90, l_leg=(10, -35, 0, 0, 0), r_leg=(10, 35, 0, 0, 0)); m = measure(keypoints(view(joints(p), 0, 0)), 800.)
        self.assertAlmostEqual(m['l_back'], 35, places=3); self.assertAlmostEqual(m['r_back'], -35, places=3)
    def test_reversed_trunk_and_head(self):
        r = np.random.default_rng(6); p = human(r); p.update(pelvis=0, chest=180, head=0, lean=0); f = flags(measure(keypoints(view(joints(p), 0)), 800.)); self.assertTrue(f['T'] and f['N'])
        p.update(chest=0); f = flags(measure(keypoints(view(joints(p), 0)), 800.)); self.assertFalse(f['T'] or f['N'])
    def test_ground_fit_recovers_known_motion(self):
        r = np.random.default_rng(2); g = cv2.GaussianBlur(r.integers(0, 255, (500, 900)).astype('u1'), (0, 0), 1.2); H = np.array([[1.01, .004, 6.], [-.003, 1.008, -4.], [4e-6, 9e-6, 1]]); w = cv2.warpPerspective(g, H, (900, 500))
        p = cv2.goodFeaturesToTrack(g[60:440, 60:840].copy(), 600, .01, 9)+60; q, s, _ = cv2.calcOpticalFlowPyrLK(g, w, p.astype('f4'), None, winSize=(23, 23), maxLevel=3); k = s.ravel() == 1; M, _ = cv2.findHomography(p[k], q[k], cv2.RANSAC, 1.)
        x = np.array([[200., 200], [700, 300], [450, 400]]); self.assertLess(np.abs(warp(M, x)-warp(H, x)).max(), .15)
if __name__ == '__main__': unittest.main()
