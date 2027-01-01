"""Do impacts happen when the two players touch? Hypothesis formed after viewing the 32 loudest impacts, so exploratory. D and V reported separately.
usage: proximity.py match.wav motion.npz evD.csv evV.csv out.json"""
import sys, pandas as pd; from common import *; import events as ev; from tests import block_ci, smooth
from scipy.stats import spearmanr, rankdata
M = np.load(sys.argv[2]); n = int(177*FPS); K, S, ht = M['kpt'][:, :n], M['score'][:, :n], M['height'][:, :n]; rng = np.random.default_rng(6)
SEG = [(5, 7), (7, 9), (6, 8), (8, 10), (11, 13), (13, 15), (12, 14), (14, 16), (5, 6), (5, 11), (6, 12), (18, 19)]
pts = lambda p: np.concatenate([K[p][:, a]*(1-w)+K[p][:, b]*w for a, b in SEG for w in (0, .33, .67)]).reshape(len(SEG)*3, n, 2).transpose(1, 0, 2)
A, B = pts(0), pts(1); gap = np.full(n, np.nan)
for i in range(n):
    if np.isfinite(ht[:, i]).all() and abs(np.log(ht[0, i]/ht[1, i])) < .25: gap[i] = np.linalg.norm(A[i][:, None]-B[i][None], axis=2).min()/ht[:, i].mean()     # similar size = similar depth
x = load(sys.argv[1])[:int(177*SR)]; t, z = ev.onset(x); z = np.clip(z, 0, 15); u = np.arange(n)/FPS+.02; dt = t[1]-t[0]; cs = np.r_[0, np.cumsum(z)]; i = np.clip(((u-t[0])/dt).astype(int), 0, len(z)-22); rate = smooth((cs[i+21]-cs[i])/21, 3)
E = pd.concat([pd.read_csv(p) for p in sys.argv[3:5]]); E = E[(E.snr_db > 8) & (E.t < 176.9)]; ef = ((E.t.values-.02)*FPS).astype(int); H = np.nanmax(np.nan_to_num(ht), 0); o = dict(frames_with_gap=float(np.isfinite(gap).mean())); near = np.nan_to_num(gap, nan=9) < .04; known = np.isfinite(gap); T = np.arange(n)/FPS
def cmpr(sel):
    w = np.flatnonzero(sel); m = len(w); e = ef[(ef >= w[0]) & (ef <= w[-1])]; e0 = e-w[0]; N = near[w]; Kn = known[w]; cnt = np.bincount(e0, minlength=m)
    def rr(k): a = np.roll(N, k); b = np.roll(Kn, k); return (cnt[a].sum()/a.sum())/max(cnt[b & ~a].sum()/(b & ~a).sum(), 1e-9)
    z = rr(0); nul = np.array([rr(k) for k in rng.integers(72, m-72, 4000)]); bl = np.arange(m)//(6*FPS); idx = [np.flatnonzero(bl == q) for q in np.unique(bl)]; bs = []
    for _ in range(1000): j = np.concatenate([idx[q] for q in rng.integers(0, len(idx), len(idx))]); a = N[j]; b = Kn[j]; bs.append((cnt[j][a].sum()/max(a.sum(), 1))/max(cnt[j][b & ~a].sum()/max((b & ~a).sum(), 1), 1e-9))
    return dict(touching_share_of_time=float(N[Kn].mean()), impacts_per_s_touching=float(cnt[N].sum()/N.sum()*FPS), impacts_per_s_apart=float(cnt[Kn & ~N].sum()/(Kn & ~N).sum()*FPS), rate_ratio=float(z), ci95=np.percentile(bs, [2.5, 97.5]).tolist(), p=float((1+(nul >= z).sum())/4001))
def part(sel):
    w = np.flatnonzero(sel); 
    def s(k):
        g = np.roll(gap[w], k); h = H[w]; q = np.isfinite(g) & (h > 0); Z = np.c_[np.ones(q.sum()), rankdata(h[q]), rankdata(T[w][q])]; r = lambda v: (lambda y: y-Z@np.linalg.lstsq(Z, y, rcond=None)[0])(rankdata(v)); return -np.corrcoef(r(g[q]), r(rate[w][q]))[0, 1]
    z = s(0); nul = np.array([s(k) for k in rng.integers(72, len(w)-72, 1500)]); return dict(rho=float(z), p=float((1+(nul >= z).sum())/1501))
for nm, sel in (('D', T < SPLIT), ('V', T >= SPLIT), ('all', T > -1)): o[nm] = dict(cmpr(sel), closeness_vs_onset_partial_on_size_and_time=part(sel))
# loud versus quiet impacts, and matched-size control
g = gap[ef]; L = E.peak_db.values; q = np.isfinite(g); top = L >= np.percentile(L, 75); o['touching share, loudest quarter vs rest'] = [float((g[q & top] < .04).mean()), float((g[q & ~top] < .04).mean())]; r = []
for a, b in zip(np.nanpercentile(H[H > 0], [0, 25, 50, 75]), np.nanpercentile(H[H > 0], [25, 50, 75, 100])):
    m = known & (H >= a) & (H < b+1); c = np.bincount(ef, minlength=n); r.append(dict(size_px=[float(a), float(b)], touching=float(c[m & near].sum()/max((m & near).sum(), 1)*FPS), apart=float(c[m & ~near].sum()/max((m & ~near).sum(), 1)*FPS)))
o['by apparent size'] = r
on = np.flatnonzero(near[1:] & ~near[:-1] & known[:-1])+1; on = on[np.r_[True, np.diff(on) > 8]]
def evk(f): return np.array([rate[np.clip(f+k, 0, n-1)].mean() for k in range(-12, 25)])
c0 = evk(on); nul = np.array([evk((on+k) % n) for k in rng.integers(72, n-72, 500)]); o['touch onset'] = dict(n=len(on), lag_s=(np.arange(-12, 25)/FPS).tolist(), onset=c0.tolist(), null_mean=nul.mean(0).tolist(), null_hi=np.percentile(nul, 97.5, axis=0).tolist(), null_lo=np.percentile(nul, 2.5, axis=0).tolist())
for c in (.02, .08, .12): near = np.nan_to_num(gap, nan=9) < c; v = cmpr(T > -1); o[f'threshold {c}'] = [v['rate_ratio'], v['p']]
np.savez('gap.npz', gap=gap, rate=rate); json.dump(o, open(sys.argv[5], 'w'), indent=1); [print(k, v) for k, v in o.items() if k != 'touch onset']
