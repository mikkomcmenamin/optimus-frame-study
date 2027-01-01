"""Link detections into two player tracks, measure motion. Reads no audio.
usage: tracks.py segdir out.npz"""
import sys, glob, numpy as np
from scipy.signal import savgol_filter
FPS, N, W, HGT = 24, 4267, 1920, 1014
seg, out = sys.argv[1], sys.argv[2]
P = [np.load(f) for f in sorted(glob.glob(seg+'/pose*.npz'))]
C = [np.load(f) for f in sorted(glob.glob(seg+'/cam*.npz'))]
fr = np.concatenate([p['frame'] for p in P]); K = np.concatenate([p['kpt'] for p in P]); S = np.concatenate([p['score'] for p in P])
H = np.tile(np.eye(3), (N, 1, 1))
for c in C: H[c['frame']] = c['H']
# halpe26: 5-10 arms, 11/12 hips, 13/14 knees, 15/16 ankles, 18 neck, 19 pelvis, 20/21 big toe, 24/25 heel
body = [5, 6, 11, 12, 13, 14, 15, 16]
def size(k): return np.linalg.norm(k[18]-(k[15]+k[16])/2)
warp = lambda M, p: (lambda q: q[..., :2]/q[..., 2:])(np.concatenate([p, np.ones(p.shape[:-1]+(1,))], -1) @ M.T)
trk = np.full((2, N, 26, 2), np.nan); sc = np.zeros((2, N, 26)); last = [None, None]; lastf = [-99, -99]
for i in range(N):
    for a in (0, 1):
        if last[a] is not None: last[a] = warp(H[i], last[a])
    d = np.where(fr == i)[0]
    d = [j for j in d if S[j][body].mean() > .35 and size(K[j]) > 110]          # removes spectators
    d = sorted(d, key=lambda j: -size(K[j])*S[j][body].mean())[:3]
    if not d: continue
    def cost(a, j):
        if last[a] is None: return 400.
        gap = i-lastf[a]
        return min(np.nanmedian(np.linalg.norm(K[j][body]-last[a][body], axis=1))/max(size(K[j]), 1), 2+0*gap)
    best = None
    opts = [(j, k) for j in d for k in d if j != k] + ([(d[0], None), (None, d[0])] if len(d) == 1 else [])
    for j, k in opts:
        c = (cost(0, j) if j is not None else .6)+(cost(1, k) if k is not None else .6)
        if last[0] is None and j is not None and k is not None: c += (K[j][19, 0] > K[k][19, 0])*1000
        if best is None or c < best[0]: best = (c, j, k)
    for a, j in enumerate(best[1:]):
        if j is None: continue
        trk[a, i], sc[a, i] = K[j], S[j]; last[a] = K[j].copy(); lastf[a] = i
# Joint angles are invariant to camera roll, translation and zoom (not to viewpoint change).
def ang(u, v): return np.arctan2(u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0], (u*v).sum(-1))
joints, names = [], []
for a in (0, 1):
    for s, (h, k, an, toe) in dict(L=(11, 13, 15, 20), R=(12, 14, 16, 21)).items():
        t = trk[a]; torso = t[:, 18]-t[:, 19]; thigh = t[:, k]-t[:, h]; shank = t[:, an]-t[:, k]; foot = t[:, toe]-t[:, an]
        for nm, u, v, pts in [('hip', torso, thigh, [18, 19, h, k]), ('knee', thigh, shank, [h, k, an]), ('ankle', shank, foot, [k, an, toe])]:
            q = ang(u, v); q[sc[a][:, pts].min(1) < .35] = np.nan; joints.append(q); names.append(f'P{a+1}_{nm}_{s}')
J = np.array(joints); V = np.full_like(J, np.nan); A = np.full_like(J, np.nan)
def runs(ok):
    e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); return zip(e[::2], e[1::2])
for n, q in enumerate(J):
    ok = np.isfinite(q); g = q.copy()
    idx = np.flatnonzero(ok)
    for a, b in zip(idx[:-1], idx[1:]):                                          # bridge gaps of 1-2 frames
        if 1 < b-a <= 3: g[a:b+1] = np.interp(np.arange(a, b+1), [a, b], [q[a], q[a]+np.angle(np.exp(1j*(q[b]-q[a])))])
    for a, b in runs(np.isfinite(g)):
        if b-a < 7: continue
        u = np.unwrap(g[a:b]); V[n, a:b] = savgol_filter(u, 5, 2, 1, 1/FPS); A[n, a:b] = savgol_filter(u, 7, 2, 2, 1/FPS)
V[np.abs(V) > 30] = np.nan                                                        # > 30 rad/s is a tracking jump
# Foot speed against the registered background, in body heights per second, and contact onsets.
foot = np.full((2, 2, N), np.nan); fy = np.full((2, 2, N), np.nan); ht = np.full((2, N), np.nan); az = np.full((2, N), np.nan)
for a in (0, 1):
    ht[a] = [size(k) if np.isfinite(k).all() else np.nan for k in trk[a]]; az[a] = (trk[a][:, 19, 0]-W/2)/(W/2)
    for s, pts in enumerate([(15, 20, 24), (16, 21, 25)]):
        c = trk[a][:, pts].mean(1)
        for i in range(1, N): foot[a, s, i] = np.linalg.norm(c[i]-warp(H[i], c[i-1]))*FPS/ht[a, i] if np.isfinite(ht[a, i]) else np.nan
        foot[a, s][sc[a][:, pts].min(1) < .3] = np.nan
contacts = []
for a in (0, 1):
    for s in (0, 1):
        v = foot[a, s]; m = np.array([np.nanmedian(v[max(0, i-1):i+2]) if np.isfinite(v[max(0, i-1):i+2]).any() else np.nan for i in range(N)])
        last_c = -99
        for i in range(4, N-3):
            # a plant: peak swing speed in the previous 1/4 s, then below 0.55 for 3 consecutive frames
            if np.isfinite(m[i-4:i+3]).all() and m[i] < .55 and m[i-1] >= .55 and m[i+1:i+3].max() < .7 and np.nanmax(m[i-6 if i > 5 else 0:i]) > 1.3 and i-last_c > 5:
                contacts.append((i, a, s, np.nanmax(m[max(0, i-6):i]), ht[a, i], az[a, i])); last_c = i
contacts = np.array(sorted(contacts))
np.savez_compressed(out, kpt=trk, score=sc, H=H, names=np.array(names), angle=J, vel=V, acc=A, foot=foot, height=ht, az=az, contacts=contacts)
print('coverage P1,P2', np.isfinite(ht).mean(1).round(3)); print({n: float(np.isfinite(v).mean().round(2)) for n, v in zip(names, V)})
print('contacts', len(contacts), 'per set', (contacts[:, 0] < 89*24).sum(), (contacts[:, 0] >= 89*24).sum())
