"""Straightened forearms (elbow top, wrist bottom) at one scale: match front/back views vs the uncovered robots. Ruler ticks every 1 % of body height. Two scales are reported: body height, and elbow-to-wrist length."""
import numpy as np, cv2, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from common import *
K, S, H = load(.994); O = overlap(K); W, L = 300, 420
def strip(im, e, w, Hh, txt):
    u = (w-e)/np.linalg.norm(w-e); n = np.array([u[1], -u[0]]); q = W/(.16*Hh); M = np.array([n*q, u*q]); c = (e+w)/2; t = np.array([W/2, L/2])-M@c; o = cv2.warpAffine(im, np.c_[M, t], (W, L), flags=cv2.INTER_CUBIC); o = np.clip((o/255.)**.6*255, 0, 255).astype('u1')
    for k in range(-8, 9): x = int(W/2+k*W/16); cv2.line(o, (x, L//2-(9 if k % 5 else 16)), (x, L//2+(9 if k % 5 else 16)), (0, 255, 255), 1)
    for k, z in (((0, 0, 0), 4), ((0, 255, 255), 1)): cv2.putText(o, txt, (4, 20), 0, .5, k, z, 16)
    return o
w = abs(K[:, :, 5, 0]-K[:, :, 6, 0])/H; C = []
for p in (0, 1):
    for e, h in ((7, 9), (8, 10)):
        v = np.full(N, np.nan); v[1:-1] = np.linalg.norm(K[p, 2:, e]-K[p, :-2, e], axis=-1)/4; l = np.linalg.norm(K[p, :, e]-K[p, :, h], axis=-1)/H[p]; ok = (w[p] > .17) & (H[p] > 750) & (S[p, :, [e, h]].min(0) > .6) & (v/H[p] < .006) & (l > .115) & (K[p, :, [e, h]] > 100).all((0, 2)) & (K[p, :, h, 1] < 1950) & (K[p, :, [e, h], 0].max(0) < 3740); sc = np.where(ok, H[p]/(1+(v/3)**2), 0)
        for _ in range(6):
            if sc.max() <= 0: break
            i = int(sc.argmax()); C.append((p, e, h, i, l[i])); sc[max(0, i-60):i+61] = 0
def one(a): cv2.setNumThreads(1); p, e, h, i, l = a; cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, i); return strip(cap.read()[1], K[p, i, e], K[p, i, h], H[p, i], f'{i} P{p+1}{"LR"[e-7]} {l*100:.1f}')
with ThreadPoolExecutor(6) as ex: T = list(ex.map(one, C))
m = pd.read_csv(R/'data/marks.csv'); m = m[(m.video != 'match') & (m.pas == 1)]; G = []
for (vid, i, f), g in m.groupby(['video', 'id', 'frame']):
    g = g.set_index('joint'); P = lambda j: g.loc[j, ['x', 'y']].to_numpy(float); hh = np.linalg.norm(P('crown')-(P('l_hip')+P('r_hip'))/2)+sum(np.linalg.norm(P(f'{d}_hip')-P(f'{d}_knee'))+np.linalg.norm(P(f'{d}_knee')-P(f'{d}_ankle')) for d in 'lr')/2
    for d in 'lr':
        if g.state[f'{d}_elbow'] == 2 and g.state[f'{d}_wrist'] == 2: G.append((i, d, strip(cv2.imread(str(R/f'work/frames/{i}.jpg')), P(f'{d}_elbow'), P(f'{d}_wrist'), hh, f'{i} {d} {np.linalg.norm(P(f"{d}_elbow")-P(f"{d}_wrist"))/hh*100:.1f}')))
print(len(T), len(G)); g = [x[2] for x in G if x[0][0] == 'g'][::3][:4]+[x[2] for x in G if x[0][0] == 'w'][::3][:4]; T = T[:24]+g; T += [np.zeros_like(T[0])]*(-len(T) % 8); cv2.imwrite(str(R/'work/cand/armwidth.jpg'), np.vstack([np.hstack(T[i:i+8]) for i in range(0, len(T), 8)]), [1, 92])
