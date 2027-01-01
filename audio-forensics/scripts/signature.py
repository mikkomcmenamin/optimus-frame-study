"""Player signatures, cepstral structure, wavelet decay. Exploratory.
usage: signature.py match.wav motion.npz evD.csv evV.csv gap.npz out.json"""
import sys, pandas as pd; from common import *
from scipy.stats import rankdata
x = load(sys.argv[1])[:int(177*SR)]; M = np.load(sys.argv[2]); E = pd.concat([pd.read_csv(p) for p in sys.argv[3:5]]); E = E[(E.snr_db > 8) & (E.t > .5) & (E.t < 176)].reset_index(drop=True); gap = np.load(sys.argv[5])['gap']; rng = np.random.default_rng(8); o = {}
# 1. who made it? a contact of exactly one player 0-96 ms before, +70 ms after, and the players not touching
c = M['contacts']; who = np.full(len(E), -1)
for i, t in enumerate(E.t):
    fr = c[:, 0]/FPS; k = (t-fr > -.07) & (t-fr < .096); s = set(c[k, 1].astype(int)); g = gap[min(int(t*FPS), len(gap)-1)]
    if len(s) == 1 and not g < .04: who[i] = s.pop()
m = x.mean(1); hp = signal.sosfiltfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), m); nb = 24; ed = np.geomspace(300, 14000, nb+1); ff = np.fft.rfftfreq(4096, 1/SR); B = [(ff >= a) & (ff < b) for a, b in zip(ed, ed[1:])]
def shape(i): S = abs(np.fft.rfft(hp[i-96:i+864]*np.hanning(960), 4096))**2; s = np.array([10*np.log10(S[b].mean()+1e-14) for b in B]); return s-s.mean()
F = np.array([shape(int(t*SR)) for t in E.t]); h = np.nanmax(np.nan_to_num(M['height'][:, np.clip((E.t.values*FPS).astype(int), 0, 4266)]), 0); k = who >= 0; X = F[k]; y = who[k]; Z = np.c_[np.ones(k.sum()), np.log2(np.maximum(h[k], 50)), E.snr_db[k], E.t[k]]
X = X-Z@np.linalg.lstsq(Z, X, rcond=None)[0]; X = X/X.std(0); T = E.t[k].values; blk = (T//6).astype(int)
def acc(y):
    """leave-6-s-block-out nearest centroid, balanced accuracy"""
    p = np.zeros(len(y), int)
    for b in np.unique(blk): w = blk != b; d = [((X[~w]-X[w][y[w] == q].mean(0))**2).sum(1) for q in (0, 1)]; p[~w] = d[1] < d[0]
    return np.mean([(p[y == q] == q).mean() for q in (0, 1)])
a = acc(y); nul = np.array([acc(np.roll(y, s)) for s in rng.integers(5, len(y)-5, 400)]); o['player from spectrum'] = dict(n=[int((y == q).sum()) for q in (0, 1)], balanced_accuracy=float(a), null95=float(np.percentile(nul, 95)), p=float((1+(nul >= a).sum())/401))
# 2. cepstrum: an evenly spaced harmonic series gives a peak at its quefrency (100-1500 Hz spacing)
def cep(i): S = np.log(abs(np.fft.rfft(hp[i:i+2048]*np.hanning(4096)[2048:], 8192))**2+1e-14)[51:2400]; S = S-np.convolve(S, np.ones(301)/301, 'same'); C = abs(np.fft.rfft(S*np.hanning(len(S)), 16384)); return C
q = np.fft.rfftfreq(16384, SR/8192); sel = (q > 1/1500) & (q < 1/100); ix = [int((t+.003)*SR) for t in E.t]; ce = np.array([cep(i)[sel] for i in ix]); ce /= np.median(ce, 1, keepdims=True); bi = [int(t*SR) for t in np.sort(rng.uniform(.5, 176, 1500)) if abs(E.t-t).min() > .12][:600]; cb = np.array([cep(i)[sel] for i in bi]); cb /= np.median(cb, 1, keepdims=True)
o['cepstral peak'] = dict(impacts_median=float(np.median(ce.max(1))), background_median=float(np.median(cb.max(1))), share_of_impacts_above_background95=float((ce.max(1) > np.percentile(cb.max(1), 95)).mean()), expected=.05, mean_impact_cepstrum_max_hz=float(1/q[sel][ce.mean(0).argmax()]), mean_impact_cepstrum_max=float(ce.mean(0).max()), mean_background_cepstrum_max=float(np.median([cb[rng.integers(0, len(cb), len(ce))].mean(0).max() for _ in range(200)])))
# 3. band-wise decay: does any band ring longer than the others after loud impacts?  time to fall 10 dB, 1/2-octave bands
L = E.nlargest(40, 'snr_db'); f0 = 500*2**(np.arange(0, 9.5)/2); D = np.zeros((len(L), len(f0))); xb = x.mean(1)
for j, fc in enumerate(f0):
    s = signal.butter(3, [fc/2**.25, min(fc*2**.25, 23000)], 'band', fs=SR, output='sos'); e = np.sqrt(np.convolve(signal.sosfilt(s, xb)**2, np.ones(96)/96, 'same'))
    for i, t in enumerate(L.t): a = int(t*SR); w = e[a-240:a+7200]; p = w[:1200].argmax(); r = np.flatnonzero(w[p:] < w[p]*10**-.5); D[i, j] = (r[0] if len(r) else len(w)-p)/SR*1e3
o['10 dB decay time by band, 40 loudest'] = {f'{int(fc)} Hz': [round(float(v), 1) for v in np.percentile(D[:, j], [25, 50, 75])] for j, fc in enumerate(f0)}
json.dump(o, open(sys.argv[6], 'w'), indent=1); [print(k, v) for k, v in o.items()]; np.savez('who.npz', t=E.t.values, who=who)
