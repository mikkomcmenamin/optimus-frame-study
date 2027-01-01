"""Background registration between consecutive frames (RANSAC homography, LK features).
usage: camera.py proxy.mp4 first stop out.npz. Result i maps frame i-1 to frame i at proxy scale."""
import sys, numpy as np, cv2
cv2.setNumThreads(1)
path, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES, max(a-1, 0))
ok, img = cap.read(); sc = 2.0
g0 = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None, fx=1/sc, fy=1/sc, interpolation=cv2.INTER_AREA)
idx, H, inl, diff = [], [], [], []
for i in range(max(a, 1), b):
    ok, img = cap.read()
    if not ok: break
    g1 = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None, fx=1/sc, fy=1/sc, interpolation=cv2.INTER_AREA)
    p = cv2.goodFeaturesToTrack(g0, 700, 0.005, 9)
    M, r = np.eye(3), 0
    if p is not None and len(p) > 20:
        q, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p, None, winSize=(21, 21), maxLevel=4)
        st = st.ravel() == 1
        if st.sum() > 20:
            m, mask = cv2.findHomography(p[st], q[st], cv2.RANSAC, 1.5)
            if m is not None: M, r = m, float(mask.mean())
    D = np.diag([sc, sc, 1.0]); H.append(D @ M @ np.linalg.inv(D)); inl.append(r); idx.append(i)
    diff.append(float(np.abs(g1.astype('f4')-g0.astype('f4')).mean())); g0 = g1
np.savez_compressed(out, frame=np.array(idx), H=np.array(H), inlier=np.array(inl), diff=np.array(diff))
