"""S1: automatic screen for impossible poses, rules in POSE_SEARCH_PLAN.md. Writes results/pose_screen.csv."""
import numpy as np, pandas as pd
from common import *
cr = lambda a, b: a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]
def measure(K, H):
    """Backward knee bend (deg, >0 = backwards) with foot offset across the shin, for both legs, and signed widths, all per H. K (..., 26, 2)."""
    out = {}
    for s, (h, k, a, t, e) in dict(l=(11, 13, 15, 20, 24), r=(12, 14, 16, 21, 25)).items():
        th, sh, f = K[..., k, :]-K[..., h, :], K[..., a, :]-K[..., k, :], K[..., t, :]-K[..., e, :]; off = cr(sh, f)/np.linalg.norm(sh, axis=-1)/H; b = np.degrees(np.arctan2(cr(th, sh), (th*sh).sum(-1)))
        out[s+'_back'], out[s+'_foot'] = b*np.sign(off), np.abs(off)                # normal bend and foot turn opposite ways, a backward bend turns the same way
    for n, (a, b) in dict(shoulder=(5, 6), hip=(11, 12), ear=(3, 4)).items(): out[n] = (K[..., a, 0]-K[..., b, 0])/H
    return out
def flags(m): return dict(K_l=(m['l_back'] >= 15) & (m['l_foot'] >= .08), K_r=(m['r_back'] >= 15) & (m['r_foot'] >= .08), T=(m['shoulder']*m['hip'] < 0) & (np.abs(m['shoulder']) >= .08) & (np.abs(m['hip']) >= .05), N=(m['ear']*m['shoulder'] < 0) & (np.abs(m['ear']) >= .03) & (np.abs(m['shoulder']) >= .08))
USE = dict(K_l=[11, 13, 15, 20, 24], K_r=[12, 14, 16, 21, 25], T=[5, 6, 11, 12], N=[3, 4, 5, 6]); MIN = dict(K_l=2, K_r=2, T=3, N=3)
if __name__ == '__main__':
    K, S, H = load(.994); O = overlap(K); B = trunk_blur(K, H); rows = []; m = measure(K, H); F = flags(m)
    for c, f in F.items():
        ok = (S[:, :, USE[c]] >= .35).all(-1); print(c, 'frames judged', ok.sum(1))
        for p in (0, 1):
            for a, b in runs(f[p] & ok[p]):
                if b-a >= MIN[c]: w = slice(a, b); rows.append(dict(code=c, player=p+1, first=a, last=b-1, n=b-a, peak=np.nanmax(m[c[-1]+'_back'][p, w]) if c[0] == 'K' else np.nanmax(np.abs(m['shoulder'][p, w])), overlap=np.nanmax(O[w]), blur=np.nanmax(B[p, w]), H=np.nanmedian(H[p, w]), score=S[p, w][:, USE[c]].min()))
    d = pd.DataFrame(rows).sort_values(['code', 'first']); d.to_csv(R/'results/pose_screen.csv', index=False, float_format='%.2f'); print(len(d), 'runs'); print(d.groupby('code').n.agg(['size', 'sum', 'max'])); print(d.to_string(float_format='%.2f'))
