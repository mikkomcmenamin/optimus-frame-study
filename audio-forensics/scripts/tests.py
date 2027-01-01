"""Confirmatory tests C1-C8. usage: tests.py match.wav motion.npz ridge_lo.npz t0 t1 which out.json [shift_motion_s] [exclude]
Motion and audio are joined only here."""
import sys
from common import *; import events as ev
from scipy.stats import spearmanr, rankdata
# Detector onsets are 0.9 frame late on average, sd 1.4 frames (17 silent labels). Sound then travels 0-50 ms.
LAG = (-.096, .070); MINSHIFT = 3.0
LABEL_ERR = [1, -1, -1, 1, 2, 3, 3, 1, -1, 0, 2]   # detector minus eye label, frames
def ctx(wav, mot, a, b, rot=0.):
    """rot: rotate the motion series by rot seconds before analysis (wrong-pairing control)"""
    x = load(wav)[int(a*SR):int(b*SR)]; M = dict(np.load(mot, allow_pickle=True)); i0, i1 = int(np.ceil(a*FPS)), int(b*FPS); n = i1-i0; G = np.arange(4267)
    if rot: G = (G+int(rot*FPS)) % 4267
    g = G[i0:i1]; c = M['contacts']; pos = {int(f): k for k, f in enumerate(g)}
    con = np.array([[pos[int(r[0])], *r[1:]] for r in c if int(r[0]) in pos]); con = con[np.argsort(con[:, 0])]
    t, z = ev.onset(x); z = np.clip(z, 0, 15)
    return dict(x=x, a=a, n=n, V=np.abs(M['vel'][:, g]), names=[str(s) for s in M['names']], ht=M['height'][:, g], az=M['az'][:, g], con=con, H=M['H'][g], t=t, z=z, off=i0/FPS-a)
def shifts(n, rng, m): return rng.integers(int(MINSHIFT*FPS), n-int(MINSHIFT*FPS), m)
def block_ci(v, blocks, rng, fn=np.mean, m=1000):
    u = np.unique(blocks); idx = [np.flatnonzero(blocks == k) for k in u]
    return np.percentile([fn(v[np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))])]) for _ in range(m)], [2.5, 97.5])
def evoked(frames, d, rng, m=5000):
    """mean onset strength in the fixed lag window after event frames, relative to circularly shifted events"""
    cs = np.r_[0, np.cumsum(d['z'])]; dt = d['t'][1]-d['t'][0]; L = d['n']/FPS
    def s(fr):
        u = (fr % d['n'])/FPS+d['off']; i = np.clip(((u+LAG[0]-d['t'][0])/dt).astype(int), 0, len(d['z'])-1); j = np.clip(((u+LAG[1]-d['t'][0])/dt).astype(int), 1, len(d['z'])); return (cs[j]-cs[i])/np.maximum(j-i, 1)
    o = s(frames); nul = np.array([s(frames+k).mean() for k in shifts(d['n'], rng, m)])
    ci = block_ci(o, (frames/FPS//4).astype(int), rng)/nul.mean()-1
    return dict(n=len(frames), effect=float(o.mean()/nul.mean()-1), ci95=ci.tolist(), z=float((o.mean()-nul.mean())/nul.std()), p=float((1+(nul >= o.mean()).sum())/(m+1)))
def rate24(d):
    """mean onset strength per video frame, and one 30 ms nominal propagation shift"""
    u = np.arange(d['n'])/FPS+d['off']+.03; dt = d['t'][1]-d['t'][0]; cs = np.r_[0, np.cumsum(d['z'])]; i = np.clip(((u-d['t'][0])/dt).astype(int), 0, len(d['z'])-22); return (cs[i+21]-cs[i])/21
def shifted_rho(a, b, ok, rng, n, m=2000, tail=1):
    """Spearman rho; null rotates a against b and its mask"""
    f = lambda q: spearmanr(q[0], q[1]).statistic
    o = f((a[ok], b[ok])); nul = []
    for k in shifts(n, rng, m):
        s = np.roll(a, k); g = ok & np.isfinite(s); nul.append(np.corrcoef(rankdata(s[g]), rankdata(b[g]))[0, 1])
    nul = np.array(nul); idx = np.flatnonzero(ok); bl = idx//(4*FPS); ci = block_ci(np.arange(len(idx)), bl, rng, lambda i: f((a[idx[i]], b[idx[i]])), 300)
    return dict(n=int(ok.sum()), rho=float(o), ci95=ci.tolist(), null_sd=float(nul.std()), p=float((1+(nul >= o).sum())/(m+1)))
def smooth(v, k=5): w = np.ones(k); return np.convolve(np.nan_to_num(v), w, 'same')/np.maximum(np.convolve(np.isfinite(v), w, 'same'), 1)
def c1(d, rng):
    c = d['con']; r = dict(all=evoked(c[:, 0], d, rng)); q = np.array_split(np.arange(d['n']), 4)
    for p in (0, 1): r[f'P{p+1}'] = evoked(c[c[:, 1] == p, 0], d, rng, 2000)
    near = c[:, 4] > np.median(c[:, 4]); r['near half'] = evoked(c[near, 0], d, rng, 2000); r['far half'] = evoked(c[~near, 0], d, rng, 2000)
    for i, s in enumerate(q):
        e = c[(c[:, 0] >= s[0]) & (c[:, 0] <= s[-1]), 0]; r[f'quarter {i+1}'] = evoked(e, d, rng, 2000) if len(e) > 5 else None
    r['random times (negative control)'] = evoked(np.sort(rng.integers(0, d['n'], len(c))), d, rng, 2000); return r
def mask(d, pad=.15):
    m = np.ones(d['n'], bool); k = int(np.ceil(pad*FPS))
    for f in d['con'][:, 0].astype(int): m[max(0, f-k):f+k+1] = False
    return m
def c2(d, rng):
    y = smooth(rate24(d), 3); out = {}
    for nm, sel in [('all', slice(0, 12)), ('P1', slice(0, 6)), ('P2', slice(6, 12))]:
        V = d['V'][sel]; e = np.where(np.isfinite(V).sum(0) >= 3, np.nanmean(np.where(np.isfinite(V), V, np.nan), 0), np.nan); ok = mask(d) & np.isfinite(e); out[nm] = shifted_rho(e, y, ok, rng, d['n'])
        out[nm]['unmasked rho'] = float(spearmanr(e[np.isfinite(e)], y[np.isfinite(e)]).statistic)
    return out
KG = np.geomspace(20, 5000, 110)                              # Hz per rad/s: gear ratio x pole pairs / 2 pi and tooth-mesh orders
def whitened(x):
    P = 0
    for c in range(2): f, t, Z = stft(x[:, c], 1024, 1000); P = P+abs(Z)**2   # 21 ms, 48 columns per s
    return f, t, np.clip(whiten(P, 49, 15), -6, 15)
def c3(d, rng, m=300, W=None, V=None):
    f, t, W = W or whitened(d['x']); u = (t-d['off'])*FPS; V = d['V'] if V is None else V; df = f[1]; best = []; S = np.zeros((m+1, len(V), len(KG)))
    Vi = np.array([np.interp(u, np.arange(d['n']), v) for v in np.nan_to_num(V)]); G = np.array([np.interp(u, np.arange(d['n']), np.isfinite(v)*1.) > .99 for v in V]); n = len(t)
    sh = np.r_[0, rng.integers(int(3*48), n-int(3*48), m)]
    for j in range(len(V)):
        fr = KG[:, None]*Vi[j][None]; ok = G[j][None] & (Vi[j][None] > 1) & (fr > 200) & (fr < 14000); ki, ti = np.nonzero(ok); b = np.rint(fr[ki, ti]/df).astype(int); cnt = np.bincount(ki, minlength=len(KG))
        for s, k in enumerate(sh): S[s, j] = np.where(cnt > 150, np.bincount(ki, W[b, (ti+k) % n], minlength=len(KG))/np.maximum(cnt, 1), np.nan)
    mu, sd = np.nanmean(S[1:], 0), np.nanstd(S[1:], 0)+1e-9; Z = (S-mu)/sd; mx = np.nanmax(Z.reshape(m+1, -1), 1); j, k = np.unravel_index(np.nanargmax(Z[0]), Z[0].shape)
    return dict(max_z=float(mx[0]), null95=float(np.percentile(mx[1:], 95)), p=float((1+(mx[1:] >= mx[0]).sum())/(m+1)), joint=d['names'][j] if len(V) == 12 else int(j), k_hz_per_rad_s=float(KG[k]), excess_db=float(S[0, j, k]-mu[j, k])), Z[0]
def tone(d, rd):
    R = np.load(rd); u = np.arange(d['n'])/FPS+d['off']; s = (R['a']+R['b'])/2; return dict(level=np.interp(u, R['t'], s), f=np.interp(u, R['t'], R['f']), ild=np.interp(u, R['t'], R['ild']), good=np.interp(u, R['t'], ((R['a'] > 7) & (R['b'] > 7))*1.) > .6, phase=np.interp(u, R['t'], R['phase']))
def c4(d, rd, rng):
    T = tone(d, rd); out = {}; e = np.nanmean(np.where(np.isfinite(d['V']), d['V'], np.nan), 0); ok = np.isfinite(e); out['tone level vs joint speed'] = shifted_rho(smooth(e), T['level'], ok, rng, d['n'])
    g = ok & T['good']; out['tone frequency vs joint speed'] = shifted_rho(smooth(e), T['f'], g, rng, d['n'])
    fast = np.nanmax(np.where(np.isfinite(d['V']), d['V'], 0), 0); out['tone frequency vs fastest joint'] = shifted_rho(smooth(fast), T['f'], g, rng, d['n']); return out
def c5(d, rng):
    t, z = ev.detect(d['x']); rows, _ = ev.features(d['x'], t); r = [(q['t'], q['ild_db'], q['peak_db']) for q in rows if q and q['snr_db'] > 8]; r = np.array(r); fr = np.clip(((r[:, 0]-d['off'])*FPS).astype(int), 0, d['n']-1)
    def side(k):
        g = (fr+k) % d['n']; h = np.nan_to_num(d['ht'][:, g]); sp = np.nan_to_num(np.nanmean(np.where(np.isfinite(d['V']), d['V'], np.nan).reshape(2, 6, -1), 1))[:, g]; w = h*sp; w = w/np.maximum(w.sum(0), 1e-9); return (np.nan_to_num(d['az'][:, g])*w).sum(0), h.max(0), h.max(0) > 0
    def run(y, which, sign):
        v = side(0); ok = v[2]; o = sign*spearmanr(y[ok], v[which][ok]).statistic; nul = []
        for k in shifts(d['n'], rng, 1500): q = side(k); g = q[2]; nul.append(sign*spearmanr(y[g], q[which][g]).statistic)
        nul = np.array(nul); ci = block_ci(np.arange(ok.sum()), (r[ok, 0]//4).astype(int), rng, lambda i: sign*spearmanr(y[ok][i], v[which][ok][i]).statistic, 500); return dict(n=int(ok.sum()), rho=float(o), ci95=ci.tolist(), null_sd=float(np.nanstd(nul)), p=float((1+(nul >= o).sum())/(len(nul)+1)))
    return dict(C5_ild_vs_azimuth=run(r[:, 1], 0, -1), C6_level_vs_height=run(r[:, 2], 1, 1))
def bob(d):
    q = d['H'] @ np.array([960, 507, 1.]); dy = q[:, 1]/q[:, 2]-507; s = signal.butter(2, [1.2, 6], 'band', fs=FPS, output='sos'); v = signal.sosfiltfilt(s, np.nan_to_num(dy)); a = np.gradient(v); return v, a
def c7(d, rng):
    v, a = bob(d); p, _ = signal.find_peaks(a, height=1.0*a.std(), distance=5); n, _ = signal.find_peaks(-a, height=1.0*a.std(), distance=5)
    A = evoked(p, d, rng, 2500); B = evoked(n, d, rng, 2500); r = A if A['p'] < B['p'] else B; r = dict(r, p=min(1., 2*r['p']), note='better of two bob polarities, p doubled', bob_sd_px=float(v.std())); return r
def c8(d, rd, rng, fit=None):
    """Where is the steady tone? rig: constant level difference. world: sinusoid of camera pan. player: linear in azimuth of a player."""
    T = tone(d, rd); q = d['H'] @ np.array([960, 507, 1.]); return T, q
if __name__ == '__main__':
    wav, mot, rd, a, b, which, out = sys.argv[1:8]; rot = float(sys.argv[8]) if len(sys.argv) > 8 else 0.; rng = np.random.default_rng(20270101); d = ctx(wav, mot, float(a), float(b), rot); r = {}
    if '1' in which: r['C1'] = c1(d, rng)
    if '2' in which: r['C2'] = c2(d, rng)
    if '3' in which: r['C3'], Z = c3(d, rng); np.save(out[:-5]+'_c3.npy', Z)
    if '4' in which: r['C4'] = c4(d, rd, rng)
    if '5' in which: r.update(c5(d, rng))
    if '7' in which: r['C7'] = c7(d, rng)
    json.dump(r, open(out, 'w'), indent=1); print(json.dumps(r, indent=None, default=float))
