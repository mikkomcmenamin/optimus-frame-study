"""Exploratory: arms and trunk, and quiet against busy play. Same order-tracking statistic as C3, which covers legs only.
usage: upper.py match.wav motion.npz out.json"""
import sys, pandas as pd; from common import *; import tests as T; from scipy.signal import savgol_filter
M = np.load(sys.argv[2]); K, S, ht = M['kpt'], M['score'], M['height']; N = K.shape[1]; SER, NM = [], []
def rate(a, ok):
    """rad/s from an angle series, 5-frame local fit, gaps of any missing frame left out"""
    a = np.unwrap(np.nan_to_num(a)); v = abs(savgol_filter(a, 5, 2, deriv=1)*FPS); bad = np.convolve(~ok, np.ones(7), 'same') > 0; v[bad] = np.nan; v[v > 40] = np.nan; return v
ang = lambda p, a, b: np.arctan2(*(K[p][:, b]-K[p][:, a]).T[::-1])
for p in (0, 1):
    g = lambda *j: np.isfinite(ht[p]) & (S[p][:, list(j)].min(1) > .4)
    for s, (sh, el, wr, hip) in (('L', (5, 7, 9, 11)), ('R', (6, 8, 10, 12))): SER += [rate(ang(p, sh, el)-ang(p, el, wr), g(sh, el, wr)), rate(ang(p, hip, sh)-ang(p, sh, el), g(hip, sh, el))]; NM += [f'P{p+1} elbow {s}', f'P{p+1} shoulder {s}']
    sm, hm = (K[p][:, 5]+K[p][:, 6])/2, (K[p][:, 11]+K[p][:, 12])/2; q = sm-hm; SER.append(rate(np.arctan2(q[:, 0], -q[:, 1]), g(5, 6, 11, 12))); NM.append(f'P{p+1} trunk lean')
    w = np.arccos(np.clip((K[p][:, 6]-K[p][:, 5])[:, 0]/np.nanpercentile(np.where(np.isfinite(ht[p]), abs(K[p][:, 6]-K[p][:, 5])[:, 0]/ht[p], np.nan), 98)/np.where(ht[p] > 0, ht[p], 1), -1, 1)); SER.append(rate(w, g(5, 6))); NM.append(f'P{p+1} shoulder-line turn')
SER = np.array(SER); o = dict(coverage={n: round(float(np.isfinite(s).mean()), 2) for n, s in zip(NM, SER)})
def job(q):
    import warnings; warnings.filterwarnings('ignore'); a, b = q; d = T.ctx(sys.argv[1], sys.argv[2], a, b); i0 = int(np.ceil(a*FPS)); V = SER[:, i0:i0+d['n']]; r = T.c3(d, np.random.default_rng(9), 200, V=V)[0]; r['joint'] = NM[d['names'].index(r['joint'])]; return r       # c3 labels rows by leg joint; same order, 12 rows
if __name__ == '__main__':
    o['order tracking'] = {n: job(q) for n, q in (('D', (0, 89)), ('V', (89, 177.8)))}
    E = pd.read_csv(RES/'events.csv'); E = E[(E.snr_db > 8) & (E.t_s < 176)]; n = int(176*FPS); act = T.smooth(np.nanmean(np.abs(M['vel'][:, :n]), 0), 25); cnt = np.bincount((E.t_s.values*FPS).astype(int), minlength=n)[:n]; c = np.percentile(act, [33.3, 66.7]); rng = np.random.default_rng(2)
    f = lambda a: [float(cnt[m].sum()/m.sum()*FPS) for m in (a < c[0], (a >= c[0]) & (a < c[1]), a >= c[1])]; z = f(act); nul = np.array([(lambda r: r[2]/r[0])(f(np.roll(act, k))) for k in rng.integers(72, n-72, 3000)]); o['impacts per second: calm, medium, busy'] = z; o['busy / calm ratio'] = z[2]/z[0]; o['p'] = float((1+(nul >= z[2]/z[0]).sum())/3001)
    json.dump(o, open(sys.argv[3], 'w'), indent=1); print(json.dumps(o))
