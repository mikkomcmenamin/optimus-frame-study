"""S1 on synthetic figures with the measured joint errors: catch rate per true angle and false alarms on normal human poses."""
import numpy as np
from figure3d import *
from posescreen import measure, flags
r = np.random.default_rng(11); SD = np.full(26, 1.6); SD[[11, 12]] = 1.9; SD[[13, 14]] = 1.2; SD[[15, 16]] = 1.03; SD[[20, 21]] = 2.2; SD[[24, 25]] = 2.0; SD[[3, 4]] = 1.6; N = 4000
def run(mod, n=N):
    out = []
    for _ in range(n): p = human(r); mod(p); K = keypoints(view(joints(p), r.uniform(-180, 180), r.uniform(0, 15)))+r.normal(0, 1, (26, 2))*SD[:, None]*8; K[[11, 12], 1] -= .039*800; m = measure(K, 800.); f = flags(m); out.append([bool(f['K_l']), bool(f['K_r']), bool(f['T']), bool(f['N']), m['l_foot'] >= .08])
    return np.array(out)
h = run(lambda p: None); print('normal human poses, single frames flagged %%: knee (per leg) %.2f, trunk %.2f, head %.2f' % (100*h[:, :2].mean(), 100*h[:, 2].mean(), 100*h[:, 3].mean()))
for a in (15, 25, 35, 45, 60): x = run(lambda p: p.update(l_leg=(p['l_leg'][0], -a, *p['l_leg'][2:])), 1500); print('knee %d deg backwards: caught %.0f%% of all views, %.0f%% when the foot is side-on' % (a, 100*x[:, 0].mean(), 100*x[x[:, 4], 0].mean()))
for a in (100, 120, 150, 180): x = run(lambda p: p.update(chest=p['pelvis']+a, head=p['pelvis']+a), 1500); print('chest turned %d from pelvis: caught %.0f%%' % (a, 100*x[:, 2].mean()))
for a in (120, 150, 180): x = run(lambda p: p.update(head=p['chest']+a), 1500); print('head turned %d from chest: caught %.0f%%' % (a, 100*x[:, 3].mean()))
