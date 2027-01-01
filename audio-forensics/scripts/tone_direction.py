"""Does the tone come from where the players are? Impacts in the same 5.8-7 kHz band are the positive control. Exploratory, whole recording.
usage: tone_direction.py match.wav motion.npz ridgeD.npz ridgeV.npz evD.csv evV.csv out.json"""
import sys, pandas as pd; from common import *; from tests import block_ci
from scipy.stats import spearmanr
x = load(sys.argv[1]); M = np.load(sys.argv[2]); n = int(END*FPS); az, ht = M['az'][:, :n], np.nan_to_num(M['height'][:, :n]); V = np.nanmean(np.abs(M['vel'][:, :n]).reshape(2, 6, n), 1); rng = np.random.default_rng(4); o = {}
near = np.where(ht[0] >= ht[1], az[0], az[1]); both = np.nansum(np.nan_to_num(az)*ht, 0)/np.maximum(ht.sum(0), 1)
def run(t, y, sign=-1):
    fr = np.clip((t*FPS).astype(int), 0, n-1); r = {}
    for nm, A in (('nearest player', near), ('height-weighted mean', both), ('P1', az[0]), ('P2', az[1])):
        f = lambda k: (lambda v: (lambda g: sign*spearmanr(v[g], y[g]).statistic)(np.isfinite(v)))(A[(fr+k) % n]); z = f(0); nul = np.array([f(k) for k in rng.integers(72, n-72, 1000)]); ci = block_ci(np.arange(len(y)), (t//6).astype(int), rng, lambda i: (lambda v, w: sign*spearmanr(v[np.isfinite(v)], w[np.isfinite(v)]).statistic)(A[fr[i]], y[i]), 400); r[nm] = dict(rho=float(z), ci95=ci.tolist(), null_sd=float(nul.std()), p=float((1+(nul >= z).sum())/1001))
    return dict(n=len(t), **r)
s = signal.sosfiltfilt(signal.butter(4, [5800, 7000], 'band', fs=SR, output='sos'), x, axis=0); E = pd.concat([pd.read_csv(p) for p in sys.argv[5:7]]); T, Y = [], []
for t, sn in zip(E.t, E.snr_db):
    i = int(t*SR); a = s[i-48:i+720]; b = s[i-3840:i-480]; e, g = (a**2).mean(0), (b**2).mean(0)
    if (e > 4*g).all(): T.append(t); Y.append(10*np.log10((e-g)[0]/(e-g)[1]))
o['impacts, 5.8-7 kHz'] = run(np.array(T), np.array(Y)); T, Y = [], []
for p, off in ((sys.argv[3], 0.), (sys.argv[4], SPLIT)): q = np.load(p); k = (q['a'] > 7) & (q['b'] > 7) & (q['t']+off < 177); T.append(q['t'][k]+off); Y.append(np.clip(q['ild'][k], -20, 20))
o['steady tone'] = run(np.concatenate(T), np.concatenate(Y)); json.dump(o, open(sys.argv[7], 'w'), indent=1)
for k, v in o.items(): print(k, v['n'], {a: (round(b['rho'], 3), np.round(b['ci95'], 2).tolist(), round(b['p'], 4)) for a, b in v.items() if a != 'n'})
