"""Full-resolution strips around candidates. usage: candidates.py out_prefix player:first:last[:pad] ..."""
import sys, numpy as np, cv2, pathlib
from concurrent.futures import ProcessPoolExecutor
from common import *
SRC = str(R.parents[1]/'source/match.mp4')
def one(a):
    cv2.setNumThreads(1); out, spec = a; v = list(map(int, spec.split(':'))); p, f0, f1 = v[0]-1, v[1], v[2]; pad = v[3] if len(v) > 3 else 3; z = np.load(R/'work/tracks0.npz')['kpt'][p]*2; F = np.unique(np.linspace(max(0, f0-pad), min(N-1, f1+pad), 8).round().astype(int)); w = z[max(0, f0-pad):f1+pad+1].reshape(-1, 2)
    cap = cv2.VideoCapture(SRC); cap.set(1, int(F[0])); f = int(F[0]); T = []
    size = 1.3*np.nanmax([np.nanmax(np.ptp(z[g], 0)) for g in range(max(0, f0-pad), min(N, f1+pad+1)) if np.isfinite(z[g]).all()])
    for g in F:
        while f < g: cap.grab(); f += 1
        im = cap.read()[1]; f += 1; k = z[g] if np.isfinite(z[g]).all() else w; c = (np.nanmin(k, 0)+np.nanmax(k, 0))/2; s = 560/size; A = np.array([[s, 0, 280-s*c[0]], [0, s, 280-s*c[1]]]); t = cv2.warpAffine(im, A, (560, 560), flags=cv2.INTER_AREA); t = np.clip((t/255.)**.7*255, 0, 255).astype('u1'); [cv2.putText(t, str(g), (10, 32), 0, .9, q, wd, 16) for q, wd in (((0, 0, 0), 5), ((0, 255, 255), 2))]; T.append(t)
    T += [np.zeros_like(T[0])]*(8-len(T)); cv2.imwrite(f'{out}_{v[0]}_{f0}.jpg', np.vstack([np.hstack(T[:4]), np.hstack(T[4:])]), [1, 90]); return spec
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: print(list(ex.map(one, [(sys.argv[1], s) for s in sys.argv[2:]])))
