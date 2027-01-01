"""Shared loading: tracks at 4K pixels, ground-plane motion, body size, blur, overlap. All rules from ANALYSIS_PLAN.md."""
import glob, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]; N, FPS, SPLIT = 4267, 24, 2136
SETS = dict(legs=[11, 12, 13, 14, 15, 16], trunk=[5, 6, 11, 12], full=[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16])
def warp(H, p): q = np.concatenate([p, np.ones(p.shape[:-1]+(1,))], -1) @ np.swapaxes(H, -1, -2) if p.ndim > 1 else np.r_[p, 1] @ H.T; return q[..., :2]/q[..., 2:]
def ground():
    G = np.tile(np.eye(3), (N, 1, 1)); D = np.diag([2., 2, 1])
    for f in glob.glob(str(R/'work/gnd[0-4].npz')): z = np.load(f); G[z['frame']] = D @ z['H'] @ np.linalg.inv(D)
    return G                                                # 4K pixels, frame i-1 -> i
def load(ratio=1.0):
    z = np.load(R/'work/tracks0.npz'); K = z['kpt']*2.0; S = z['score']; d = lambda a, b: np.linalg.norm(K[..., a, :]-K[..., b, :], axis=-1)
    chain = np.linalg.norm(K[..., 17, :]-(K[..., 11, :]+K[..., 12, :])/2, axis=-1)+(d(11, 13)+d(13, 15)+d(12, 14)+d(14, 16))/2
    H = np.full((2, N), np.nan)
    for j in (0, 1):                                        # running median over 1 s: size changes slowly, noise does not
        for i in range(N): w = chain[j, max(0, i-12):i+13]; H[j, i] = np.nanmedian(w)*ratio if np.isfinite(chain[j, i]) else np.nan
    return K, S, H
def runs(ok): e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); return list(zip(e[::2], e[1::2]))
def overlap(K):
    """Intersection over the smaller box. While one player is untracked (often hidden behind the other), the larger overlap at the two
    ends of that gap is used, so a hidden player cannot make an overlapped frame look free."""
    with np.errstate(invalid='ignore'):
        import warnings; warnings.simplefilter('ignore', RuntimeWarning)
        lo, hi = np.nanmin(K, 2), np.nanmax(K, 2); w = np.clip(np.minimum(hi[0], hi[1])-np.maximum(lo[0], lo[1]), 0, None).prod(-1); o = w/np.minimum(*((hi-lo).prod(-1)))
    bad = ~np.isfinite(o)
    for a, b in runs(bad): o[a:b] = max(o[a-1] if a else 0, o[b] if b < len(o) else 0)
    return o
def trunk_blur(K, H):                                       # 0.5 x trunk image displacement between neighbouring frames, % of H
    c = K[:, :, [5, 6, 11, 12]].mean(2); v = np.full((2, N), np.nan); v[:, 1:-1] = np.linalg.norm(c[:, 2:]-c[:, :-2], axis=-1)/2; return 100*.5*v/H
