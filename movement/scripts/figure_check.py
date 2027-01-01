"""figures/keypoint_check.jpg: marks (white) against network (orange) on 8 evenly spaced usable marked frames."""
import numpy as np, pandas as pd, cv2
from common import *
K, S, H = load(.994); O = overlap(K); B = trunk_blur(K, H); m = pd.read_csv(R/'data/marks.csv'); m = m[(m.pas == 1) & (m.video == 'match')]; net = dict(l_shoulder=5, r_shoulder=6, l_elbow=7, r_elbow=8, l_wrist=9, r_wrist=10, l_hip=11, r_hip=12, l_knee=13, r_knee=14, l_ankle=15, r_ankle=16, l_heel=24, r_heel=25, l_toe=20, r_toe=21, crown=17); ok, T = [], []
for i, g in m.groupby('id'):
    f = int(g.frame.iloc[0]); g = g.set_index('joint'); u = [j for j in net if g.state[j] > 0]; e = [np.median([np.linalg.norm(K[p, f, net[j]]-g.loc[j, ['x', 'y']].to_numpy(float)) for j in u])/H[p, f] for p in (0, 1)]
    if np.isfinite(e).any() and np.nanmin(e) < .1:
        p = int(np.nanargmin(e))
        if O[f] <= .3 and B[p, f] <= 1: ok.append((i, f, p, g, u))
W, N_ = (255, 255, 255), (20, 130, 255)
for i, f, p, g, u in [ok[k] for k in np.linspace(0, len(ok)-1, 8).astype(int)]:
    im = cv2.imread(str(R/f'work/frames/{i}.jpg')); P = K[p, f]; x0, y0 = P.min(0); x1, y1 = P.max(0); s = 900/(1.25*(y1-y0)); A = np.array([[s, 0, 320-(x0+x1)/2*s], [0, s, -(y0-.14*(y1-y0))*s]]); t = cv2.warpAffine(im, A, (640, 900), flags=cv2.INTER_AREA); t = np.clip((t/255.)**.75*255, 0, 255).astype('u1'); q = lambda v: tuple(int(z) for z in A[:, :2] @ np.asarray(v, float)+A[:, 2])
    for d in 'lr':
        for a, b in (('shoulder', 'elbow'), ('elbow', 'wrist'), ('hip', 'knee'), ('knee', 'ankle'), ('heel', 'toe')):
            a, b = f'{d}_{a}', f'{d}_{b}'; cv2.line(t, q(P[net[a]]), q(P[net[b]]), N_, 2, 16)
            if g.state[a] > 0 and g.state[b] > 0: cv2.line(t, q(g.loc[a, ['x', 'y']]), q(g.loc[b, ['x', 'y']]), W, 2, 16)
    for j in net: cv2.circle(t, q(P[net[j]]), 5, N_, -1, 16)
    for j in u: cv2.circle(t, q(g.loc[j, ['x', 'y']]), 6, W, -1, 16)
    [cv2.putText(t, f'frame {f}', (12, 30), 0, .8, c, w, 16) for c, w in (((0, 0, 0), 4), (W, 2))]; T.append(t)
cv2.imwrite(str(R/'figures/keypoint_check.jpg'), np.vstack([np.hstack(T[:4]), np.hstack(T[4:])]), [1, 90])
