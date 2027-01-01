"""Untracked stretches per player, and a sheet of whole frames from the long ones."""
import numpy as np, cv2
from common import *
K, S, H = load(.994); F = []
for p in (0, 1):
    g = [(a, b) for a, b in runs(~np.isfinite(H[p]))]; print('player', p+1, 'untracked frames', sum(b-a for a, b in g), 'longest', sorted(((b-a, a, b-1) for a, b in g), reverse=True)[:14]); F += [(f, p+1) for a, b in g if b-a >= 8 for f in range(a+2, b, 8)]
F = sorted(set(F)); cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); T = []; f = 0; im = None
for g, p in F:
    while f <= g: ok = cap.grab(); f += 1
    im = cap.retrieve()[1]; t = cv2.resize(im, (380, 200), interpolation=cv2.INTER_AREA); k = K[1-(p-1), g]
    if np.isfinite(k).all(): a, b = k.min(0)/3840*380, k.max(0)/3840*380; cv2.rectangle(t, tuple(int(v) for v in a), tuple(int(v) for v in b), (0, 160, 255), 1)
    cv2.putText(t, f'{g} P{p}?', (6, 192), 0, .6, (0, 255, 255), 2, 16); T.append(t)
print(len(T)); T += [np.zeros_like(T[0])]*(-len(T) % 7); cv2.imwrite(str(R/'work/gaps.jpg'), np.vstack([np.hstack(T[i:i+7]) for i in range(0, len(T), 7)]), [1, 88])
