"""Link ball candidates over time with camera motion removed (dynamic programming, gaps up to 10 frames). Writes data/ball.csv."""
import numpy as np, glob, pathlib, pandas as pd
R = pathlib.Path(__file__).resolve().parents[1]; c = np.concatenate([np.load(f)['c'] for f in sorted(glob.glob(str(R/'work/ball[0-4].npz')))])
H = np.tile(np.eye(3), (4267, 1, 1))
for f in sorted(glob.glob(str(R/'work/audio_copy/cam*.npz'))): z = np.load(f); H[z['frame']] = z['H']
c[:, 5] /= 1-np.minimum(.8, np.pi/4*c[:, 3]**2/61**2)          # turf share of the ring, ball area removed
c = c[(c[:, 5] > .06) & (c[:, 3] > 12) & (c[:, 6] > .1) & (c[:, 7] > .1) & (c[:, 2] > 430)]; fr = c[:, 0].astype(int); N = 4267; idx = [np.flatnonzero(fr == i) for i in range(N)]
mix = np.minimum(c[:, 6], .6)*np.minimum(c[:, 7], .6)/.25; node = 1.2*np.minimum(mix, 1)+.8*(c[:, 4]-.72)/.28+.4*(c[:, 5]-.3)/.7-.9
best = node.copy(); prev = -np.ones(len(c), int); GAP = 10
cum = {}
for i in range(N):
    if not len(idx[i]): continue
    M = np.eye(3)
    for g in range(1, GAP+1):
        j = i-g
        if j < 0: break
        M = M @ H[j+1]                                     # maps frame j to frame i
        if not len(idx[j]): continue
        p = np.c_[c[idx[j], 1:3], np.ones(len(idx[j]))] @ M.T; p = p[:, :2]/p[:, 2:]
        q = c[idx[i], 1:3]; D = np.linalg.norm(q[:, None]-p[None], axis=2)/np.maximum(c[idx[i], 3][:, None], 12)
        ds = np.abs(np.log(c[idx[i], 3][:, None]/c[idx[j], 3][None])); t = best[idx[j]][None]-.35*D/g**.5-1.5*ds-.25*(g-1); t[D > 2.5*g+1] = -1e9
        k = t.argmax(1); v = t[np.arange(len(k)), k]+node[idx[i]]; u = v > best[idx[i]]; best[idx[i][u]] = v[u]; prev[idx[i][u]] = idx[j][k[u]]
used = np.zeros(N, bool); rows = []; seg = 0
for e in np.argsort(-best):                                 # best chains first, no two chains share a frame
    if best[e] < 4: break
    ch = []; k = e
    while k >= 0 and not used[fr[k]]: ch.append(k); k = prev[k]
    if len(ch) < 7: continue
    a, b = fr[ch[-1]], fr[ch[0]]
    if used[a:b+1].any(): continue
    used[a:b+1] = True; rows += [(seg, *c[k][:8]) for k in ch[::-1]]; seg += 1
d = pd.DataFrame(rows, columns='seg frame x y d fill green col white'.split()).sort_values('frame'); d.to_csv(R/'data/ball.csv', index=False, float_format='%.2f')
print('chains', seg, 'frames with ball', len(d), 'of', N, d.groupby('seg').frame.agg(['min', 'max', 'count']).sort_values('min').values.tolist())
