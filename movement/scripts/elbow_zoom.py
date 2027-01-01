"""Tight native zooms (x6) on one elbow over consecutive frames. usage: elbow_zoom.py out.jpg player side(7|8) half_width_%H frame..."""
import sys, numpy as np, cv2
from common import *
cv2.setNumThreads(2); K, S, H = load(.994); p, e, r = int(sys.argv[2])-1, int(sys.argv[3]), float(sys.argv[4])/100; F = list(map(int, sys.argv[5:])); cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, F[0]); f = F[0]; T = []
for g in F:
    while f < g: cap.grab(); f += 1
    im = cap.read()[1]; f += 1; c = K[p, g, e]; q = 330/(r*H[p, g]); t = cv2.warpAffine(im, np.array([[q, 0, 330-q*c[0]], [0, q, 330-q*c[1]]]), (660, 660), flags=cv2.INTER_LANCZOS4); t = np.clip((t/255.)**.55*255, 0, 255).astype('u1'); cv2.line(t, (14, 640), (14+int(.05*H[p, g]*q), 640), (255, 255, 255), 5); cv2.putText(t, f'{g} ({g/24:.2f}s) x{q:.1f}', (8, 30), 0, .8, (0, 0, 0), 5, 16); cv2.putText(t, f'{g} ({g/24:.2f}s) x{q:.1f}', (8, 30), 0, .8, (0, 255, 255), 2, 16); T.append(t)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[i:i+3]) for i in range(0, len(T), 3)]), [1, 92])
