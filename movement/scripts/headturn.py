"""(a) head+chest crops at 32 evenly spread random moments; (b) strips of body turns (shoulder line flips side within 1.5 s), every 3rd frame. From the 1920 proxy."""
import numpy as np, cv2, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from common import *
K, S, H = load(.994); O = overlap(K); rng = np.random.default_rng(11); V = str(R/'work/p1920i.mp4')
def grab(f): cap = cv2.VideoCapture(V); cap.set(1, int(f)); return cap.read()[1]
def crop(f, c, half, size, txt):
    cv2.setNumThreads(1); im = grab(f); q = size[0]/2/(half/2); c = c/2; t = cv2.warpAffine(im, np.array([[q, 0, size[0]/2-q*c[0]], [0, q, size[1]/2-q*c[1]]]), size, flags=cv2.INTER_CUBIC); t = np.clip((t/255.)**.6*255, 0, 255).astype('u1')
    for k, w in (((0, 0, 0), 4), ((0, 255, 255), 2)): cv2.putText(t, txt, (6, 24), 0, .6, k, w, 16)
    return t
neck = K[:, :, 18]; ok = np.isfinite(H) & (H > 550) & np.isfinite(neck).all(-1) & (S[:, :, [5, 6, 17, 18]].min(-1) > .5) & (neck[..., 0] > 250) & (neck[..., 0] < 3590) & (neck[..., 1] > 200)
J = []
for k in range(32):
    a, b = k*N//32, (k+1)*N//32; c = [(p, f) for p in (0, 1) for f in range(a, b) if ok[p, f]]
    if c: p, f = c[rng.integers(len(c))]; J.append((f, neck[p, f]+[0, .06*H[p, f]], .24*H[p, f], (380, 380), f'{f} P{p+1}'))
w = (K[:, :, 5, 0]-K[:, :, 6, 0])/H; T = []
for p in (0, 1):
    f = 0
    while f < N-36:
        s = w[p, f:f+36]; g = ok[p, f:f+36]
        if g.mean() > .9 and np.nanmax(abs(s)) > 0 and abs(s[0]) > .11 and abs(s[-1]) > .11 and s[0]*s[-1] < 0: T.append((p, f)); f += 60
        else: f += 1
print('head crops', len(J), 'turns', [(p+1, f) for p, f in T]); T = [T[i] for i in np.linspace(0, len(T)-1, min(5, len(T))).astype(int)] if T else []
hip = np.nanmean(K[:, :, 11:13], 2); L = [(f+i*3, np.where(np.isfinite(hip[p, f+i*3]), hip[p, f+i*3], neck[p, f+i*3])-[0, .02*H[p, f]], .33*H[p, f], (200, 340), f'{f+i*3} P{p+1}') for p, f in T for i in range(12)]
with ThreadPoolExecutor(6) as ex: A = list(ex.map(lambda a: crop(*a), J)); B = list(ex.map(lambda a: crop(*a), L))
A += [np.zeros_like(A[0])]*(-len(A) % 8); cv2.imwrite(str(R/'work/cand/heads_random.jpg'), np.vstack([np.hstack(A[i:i+8]) for i in range(0, len(A), 8)]), [1, 88])
if B: cv2.imwrite(str(R/'work/cand/turns.jpg'), np.vstack([np.hstack(B[i:i+12]) for i in range(0, len(B), 12)]), [1, 88])
