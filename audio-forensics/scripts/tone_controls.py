"""Controls for the tone findings. usage: tone_controls.py match.wav motion.npz ridgeD.npz ridgeV.npz job out.json ; job = slope:<seed>:<mode> | partials | multi"""
import sys; from common import *; from ridge import N1, HOP, viterbi, pair; from ringing import aac; from tests import block_ci
x = load(sys.argv[1])[:int(177*SR)]; M = np.load(sys.argv[2]); job = sys.argv[5].split(':'); t, f, a, b = [], [], [], []
for p, off in ((sys.argv[3], 0.), (sys.argv[4], SPLIT)): q = np.load(p); t.append(q['t']+off); f.append(q['f']); a.append(q['a']); b.append(q['b'])
t, f, a, b = map(np.concatenate, (t, f, a, b)); g = (a > 7) & (b > 7); n = int(177*FPS); ht = np.nanmax(np.nan_to_num(M['height'][:, :n]), 0); r = 1.0429
def sal(y):
    P = 0; S = []
    for c in (0, 1): F, T, Z = stft(y[:, c], N1, HOP); S.append(Z); P = P+abs(Z)**2
    k = (F > 4700) & (F < 7600); return F, T, P, F[k], np.clip(whiten(P[k], 121, 41), -3, 20)
def measure(y, lo):
    """identical detection and power pipeline with the search band starting at lo Hz"""
    F, T, P, fk, W = sal(y); G = np.arange(lo, lo+500, 2.); I = lambda q: np.array([np.interp(q, fk, W[:, i]) for i in range(W.shape[1])]).T; A, B = I(G), I(G*r); p = viterbi((A+B)/2, 8); i = np.arange(len(T)); ok = (A[p, i] > 7) & (B[p, i] > 7); fi = G[p]; j = np.flatnonzero(ok); pw = 0
    for q in (1, r): k = np.rint(fi[j]*q/F[1]).astype(int); ln = sum(P[k+c, j] for c in (-1, 0, 1)); ns = np.median([P[k+c, j] for c in (-9, -8, -7, -6, 6, 7, 8, 9)], 0)*3; pw = pw+np.maximum(ln-ns, 1e-12)
    h = ht[np.clip((T[j]*FPS).astype(int), 0, n-1)]; u = h > 0; return T[j][u], np.log2(h[u]), 10*np.log10(pw[u]), fi[j][u], ok.mean()
def slope(T, X, Y, rng): bl = (T//6).astype(int); s = lambda j: np.polyfit(X[j], Y[j], 1)[0]; return dict(n=len(X), slope=float(s(np.arange(len(X)))), ci95=block_ci(np.arange(len(X)), bl, rng, s, 600).tolist(), median_db=float(np.median(Y)), sd_db=float(Y.std()))
if job[0] == 'slope':
    rng = np.random.default_rng(int(job[1])); out = {}
    if job[2] == 'real': T, X, Y, _, sh = measure(x, 6000); out = dict(mode='real', detected_share=float(sh), **slope(T, X, Y, rng))
    else:                                                          # planted pair 750 Hz lower, constant level or on-player level (1/r), slowly fading like the real one
        m = int(1.5*len(x)/SR); N = len(x); k = np.arange(N)/SR; fr = np.interp(k, t, f)-750; ph = 2*np.pi*np.cumsum(fr)/SR; w = np.interp(k, np.linspace(0, k[-1], m), rng.normal(0, 4.5, m)); hh = np.interp(k, np.arange(n)/FPS, np.where(ht > 0, ht, np.median(ht[ht > 0]))); lv = -62.5+w+(20*np.log10(hh/np.median(hh)) if job[2] == 'player' else 0); y = (np.sin(ph)+np.sin(ph*r))*10**(lv/20); z = aac(x+y[:, None]); z = np.pad(z, ((0, max(0, N-len(z))), (0, 0)))[:N]; T, X, Y, _, sh = measure(z, 5250); out = dict(mode=job[2], seed=int(job[1]), detected_share=float(sh), **slope(T, X, Y, rng))
elif job[0] == 'partials':
    F, T, Z = stft(x.mean(1), N1, HOP); D = whiten(abs(Z)**2, 121, 61); fi = np.interp(T, t, f); gi = np.interp(T, t, g*1.) > .6; rng = np.random.default_rng(2); out = {}; q = np.arange(.02, 2.4, .0008)
    for nm, sel in (('D', T < SPLIT), ('V', T >= SPLIT)):
        i = np.flatnonzero(gi & sel); w = np.flatnonzero(sel); rows = lambda sh: D[(np.rint(q[:, None]*fi[i][None]/F[1]).astype(int)).clip(0, len(F)-1), w[(np.searchsorted(w, i)+sh) % len(w)][None]].mean(1)
        o = rows(0); nul = np.array([rows(s) for s in rng.integers(200, len(w)-200, 60)]); zz = (o-nul.mean(0))/nul.std(0); mx = np.array([((v-nul.mean(0))/nul.std(0)).max() for v in nul]); pk, _ = signal.find_peaks(zz, height=max(5.5, mx.max()), distance=10); out[nm] = dict(n=len(i), null_max=float(mx.max()), partials=[(round(float(q[p]), 4), round(float(q[p]*6250)), round(float(o[p]), 2), round(float(zz[p]), 1)) for p in pk], at_one_seventh=float(zz[abs(q-1/7).argmin()-1:abs(q-1/7).argmin()+2].max()), at_one_fifth=float(zz[abs(q-.2).argmin()-1:abs(q-.2).argmin()+2].max()))
else:
    F, T, P, fk, W = sal(x); plt = style(); fig, ax = plt.subplots(3, 1, figsize=(19, 12), layout='constrained')
    for s, c in enumerate(ax): w = (T >= s*59) & (T < s*59+59); k = (fk > 5950) & (fk < 6750); c.pcolormesh(T[w], fk[k], W[k][:, w], cmap=seqmap(), vmin=2, vmax=15, shading='nearest'); c.set_xticks(np.arange(s*59, s*59+60, 2)); c.set_ylabel('Hz')
    fig.savefig('multi.png', dpi=90); out = {}
json.dump(out, open(sys.argv[6], 'w'), indent=1); print(json.dumps(out))
