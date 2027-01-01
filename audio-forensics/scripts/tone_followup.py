"""Exploratory follow-up of the steady tone on the whole recording (V already opened). usage: tone_followup.py match.wav motion.npz ridgeD.npz ridgeV.npz out.json"""
import sys; from common import *; from ridge import N1, HOP; from tests import smooth, shifted_rho, block_ci
from scipy.stats import spearmanr, rankdata
x = load(sys.argv[1]); M = np.load(sys.argv[2]); n = int(END*FPS); rng = np.random.default_rng(7); o = {}
t = []; f = []; a = []; b = []; ild = []
for p, off in ((sys.argv[3], 0.), (sys.argv[4], SPLIT)): q = np.load(p); t.append(q['t']+off); f.append(q['f']); a.append(q['a']); b.append(q['b'])
t, f, a, b = map(np.concatenate, (t, f, a, b)); u = np.arange(n)/FPS; fr = np.interp(u, t, f); good = np.interp(u, t, ((a > 7) & (b > 7))*1.) > .6
V = np.abs(M['vel'][:, :n]); mean = smooth(np.nanmean(V, 0)); fast = smooth(np.nanmax(np.nan_to_num(V), 0)); ht = np.nanmax(np.nan_to_num(M['height'][:, :n]), 0); H = M['H'][:n]; q = H@np.array([960, 507, 1.]); dx = q[:, 0]/q[:, 2]-960; zoom = (np.sqrt(abs(np.linalg.det(H[:, :2, :2])))-1)*FPS
def part(x_, y_, Z): R = lambda v: v-Z@np.linalg.lstsq(Z, v, rcond=None)[0]; return R(rankdata(x_)), R(rankdata(y_))
def test(nm, e, ctrl=None, m=2000, sel=good):
    g = np.flatnonzero(sel & np.isfinite(e) & (ht > 0))
    def s(k):
        v = np.roll(e, k)[g]; 
        if ctrl is None: return spearmanr(v, fr[g]).statistic
        Z = np.c_[np.ones(len(g)), *[rankdata(c[g]) for c in ctrl]]; A, B = part(v, fr[g], Z); return np.corrcoef(A, B)[0, 1]
    z = s(0); nul = np.array([s(k) for k in rng.integers(72, n-72, m)]); o[nm] = dict(n=len(g), rho=float(z), p_two_sided=float((1+(abs(nul) >= abs(z)).sum())/(m+1)), null_sd=float(nul.std()))
slow = [np.convolve(u, np.ones(1), 'same'), np.sin(2*np.pi*u/END), np.cos(2*np.pi*u/END)]; cam = [smooth(abs(dx)), smooth(zoom), ht]
for s, nm in ((good, 'all'), (good & (u < SPLIT), 'D'), (good & (u >= SPLIT), 'V')):
    test(f'f vs fastest joint, {nm}', fast, sel=s); test(f'f vs mean joint, {nm}', mean, sel=s)
test('f vs fastest joint | camera motion, distance, slow drift', fast, cam+slow); test('f vs camera pan speed', smooth(abs(dx))); test('f vs approach rate (zoom)', smooth(zoom)); test('f vs player height', ht)
# short-term: does a change in joint speed go with a change in frequency within 1 s?
hp = lambda v: v-np.convolve(v, np.ones(49)/49, 'same')
g = np.flatnonzero(good); 
for nm, e in (('fastest', fast), ('mean', mean)): 
    A, B = hp(np.nan_to_num(e)), hp(fr); z = spearmanr(A[g], B[g]).statistic; nul = np.array([spearmanr(np.roll(A, k)[g], B[g]).statistic for k in rng.integers(72, n-72, 2000)]); o[f'fast fluctuations (<2 s), {nm} joint'] = dict(rho=float(z), p_two_sided=float((1+(abs(nul) >= abs(z)).sum())/2001))
# absolute line power: constant if on the rig, rises ~6 dB per halving of distance if on a player
F, T, L = stft(x[:, 0], N1, HOP); _, _, Q = stft(x[:, 1], N1, HOP); P = abs(L)**2+abs(Q)**2; fi = np.interp(T, t, f); g1 = np.interp(T, t, ((a > 7) & (b > 7))*1.) > .6; i = np.flatnonzero(g1 & (T < END)); pw = 0
for r in (1, 1.0429):
    k = np.rint(fi[i]*r/F[1]).astype(int); ln = sum(P[k+c, i] for c in (-1, 0, 1)); ns = np.median([P[k+c, i] for c in (-9, -8, -7, -6, 6, 7, 8, 9)], 0)*3; pw = pw+np.maximum(ln-ns, 1e-12)
dB = 10*np.log10(pw); h = ht[np.clip((T[i]*FPS).astype(int), 0, n-1)]; ok = h > 0; bl = (T[i][ok]//6).astype(int); X = np.log2(h[ok]); Y = dB[ok]; sl = lambda j: np.polyfit(X[j], Y[j], 1)[0]
o['tone power'] = dict(n=int(ok.sum()), sd_db=float(Y.std()), slope_db_per_halving_distance=float(sl(np.arange(len(X)))), ci95=block_ci(np.arange(len(X)), bl, rng, sl, 1000).tolist(), expected_if_on_player=6.0, expected_if_on_rig='0 with small sd', expected_if_fixed_elsewhere='no fixed relation'); nul = []
Yn = Y-np.polyval(np.polyfit(X, Y, 1), X)
# same slope for impacts, as a check that the method sees the players
import pandas as pd; E = pd.concat([pd.read_csv('evD.csv'), pd.read_csv('evV.csv')]); E = E[E.snr_db > 8]; he = ht[np.clip((E.t.values*FPS).astype(int), 0, n-1)]; k = he > 0; Xe, Ye = np.log2(he[k]), E.peak_db.values[k]; be = (E.t.values[k]//6).astype(int); se = lambda j: np.polyfit(Xe[j], Ye[j], 1)[0]
o['impact level'] = dict(n=int(k.sum()), slope_db_per_halving_distance=float(se(np.arange(len(Xe)))), ci95=block_ci(np.arange(len(Xe)), be, rng, se, 1000).tolist())
json.dump(o, open(sys.argv[5], 'w'), indent=1); [print(k, v) for k, v in o.items()]
