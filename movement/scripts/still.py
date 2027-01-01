"""Standing phases: both ankles' ground speed and the trunk's ground speed stay low. Lists durations only."""
import numpy as np, warnings; warnings.filterwarnings('ignore')
from common import *
K, S, H = load(.994); G = ground(); import scipy.ndimage as nd
for j in (0, 1):
    v = np.full((3, N), np.nan)
    for n, pts in enumerate(([15], [16], [5, 6, 11, 12])):
        c = K[j][:, pts].mean(1)
        for i in range(2, N-2):
            M = G[i+2] @ G[i+1] @ G[i] @ G[i-1]; p = c[i-2]
            if np.isfinite(c[[i-2, i+2]]).all(): v[n, i] = np.linalg.norm(warp(M, p[None])[0]-c[i+2])/4*FPS/H[j, i]
    for lim in (.15, .3, .5):
        ok = nd.binary_closing(np.nan_to_num(nd.median_filter(v, (1, 5)), nan=9).max(0) < lim, np.ones(5)); r = sorted([(b-a)/24 for a, b in runs(ok)], reverse=True)[:5]; w = max(runs(ok), key=lambda q: q[1]-q[0], default=None); print('player', j+1, 'speed limit %.2f H/s' % lim, 'longest standing phases (s)', np.round(r, 2), 'longest at frames', w)
