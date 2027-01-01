"""Showcase elbows at native 4K: short runs of frames around each bent-arm moment, tracked by template match."""
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from common import R
V = str(R.parents[1]/'source/footage.f401.mp4')
RUNS = {'indoors': (2388, 1740, 1329, 170, range(2364, 2409, 4)), 'sprint': (1488, 1702, 1159, 170, range(1477, 1500, 2)), 'shelf': (2820, 2109, 851, 150, range(2798, 2843, 4)), 'shelf2': (2676, 1759, 884, 150, range(2654, 2699, 4))}
def run(k):
    cv2.setNumThreads(1); f0, x0, y0, r, F = RUNS[k]; c = cv2.VideoCapture(V); G = {}; c.set(1, min(F))
    for f in range(min(F), max(F)+1): ok, im = c.read(); G[f] = im
    P = {f0: (x0, y0, 1.)}
    for step in (1, -1):
        x, y = x0, y0; f = f0
        while f+step in G:
            a, b = (cv2.cvtColor(G[g], 6) for g in (f, f+step)); q = 130; t = a[max(0, y-q):y+q, max(0, x-q):x+q]; X, Y = max(0, x-q-90), max(0, y-q-90); w = b[Y:y+q+90, X:x+q+90]
            if min(w.shape) < 2*q or min(t.shape) < 2*q: break
            m = cv2.matchTemplate(w, t, 5); _, s, _, l = cv2.minMaxLoc(m); x, y = X+l[0]+q, Y+l[1]+q; f += step; P[f] = (x, y, s)
            if s < .5: break
    T = []
    for f in F:
        if f not in P: continue
        x, y, s = P[f]; t = cv2.warpAffine(G[f], np.array([[400/(2*r), 0, 200-x*400/(2*r)], [0, 400/(2*r), 200-y*400/(2*r)]]), (400, 400), flags=cv2.INTER_LANCZOS4)
        t = np.clip((t/255.)**.5*255, 0, 255).astype('u1'); cv2.putText(t, f'{k} {f} m{s:.2f}', (6, 22), 0, .55, (0, 0, 0), 4, 16); cv2.putText(t, f'{k} {f} m{s:.2f}', (6, 22), 0, .55, (0, 255, 255), 1, 16); T.append(t)
    T += [np.zeros((400, 400, 3), 'u1')]*(-len(T) % 4); cv2.imwrite(str(R/f'work/show/run_{k}.jpg'), np.vstack([np.hstack(T[i:i+4]) for i in range(0, len(T), 4)]), [1, 92]); return k, len(P)
with ThreadPoolExecutor(4) as ex: print(*ex.map(run, RUNS))
