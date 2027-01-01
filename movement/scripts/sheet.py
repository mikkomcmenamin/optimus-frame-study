"""Contact sheet of exact frames. usage: sheet.py video out.jpg cols width frame [frame ...]"""
import sys, cv2, numpy as np
cv2.setNumThreads(2)
v, out, cols, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = [int(x) for x in sys.argv[5:]]
cap = cv2.VideoCapture(v); T = []
for f in F:
    cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = cap.read(); assert ok, f
    im = cv2.resize(im, (w, round(im.shape[0]*w/im.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (8, 30), 0, .9, (0, 0, 0), 5); cv2.putText(im, str(f), (8, 30), 0, .9, (0, 255, 255), 2); T.append(im)
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[i:i+cols]) for i in range(0, len(T), cols)]), [1, 88])
