"""Strip sheet around tracked ball. usage: strip.py out.jpg step first stop"""
import sys, cv2, numpy as np, pandas as pd, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; d = pd.read_csv(R/'data/ball.csv').set_index('frame'); st, a, b = map(int, sys.argv[2:5]); cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); T = []
for f in range(a, b, st):
    t = np.zeros((96, 96, 3), 'u1')
    if f in d.index:
        r = d.loc[f]; cap.set(1, f); ok, im = cap.read(); w = max(int(r.d*2.2), 26); im = cv2.copyMakeBorder(im, 200, 200, 200, 200, 0); x, y = int(r.x)+200, int(r.y)+200; t = cv2.resize(im[y-w:y+w, x-w:x+w], (96, 96), interpolation=cv2.INTER_AREA)
    cv2.putText(t, str(f), (2, 11), 0, .38, (0, 0, 0), 3); cv2.putText(t, str(f), (2, 11), 0, .38, (0, 255, 255), 1); T.append(t)
while len(T) % 20: T.append(T[-1]*0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[i:i+20]) for i in range(0, len(T), 20)]), [1, 88]); print(len(T))
