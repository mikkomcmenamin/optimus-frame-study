"""Usable bouts by the frozen rules. Writes results/bouts.csv. usage: bouts.py hand/network-size-ratio"""
import sys, warnings, numpy as np, pandas as pd; warnings.filterwarnings('ignore')
from common import *
K, S, H = load(float(sys.argv[1])); O = overlap(K); B = trunk_blur(K, H); out = []; loss = {}
for name, js in SETS.items():
    for j in (0, 1):
        seen = np.isfinite(H[j]); big = seen & (H[j] >= 300); sc = big & (S[j][:, js].min(1) >= .35); free = sc & (O <= .3); ok = free.copy()
        for a, b in runs(~free):                            # bridge up to 2 missing frames, but never an overlap
            if b-a <= 2 and a > 0 and b < N and (O[a:b] <= .3).all(): ok[a:b] = True
        sharp = B[j] <= 1; loss[(name, j)] = [round(float(x.mean()), 3) for x in (seen, big, sc, free, free & sharp)]
        for a, b in runs(ok):
            if b-a < 24: continue
            # keep the longest stretch in which at least 80% of frames are sharp
            s = np.r_[0, np.cumsum(sharp[a:b]-.8)]; best = (0, 0, 0); 
            for p in range(len(s)):
                q = np.flatnonzero(s[p:] >= s[p])[-1]; best = max(best, (q, p, p+q))
            n, p, q = best
            if n >= 24: out.append(dict(set=name, player=j+1, first=a+p, last=a+q-1, frames=n, seconds=n/24, H_median=np.nanmedian(H[j, a+p:a+q]), sharp=sharp[a+p:a+q].mean(), half='explore' if a+p < SPLIT else 'confirm'))
d = pd.DataFrame(out).sort_values(['set', 'first']).reset_index(drop=True); d['cluster'] = 0
for s, g in d.groupby('set'): d.loc[g.index, 'cluster'] = np.r_[0, np.cumsum(np.diff(g['first']) > 48)]+1
d.to_csv(R/'results/bouts.csv', index=False, float_format='%.3f')
print('share of frames: tracked, H>=300, scores, no overlap, sharp'); [print(k, v) for k, v in loss.items()]
print(d.groupby(['set', 'half', 'player']).agg(bouts=('frames', 'size'), seconds=('seconds', 'sum'), median_s=('seconds', 'median'), longest=('seconds', 'max'), H=('H_median', 'median')).round(1)); print(d.groupby(['set', 'half']).cluster.nunique())
