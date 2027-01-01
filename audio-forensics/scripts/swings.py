"""Swing-triggered average spectrogram: fast knee swings with no foot contact within 150 ms. A motor whose pitch follows the swing
leaves an arch. usage: swings.py match.wav motion.npz out.npz"""
import sys; from common import *; import tests as T, sensitivity as S
def swings(d):
    o = []
    for p in (0, 1):
        for j in (2, 3) if 'knee' in d['names'][2] else [i for i, n in enumerate(d['names'][:6]) if 'knee' in n]:
            v = np.nan_to_num(d['V'][p*6+j]); pk, _ = signal.find_peaks(v, height=6, distance=6); cf = d['con'][:, 0]
            o += [(int(q), p*6+j, v[q]) for q in pk if 14 < q < d['n']-14 and abs(cf-q).min() > .15*FPS]
    return o
def spec(d): f, t, W = T.whitened(d['x']); k = (f > 150) & (f < 12000); return f[k], t, W[k]
def average(d, sw, sp, rng=None):
    f, t, W = sp; L = 17; A = []
    for q, j, v in sw:
        u = q/FPS+d['off'] if rng is None else rng.uniform(1, d['n']/FPS-1); i = int(np.searchsorted(t, u)); 
        if i-L >= 0 and i+L < W.shape[1]: A.append(W[:, i-L:i+L+1])
    return f, np.arange(-L, L+1)*(t[1]-t[0]), np.mean(A, 0), len(A)
if __name__ == '__main__':
    d = T.ctx(sys.argv[1], sys.argv[2], 0, 177); print(d['names']); sw = swings(d); sp = spec(d); f, lag, A, n = average(d, sw, sp); rng = np.random.default_rng(4); nul = [average(d, sw, sp, rng)[2] for _ in range(300)]; from scipy.ndimage import uniform_filter; sm = lambda a: uniform_filter(a, (3, 3)); mx = np.array([sm(a).max() for a in nul]); z = sm(A).max(); i, j = np.unravel_index(sm(A).argmax(), A.shape)
    # planted: a motor on every knee, pitch = 250 Hz per rad/s, at three levels over the local background
    def plant(lev):
        e = d
        for m in sorted({q[1] for q in sw}): y, g = S.motor(d, m, 250, np.random.default_rng(m), harmonics=(1, 2)); e = S.add(e, y, g, lev)
        return average(e, sw, spec(e))[2]
    PL = {l: plant(l) for l in (6, 12, 18)}; P = PL[12]
    V = np.array([np.nan_to_num(d['V'][q[1]])[q[0]-9:q[0]+10] for q in sw]); o = dict(n=n, peak_speed_median=float(np.median([s[2] for s in sw])), max_smoothed_db=float(z), at_hz=float(f[i]), at_lag_s=float(lag[j]), null95=float(np.percentile(mx, 95)), p=float((1+(mx >= z).sum())/301), planted_max={f'{l} dB': float(sm(v).max()) for l, v in PL.items()}); print(o); save('swings.json', o)
    np.savez_compressed(sys.argv[3], f=f, lag=lag, A=A, P=P, speed=V.mean(0), slag=np.arange(-9, 10)/FPS)
