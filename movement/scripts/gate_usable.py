"""Keypoint gate repeated on frames that satisfy the bout rules (tracked, no overlap, sharp), and after removing the mean bias per joint.
Bias is estimated on exploration frames and applied to confirmation frames (and the reverse)."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from common import *
K, S, H = load(.994); O = overlap(K); B = trunk_blur(K, H); e = pd.read_csv(R/'results/keypoint_validation.csv'); e = e[e.group == 'match'].copy(); m = pd.read_csv(R/'data/marks.csv'); m = m[m.pas == 1]; idx = dict(l_shoulder=5, r_shoulder=6, l_elbow=7, r_elbow=8, l_hip=11, r_hip=12, l_knee=13, r_knee=14, l_ankle=15, r_ankle=16); use, pl = {}, {}
for i, g in m[m.video == 'match'].groupby('id'):
    f = int(g.frame.iloc[0]); g = g.set_index('joint'); u = [j for j in idx if g.state[j] > 0]; d = [np.median([np.linalg.norm(K[p, f, idx[j]]-g.loc[j, ['x', 'y']].to_numpy(float)) for j in u])/H[p, f] if u else np.nan for p in (0, 1)]
    if np.isfinite(d).any() and np.nanmin(d) < .1: p = int(np.nanargmin(d)); pl[i] = p+1; use[i] = O[f] <= .3 and B[p, f] <= 1 and H[p, f] >= 300
print('tracked player found for', len(pl), 'of 160 marked frames; usable by the bout rules', sum(use.values())); e['usable'] = e.id.map(use).fillna(False).astype(bool); e['player'] = e.id.map(pl)
q = e[e.usable].copy(); O_ = ['crown', 'shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle', 'heel', 'toe']; b = e.groupby(['kind', 'half'])[['ex', 'ey']].mean(); ot = {'explore': 'confirm', 'confirm': 'explore'}
q['res'] = [np.hypot(r.ex-0*b.ex[(r.kind, ot[r.half])], r.ey-b.ey[(r.kind, ot[r.half])]) for r in q.itertuples()]; g = q.groupby('kind')
t = pd.DataFrame(dict(n=g.size(), med=g.err.median(), p90=g.err.quantile(.9), swap=100*g.swap.mean(), med_debiased=g.res.median(), p90_debiased=g.res.quantile(.9), sd_x=g.ex.std(), sd_y=g.ey.std())).reindex(O_).round(2); t['gate'] = np.where((t.med <= 2.5) & (t.p90 <= 6) & ~(t.swap > 5), 'PASS', 'fail'); t['gate_debiased'] = np.where((t.med_debiased <= 2.5) & (t.p90_debiased <= 6) & ~(t.swap > 5), 'PASS', 'fail')
t.to_csv(R/'results/keypoint_summary_usable.csv'); print(t.to_string()); print('by track player, median err:'); print(q.groupby(['player', 'kind']).err.median().unstack().round(2).to_string())
# joint-angle error (image plane) for knee and elbow on usable frames, network versus marks
pp = {}
for i, g in m[m.video == 'match'].groupby('id'):
    if not use.get(i): continue
    f = int(g.frame.iloc[0]); g = g.set_index('joint'); P = lambda j: g.loc[j, ['x', 'y']].to_numpy(float); ang = lambda a, b, c: np.degrees(np.arccos(np.clip((a-b)@(c-b)/np.linalg.norm(a-b)/np.linalg.norm(c-b), -1, 1)))
    for n, tr in (('knee', 'hip knee ankle'), ('elbow', 'shoulder elbow wrist')):
        for s, o in (('l', 0), ('r', 1)):
            js = [f'{s}_{x}' for x in tr.split()]; kk = {'knee': (11, 13, 15), 'elbow': (5, 7, 9)}[n]
            if g.loc[js, 'state'].min() > 0: pp.setdefault(n, []).append(ang(*[K[pl[i]-1, f, k+o] for k in kk])-ang(*map(P, js)))
for n, v in pp.items(): print(n, 'angle error deg: n', len(v), 'bias %.1f' % np.mean(v), 'median abs %.1f' % np.median(np.abs(v)), 'p90 %.1f' % np.percentile(np.abs(v), 90))
# marker-to-marker angle error on the 30 repeats
