"""Local turf motion around each foot (LK on grass next to the foot), so parallax does not masquerade as foot speed. Silent video only.
usage: ground.py proxy.mp4 motion.npz first stop out.npz"""
import sys, numpy as np, cv2
cv2.setNumThreads(1); path, mot, a, b, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
M = np.load(mot); K = M['kpt']; H = M['H']; ht = M['height']; FT = [(15, 20, 24), (16, 21, 25)]; cap = cv2.VideoCapture(path); cap.set(1, max(a-1, 0)); g0 = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY); R = np.full((b-a, 2, 2, 3), np.nan)
def warp(h, p): q = np.c_[p, np.ones(len(p))]@h.T; return q[:, :2]/q[:, 2:]
LIMB = [(11, 13), (13, 15), (12, 14), (14, 16), (15, 20), (16, 21)]
for i in range(max(a, 1), b):
    ok, im = cap.read()
    if not ok: break
    g1 = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); mask = np.zeros(g0.shape, 'u1')
    for p in (0, 1):                                                             # exclude both players' legs in the previous frame
        if np.isfinite(K[p, i-1]).all():
            for u, v in LIMB: cv2.line(mask, tuple(int(q) for q in K[p, i-1, u]), tuple(int(q) for q in K[p, i-1, v]), 255, max(8, int(ht[p, i-1]*.11)))
    for p in (0, 1):
        for s in (0, 1):
            if not np.isfinite(K[p, i-1]).all() or not np.isfinite(ht[p, i-1]): continue
            c = K[p, i-1, list(FT[s])].mean(0); r = ht[p, i-1]*.22; gx, gy = np.meshgrid(np.linspace(-1.6, 1.6, 11)*r, np.linspace(-.35, .8, 7)*r); q = (np.c_[gx.ravel(), gy.ravel()]+c).astype('f4')
            k = (q[:, 0] > 20) & (q[:, 0] < 1900) & (q[:, 1] > 20) & (q[:, 1] < 994); q = q[k]
            if len(q) < 12: continue
            q = q[mask[q[:, 1].astype(int), q[:, 0].astype(int)] == 0]
            if len(q) < 12: continue
            g = warp(H[i], q).astype('f4'); n, st, er = cv2.calcOpticalFlowPyrLK(g0, g1, q.reshape(-1, 1, 2), g.reshape(-1, 1, 2).copy(), winSize=(25, 25), maxLevel=2, flags=cv2.OPTFLOW_USE_INITIAL_FLOW); n = n.reshape(-1, 2); st = st.ravel() == 1
            back, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, n.reshape(-1, 1, 2), None, winSize=(25, 25), maxLevel=3); good = st & (st2.ravel() == 1) & (np.linalg.norm(back.reshape(-1, 2)-q, axis=1) < 1.5)
            if good.sum() < 8: continue
            d = n[good]-q[good]; m = np.median(d, 0); R[i-a, p, s] = [*m, np.median(np.linalg.norm(d-m, axis=1))]
    g0 = g1
np.savez_compressed(out, first=a, R=R); print(a, b, 'tracked share', np.isfinite(R[..., 0]).mean().round(3), 'median spread px', np.nanmedian(R[..., 2]).round(2))
