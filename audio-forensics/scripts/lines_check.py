"""Two loose ends. (1) The weak recurring lines at 504 and 1219 Hz in V: are they in the impacts or in the background? (2) Orders of the steady tone.
usage: lines_check.py match.wav evD.csv evV.csv ridgeD.npz ridgeV.npz out.json"""
import sys, pandas as pd; from common import *
x = load(sys.argv[1]).mean(1); rng = np.random.default_rng(2); nf = 9600; f = np.fft.rfftfreq(nf, 1/SR); w = np.hanning(2400); o = {}
S = lambda i: 10*np.log10(abs(np.fft.rfft(x[i:i+2400]*w, nf))**2+1e-12)
def line(P, c): k = lambda a, b: (f >= a) & (f <= b); return P[:, k(c-12, c+12)].mean(1)-np.c_[P[:, k(c-110, c-50)], P[:, k(c+50, c+110)]].mean(1)
for nm, p, a, b in (('D', sys.argv[2], 0, 89), ('V', sys.argv[3], 89, 175)):
    t = pd.read_csv(p); t = t[(t.snr_db > 8) & (t.t < b-.3)].t.values; after = np.array([S(int((u+.004)*SR)) for u in t]); before = np.array([S(int((u-.07)*SR)) for u in t if u > .2]); g = np.sort(rng.uniform(a+.3, b-.3, 2000)); g = g[[abs(t-u).min() > .15 for u in g]]; bg = np.array([S(int(u*SR)) for u in g])
    o[nm] = {str(c): dict(after_impact_db=round(float(line(after, c).mean()), 2), just_before_db=round(float(line(before, c).mean()), 2), elsewhere_db=round(float(line(bg, c).mean()), 2), se=round(float(line(after, c).std()/len(t)**.5), 2)) for c in (504, 633, 1219)}
# order spectrum: resample each 0.5 s spectrum onto multiples of the tracked shaft rate f1/70
def orders(rd, roll, seed=0):
    R = np.load(rd); good = (R['a'] > 7) & (R['b'] > 7); G = np.arange(.5, 165, .02); A = []; F = R['f'].copy(); ix = np.flatnonzero(good)
    if roll: F[ix] = np.random.default_rng(seed).permutation(F[ix])
    t0 = T0
    for i in ix[::4]:
        j = int((R['t'][i]+t0)*SR)-12000
        if j < 0 or j+24000 > len(x): continue
        P = 10*np.log10(abs(np.fft.rfft(x[j:j+24000]*np.hanning(24000), 48000))**2+1e-12); h = F[i]/70; A.append(np.interp(G*h, np.fft.rfftfreq(48000, 1/SR), P))
    A = np.mean(A, 0); from scipy.ndimage import median_filter; return G, A-median_filter(A, 101), len(A)
out = {}
for nm, rd, T0 in (('D', sys.argv[4], 0), ('V', sys.argv[5], 89)):
    G, a, _ = orders(rd, False); _, n, _ = orders(rd, True); p, _ = signal.find_peaks(a, height=1.2, distance=20); o[nm]['orders above 1.2 dB'] = [(round(float(G[i]), 2), round(float(a[i]), 1), round(float(n[max(0, i-15):i+16].max()), 1)) for i in p]; out.update({nm: a, nm+'0': n})
np.savez_compressed('orders.npz', G=G, **out); json.dump(o, open(sys.argv[6], 'w'), indent=1); [print(k, kk, vv) for k, v in o.items() for kk, vv in v.items()]
