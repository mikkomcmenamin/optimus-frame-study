"""Contact sheet of the showcase video, one frame every 1.5 s, split over 6 readers."""
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from common import R
V = str(R.parents[1]/'source/footage.f401.mp4'); c = cv2.VideoCapture(V); n = int(c.get(7)); print(n, c.get(5), c.get(3), c.get(4)); F = list(range(12, n, 36)); P = [F[i::6] for i in range(6)]
def one(fs):
    cv2.setNumThreads(1); c = cv2.VideoCapture(V); o = {}
    for f in fs:
        c.set(1, f); ok, im = c.read()
        if ok: t = cv2.resize(im, (384, 216), interpolation=cv2.INTER_AREA); cv2.putText(t, str(f), (6, 22), 0, .6, (0, 0, 0), 4, 16); cv2.putText(t, str(f), (6, 22), 0, .6, (0, 255, 255), 1, 16); o[f] = t
    return o
D = {}
with ThreadPoolExecutor(6) as ex: [D.update(o) for o in ex.map(one, P)]
T = [D[f] for f in sorted(D)]
for k in range(0, len(T), 54): u = T[k:k+54]; u += [np.zeros_like(T[0])]*(-len(u) % 6); cv2.imwrite(str(R/f'work/elbows/showcase{k//54}.jpg'), np.vstack([np.hstack(u[i:i+6]) for i in range(0, len(u), 6)]), [1, 85])
