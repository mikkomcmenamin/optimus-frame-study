"""Foot state from ground speed (ground-plane motion removed), checked against marked foot states and the earlier study's 66 contacts.
Threshold chosen on exploration frames only. Counts and timing error only, no gait statistic."""
import json, sys, numpy as np, pandas as pd
from common import *
K, S, H = load(1.0); G = ground(); Gi = np.linalg.inv(G); PT = {0: (15, 20, 24), 1: (16, 21, 25)}; V = np.full((2, 2, N), np.nan)
for j in (0, 1):
    for s, pts in PT.items():
        p = K[j][:, pts]; ok = np.isfinite(p).all((1, 2)) & (S[j][:, pts].min(1) >= .3)
        for i in range(1, N-1):
            if ok[i-1:i+2].all(): a = warp(Gi[i], p[i]); b = warp(G[i+1], p[i]); V[j, s, i] = np.median(np.linalg.norm(np.stack([a-p[i-1], p[i+1]-b]).mean(0), axis=1))*FPS/H[j, i]
M = pd.read_csv(R/'data/marks.csv'); M = M[(M.video == 'match') & (M.pas == 1)]; rows = []
for (i, f), g in M.groupby(['id', 'frame']):
    g = g.set_index('joint'); u = g[g.state > 0]; u = u[~u.index.str.contains('waist|crown')]; f = int(f)
    if len(u) < 4: continue
    net = dict(l_shoulder=5, r_shoulder=6, l_elbow=7, r_elbow=8, l_wrist=9, r_wrist=10, l_hip=11, r_hip=12, l_knee=13, r_knee=14, l_ankle=15, r_ankle=16, l_heel=24, r_heel=25, l_toe=20, r_toe=21)
    e = [np.median([np.linalg.norm(K[j, f, net[q]]-u.loc[q, ['x', 'y']].to_numpy(float)) for q in u.index])/H[j, f] for j in (0, 1)]
    if not np.isfinite(e).any() or np.nanmin(e) > .08: continue
    j = int(np.nanargmin(e))
    for s, q in ((0, g.l_foot.iloc[0]), (1, g.r_foot.iloc[0])):
        if q in ('down', 'up') and np.isfinite(V[j, s, f]): rows.append((f, j, s, q == 'down', V[j, s, f]))
d = pd.DataFrame(rows, columns='frame player foot down speed'.split()); ex = d.frame < SPLIT
acc = lambda q, t: ((q.speed < t) == q.down)[q.down].mean()/2+((q.speed < t) == q.down)[~q.down].mean()/2
T = max(np.arange(.2, 3, .05), key=lambda t: acc(d[ex], t)); print('feet with marked state', len(d), d.down.sum(), 'down; threshold %.2f H/s, balanced accuracy explore %.2f confirm %.2f' % (T, acc(d[ex], T), acc(d[~ex], T))); print(d.groupby('down').speed.describe().round(2))
C = []
for j in (0, 1):
    for s in (0, 1):
        v = V[j, s]; low = v < T
        for a, b in runs(low):
            if b-a >= 2 and a > 3 and np.nanmax(v[a-3:a], initial=0) > T*1.5: C.append((a, j, s, b-a))
C = np.array(sorted(C)); pd.DataFrame(C, columns='frame player foot length'.split()).to_csv(R/'data/contacts.csv', index=False)
E = json.load(open(R.parents[0]/'events.json')); t = lambda q, ev: np.array([np.min(np.abs(q-x)) for x in ev])
for e in E:
    q = C[(C[:, 0] >= e['start']-3) & (C[:, 0] < e['stop']+3), 0]; r = t(q, e['plants']) if len(q) else np.array([]); sg = np.array([q[np.argmin(np.abs(q-x))]-x for x in e['plants']])
    rng = np.random.default_rng(0); nul = np.mean([(t(rng.integers(e['start'], e['stop'], len(q)), e['plants']) <= 1).mean() for _ in range(400)])
    print(e['start'], 'marked', len(e['plants']), 'found', len(q), 'within 1 frame %.2f (chance %.2f), within 2 %.2f, median signed %+.1f' % ((r <= 1).mean(), nul, (r <= 2).mean(), np.median(sg)))
print('contacts found', len(C), 'explore', (C[:, 0] < SPLIT).sum(), 'per player', np.bincount(C[:, 1]))
