"""Largest, steadiest elbows in the match (native pixels, scale bar = 5 % of body height) and the uncovered robots for comparison."""
import numpy as np, cv2, glob
from concurrent.futures import ThreadPoolExecutor
from common import *
K, S, H = load(.994); O = overlap(K); C = []
for p in (0, 1):
    for e, s, h in ((7, 5, 9), (8, 6, 10)):
        v = np.full(N, np.nan); v[1:-1] = np.linalg.norm(K[p, 2:, e]-K[p, :-2, e], axis=-1)/4; sc = H[p]/(1+(v/4)**2); ok = np.isfinite(sc) & (S[p, :, [e, s, h]].min(0) > .6) & (K[p, :, e] > 120).all(-1) & (K[p, :, e, 0] < 3720) & (K[p, :, e, 1] < 1900); sc[~ok] = 0
        for _ in range(4): i = int(sc.argmax()); C.append((sc[i], p, e, s, h, i, v[i])); sc[max(0, i-72):i+72] = 0
C = sorted(C, reverse=True)[:12]
def crop(im, c, r, Hh, txt):
    q = 260/r; t = cv2.warpAffine(im, np.array([[q, 0, 260-q*c[0]], [0, q, 260-q*c[1]]]), (520, 520), flags=cv2.INTER_CUBIC); t = np.clip((t/255.)**.65*255, 0, 255).astype('u1'); L = int(.05*Hh*q); cv2.line(t, (14, 500), (14+L, 500), (255, 255, 255), 5); cv2.putText(t, txt, (8, 28), 0, .7, (0, 0, 0), 4, 16); cv2.putText(t, txt, (8, 28), 0, .7, (0, 255, 255), 2, 16); return t
def match(a):
    cv2.setNumThreads(1); sc, p, e, s, h, i, v = a; cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, i); im = cap.read()[1]; return crop(im, K[p, i, e], .17*H[p, i], H[p, i], f'match {i} ({i/24:.1f}s) P{p+1}{"LR"[e-7]}')
with ThreadPoolExecutor(6) as ex: T = list(ex.map(match, C))
cv2.imwrite(str(R/'work/cand/elbow_best.jpg'), np.vstack([np.hstack(T[i:i+4]) for i in range(0, 12, 4)]), [1, 92]); print([(c[5], c[1]+1, round(c[6], 1), round(H[c[1], c[5]])) for c in C])
import pandas as pd
m = pd.read_csv(R/'data/marks.csv'); m = m[(m.video != 'match') & (m.pas == 1)]; G = []
for (vid, i, f), g in m.groupby(['video', 'id', 'frame']):
    g = g.set_index('joint'); P = lambda j: g.loc[j, ['x', 'y']].to_numpy(float); im = cv2.imread(str(R/f'work/frames/{i}.jpg')); hh = np.linalg.norm(P('crown')-(P('l_hip')+P('r_hip'))/2)+sum(np.linalg.norm(P(f'{d}_hip')-P(f'{d}_knee'))+np.linalg.norm(P(f'{d}_knee')-P(f'{d}_ankle')) for d in 'lr')/2
    for d in 'lr':
        if g.state[f'{d}_elbow'] == 2: G.append(crop(im, P(f'{d}_elbow'), .17*hh, hh, f'{i} {f} {d}'))
print(len(G), vid); G = G[::max(1, len(G)//8)][:8]; G += [np.zeros_like(G[0])]*(8-len(G)); cv2.imwrite(str(R/'work/cand/elbow_ref.jpg'), np.vstack([np.hstack(G[:4]), np.hstack(G[4:])]), [1, 92])
