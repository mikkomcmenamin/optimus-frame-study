"""Every frame around each elbow sighting, native pixels x3, turned so the forearm points down, steadied by smoothed keypoints.
usage: elbow_runs.py player side(7|8) first last name"""
import sys, numpy as np, cv2
from scipy.signal import savgol_filter as sg
from common import *
cv2.setNumThreads(1); K, S, H = load(.994); p, e, a, b, name = int(sys.argv[1])-1, int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; F = np.arange(a, b+1)
def fill(x): i = np.arange(len(x)); ok = np.isfinite(x); return np.interp(i, i[ok], x[ok])
E = np.stack([sg(fill(K[p, F, e, k]), 5, 2) for k in (0, 1)], 1); W = np.stack([sg(fill(K[p, F, e+2, k]), 9, 2) for k in (0, 1)], 1); h = np.nanmedian(H[p, F]); Z = 440; q = Z/2/(.07*h); cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, a); T = []; M = []
for i, f in enumerate(F):
    im = cap.read()[1]; u = W[i]-E[i]; th = np.arctan2(u[0], u[1]); c, s = np.cos(th)*q, np.sin(th)*q; m = np.array([[c, -s, 0], [s, c, 0]]); m[:, 2] = Z/2-m[:, :2]@E[i]; M.append(m); t = cv2.warpAffine(im, m, (Z, Z), flags=cv2.INTER_CUBIC); cv2.imwrite(str(R/f'work/elbows/{name}_{f}.png'), t); t = np.clip((t/255.)**.5*255, 0, 255).astype('u1')
    for k, w in (((0, 0, 0), 4), ((0, 255, 255), 1)): cv2.putText(t, str(f), (6, 24), 0, .7, k, w, 16)
    T.append(t)
T += [np.zeros_like(T[0])]*(-len(T) % 6); cv2.imwrite(str(R/f'work/elbows/run_{name}.jpg'), np.vstack([np.hstack(T[i:i+6]) for i in range(0, len(T), 6)]), [1, 90]); np.savez(R/f'work/elbows/run_{name}.npz', F=F, M=np.array(M), H=h, q=q); print(name, len(F), f'H={h:.0f} x{q:.1f}, 1 cm = {h/173*q:.1f} px if 1.73 m')
