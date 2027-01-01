"""Ball candidates per frame by colour and roundness on the turf (no network). usage: ball.py first stop out.npz
Candidate = compact blob that is white/blue/red inside a green neighbourhood. Diameter from the blob's area."""
import sys, numpy as np, cv2, pathlib
cv2.setNumThreads(1); R = pathlib.Path(__file__).resolve().parents[1]; a, b = int(sys.argv[1]), int(sys.argv[2])
cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); cap.set(cv2.CAP_PROP_POS_FRAMES, a); out = []
for i in range(a, b):
    ok, im = cap.read()
    if not ok: break
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv)
    green = ((h > 28) & (h < 75) & (s > 55)).astype('u1')
    white = (s < 85) & (v > 95); blue = (h > 95) & (h < 125) & (s > 70) & (v > 50); red = ((h < 8) | (h > 168)) & (s > 70) & (v > 90)
    m = ((white | blue | red) & (green == 0)).astype('u1')
    m[:60, 130:620] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (7, 7))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (5, 5)))
    ring = cv2.blur(green.astype('f4'), (61, 61)); n, lab, st, ce = cv2.connectedComponentsWithStats(m)
    for k in range(1, n):
        x, y, w, hh, A = st[k]
        if not (7 <= w <= 110 and 7 <= hh <= 110 and .6 < w/hh < 1.7): continue
        fill = A/(np.pi/4*w*hh); cx, cy = ce[k]; g = ring[int(cy), int(cx)]
        col = (blue | red)[y:y+hh, x:x+w][lab[y:y+hh, x:x+w] == k].mean(); wh = white[y:y+hh, x:x+w][lab[y:y+hh, x:x+w] == k].mean()
        if fill > .72: out.append((i, cx, cy, np.sqrt(4*A/np.pi), fill, g, col, wh, w, hh))
np.savez_compressed(sys.argv[3], c=np.array(out, 'f4')); c = np.array(out); print(a, len(out), len(np.unique(c[:, 0]))/(b-a))
