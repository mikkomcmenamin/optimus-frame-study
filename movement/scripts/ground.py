"""Ground-plane motion between consecutive frames, fitted on turf points only, and a held-out check near the players' feet for
both this fit and the audio study's whole-scene fit. usage: ground.py first stop out.npz   (1920-wide proxy, maps i-1 -> i)"""
import sys, glob, numpy as np, cv2, pathlib
cv2.setNumThreads(1); R = pathlib.Path(__file__).resolve().parents[1]; a, b = int(sys.argv[1]), int(sys.argv[2])
HA = np.tile(np.eye(3), (4267, 1, 1))
for f in glob.glob(str(R/'work/audio_copy/cam*.npz')): z = np.load(f); HA[z['frame']] = z['H']
K = np.load(R/'work/tracks0.npz')['kpt']; cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); rng = np.random.default_rng(a)
def warp(H, p): q = np.c_[p, np.ones(len(p))] @ H.T; return q[:, :2]/q[:, 2:]
def turf(im, i):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((h[..., 0] > 28) & (h[..., 0] < 80) & (h[..., 1] > 50)).astype('u1')
    m = cv2.erode(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), 'u1')), np.ones((9, 9), 'u1')); m[:int(.36*m.shape[0])] = 0
    for k in K[:, i]:
        if np.isfinite(k).all(): x0, y0 = k.min(0); x1, y1 = k.max(0); w = .06*(y1-y0); m[max(0, int(y0-w)):int(y1+w), max(0, int(x0-w)):int(x1+w)] = 0
    return m
def get(i): cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, im = cap.read(); return im
im0 = get(max(a, 1)-1); g0 = cv2.cvtColor(im0, cv2.COLOR_BGR2GRAY); H, rows = [], []
for i in range(max(a, 1), b):
    ok, im1 = cap.read()
    if not ok: break
    g1 = cv2.cvtColor(im1, cv2.COLOR_BGR2GRAY); m = turf(im0, i-1); G = np.eye(3); inl = 0
    p = cv2.goodFeaturesToTrack(g0, 1500, .002, 9, mask=m)
    if p is not None and len(p) > 60:
        q0 = warp(HA[i], p[:, 0]).astype('f4')[:, None]; P = dict(winSize=(23, 23), maxLevel=3, flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        q, s, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p, q0.copy(), **P); r, s2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, q, p.copy(), **P)
        ok2 = (s.ravel() == 1) & (s2.ravel() == 1) & (np.linalg.norm(r-p, axis=2).ravel() < .5); p, q = p[ok2, 0], q[ok2, 0]
        if len(p) > 40:
            t = rng.random(len(p)) < .6; M, mk = cv2.findHomography(p[t], q[t], cv2.RANSAC, 1.0)
            if M is not None:
                G, inl = M, mk.mean(); p2, q2 = p[~t], q[~t]; eg = np.linalg.norm(warp(G, p2)-q2, axis=1); ea = np.linalg.norm(warp(HA[i], p2)-q2, axis=1)
                for j in (0, 1):
                    k = K[j, i-1]
                    if not np.isfinite(k).all(): continue
                    size = np.linalg.norm(k[18]-(k[15]+k[16])/2)*1.17; ft = (k[15]+k[16])/2; n = np.linalg.norm(p2-ft, axis=1) < size
                    if n.sum() >= 8: rows.append((i, j, size, n.sum(), np.median(ea[n]), np.median(eg[n])))
    H.append(G); rows.append((i, -1, 0, inl, 0, 0)); im0, g0 = im1, g1
np.savez_compressed(sys.argv[3], frame=np.arange(max(a, 1), max(a, 1)+len(H)), H=np.array(H), check=np.array(rows, 'f4')); print(a, len(H))
