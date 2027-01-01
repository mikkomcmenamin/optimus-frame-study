"""One improved contact detector, tuned on exploration contacts only (21), checked on the confirmation contacts (45)."""
import json, itertools, numpy as np, warnings; warnings.filterwarnings('ignore')
from common import *
import scipy.ndimage as nd
K, S, H = load(.994); G = ground(); Gi = np.linalg.inv(G); PT = {0: (15, 20, 24), 1: (16, 21, 25)}; V = np.full((2, 2, 3, N), np.nan)
for j in (0, 1):
    for s, pts in PT.items():
        for n, p in enumerate(pts):
            x = K[j][:, p]
            for i in range(1, N):
                if np.isfinite(x[i-1:i+1]).all(): V[j, s, n, i] = np.linalg.norm(warp(Gi[i], x[i][None])[0]-x[i-1])*FPS/H[j, i]
E = json.load(open(R.parents[0]/'events.json')); ev = [(e['start'], e['stop'], np.array(e['plants'])) for e in E]
def det(how, lim, hold, ratio):
    C = []
    for j in (0, 1):
        for s in (0, 1):
            v = {'mean': np.nanmean(V[j, s], 0), 'min': np.nanmin(V[j, s], 0), 'heel': V[j, s, 2], 'ankle': V[j, s, 0]}[how]; v = nd.gaussian_filter1d(np.nan_to_num(v, nan=0), .6)
            for a, b in runs(v < lim):
                if b-a >= hold and a > 5 and v[a-5:a].max() > ratio*lim: C.append(a)
    return np.array(sorted(C))
def score(C, which):
    hit = tot = 0; ch = []; rng = np.random.default_rng(1)
    for a, b, p in [ev[k] for k in which]:
        q = C[(C >= a-2) & (C < b+2)]
        if not len(q): tot += len(p); continue
        r = np.abs(q[:, None]-p).min(0); hit += (r <= 1).sum(); tot += len(p); ch.append(len(p)*np.mean([(np.abs(rng.integers(a, b, len(q))[:, None]-p).min(0) <= 1).mean() for _ in range(300)]))
    return hit/tot, sum(ch)/tot
best = max(itertools.product(('mean', 'min', 'heel', 'ankle'), (.3, .45, .6, .8, 1.1), (2, 3), (1.5, 2.5)), key=lambda p: np.subtract(*score(det(*p), (0, 1)))); C = det(*best)
print('best on exploration', best, 'hit within 1 frame %.2f, chance %.2f' % score(C, (0, 1))); print('confirmation: hit within 1 frame %.2f, chance %.2f' % score(C, (2, 3)), '| contacts found in the match', len(C))
