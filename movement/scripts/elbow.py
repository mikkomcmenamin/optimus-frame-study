"""Native-resolution elbow close-ups. usage: elbow.py out.jpg first last step   (match, both players, sharpest-looking scale kept)"""
import sys, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from common import *
SRC = str(R.parents[1]/'source/match.mp4'); a, b, st = map(int, sys.argv[2:5]); z = np.load(R/'work/tracks0.npz')['kpt']*2; F = list(range(a, b+1, st))
def chunk(G):
    cv2.setNumThreads(1); cap = cv2.VideoCapture(SRC); cap.set(1, G[0]); f = G[0]; o = []
    for g in G:
        while f < g: cap.grab(); f += 1
        im = cap.read()[1]; f += 1; w = cv2.resize(im, (760, 401), interpolation=cv2.INTER_AREA); cv2.putText(w, f'{g}  {g/24:.2f}s', (8, 385), 0, .8, (0, 255, 255), 2, 16); row = [w]
        for p in (0, 1):
            for e, s, h in ((7, 5, 9), (8, 6, 10)):
                k = z[p, g]; t = np.zeros((401, 401, 3), 'u1')
                if np.isfinite(k).all():
                    r = 1.25*max(np.linalg.norm(k[e]-k[s]), np.linalg.norm(k[e]-k[h]), 60); c = k[e]; q = 200/r; t = cv2.warpAffine(im, np.array([[q, 0, 200-q*c[0]], [0, q, 200-q*c[1]]]), (401, 401), flags=cv2.INTER_CUBIC); t = np.clip((t/255.)**.7*255, 0, 255).astype('u1')
                cv2.putText(t, f'P{p+1} {"LR"[e-7]}', (8, 385), 0, .8, (0, 255, 255), 2, 16); row.append(t)
        o.append(np.hstack(row))
    return o
C = [list(c) for c in np.array_split(F, min(6, len(F)))]; C = [[int(x) for x in c] for c in C]
with ThreadPoolExecutor(6) as ex: L = sum(ex.map(chunk, C), [])
cv2.imwrite(sys.argv[1], np.vstack(L), [1, 90]); print(len(L))
