"""Accumulated drift of the ground-plane motion over 24 frames near the players' feet. usage: drift.py part parts out.npy"""
import sys, glob, numpy as np, cv2, pathlib
cv2.setNumThreads(1); R = pathlib.Path(__file__).resolve().parents[1]; p0, n = int(sys.argv[1]), int(sys.argv[2])
G = np.tile(np.eye(3), (4267, 1, 1))
for f in glob.glob(str(R/'work/gnd[0-4].npz')): z = np.load(f); G[z['frame']] = z['H']
K = np.load(R/'work/tracks0.npz')['kpt']; cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); out = []
def get(i): cap.set(cv2.CAP_PROP_POS_FRAMES, i); return cap.read()[1]
def turf(im, i):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((h[..., 0] > 28) & (h[..., 0] < 80) & (h[..., 1] > 50)).astype('u1'); m = cv2.erode(cv2.morphologyEx(m, 3, np.ones((9, 9), 'u1')), np.ones((15, 15), 'u1'))
    for k in K[:, i]:
        if np.isfinite(k).all(): x0, y0 = k.min(0); x1, y1 = k.max(0); w = .1*(y1-y0); m[max(0, int(y0-w)):int(y1+w), max(0, int(x0-w)):int(x1+w)] = 0
    return m
for i in range(10, 4240, 30)[p0::n]:
    M = np.eye(3)
    for j in range(i+1, i+25): M = G[j] @ M
    a, b = get(i), get(i+24); W = cv2.warpPerspective(a, M, (1920, a.shape[0])); mm = cv2.warpPerspective(turf(a, i), M, (1920, a.shape[0])) & turf(b, i+24)
    ga, gb = cv2.cvtColor(W, 6), cv2.cvtColor(b, 6); pts = cv2.goodFeaturesToTrack(gb, 1500, .002, 9, mask=mm)
    if pts is None: continue
    q, s, _ = cv2.calcOpticalFlowPyrLK(gb, ga, pts, None, winSize=(41, 41), maxLevel=3); r, s2, _ = cv2.calcOpticalFlowPyrLK(ga, gb, q, None, winSize=(41, 41), maxLevel=3)
    ok = (s.ravel() == 1) & (s2.ravel() == 1) & (np.linalg.norm(r-pts, axis=2).ravel() < 1)
    for t in (0, 1):
        k = K[t, i+24]
        if not np.isfinite(k).all(): continue
        H = np.linalg.norm(k[18]-(k[15]+k[16])/2)*1.17; near = np.linalg.norm(pts[:, 0]-(k[15]+k[16])/2, axis=1) < H; u = ok & near
        out.append((i, t, H, near.sum(), u.sum(), 100*np.median(np.linalg.norm((q-pts)[u, 0], axis=1))/H if u.sum() >= 8 else np.nan))
np.save(sys.argv[3], np.array(out))
