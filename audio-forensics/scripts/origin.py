"""C8: where is the steady tone? Level-difference models fitted on D, frozen, scored on V.
usage: origin.py fit motion.npz ridge.npz t0 t1 model.json | origin.py score motion.npz ridge.npz t0 t1 model.json out.json"""
import sys; from common import *
from scipy.optimize import least_squares
def load_(mot, rd, a, b):
    M = np.load(mot); R = np.load(rd); H = M['H']; q = H @ np.array([960, 507, 1.]); pan = -np.cumsum(q[:, 0]/q[:, 2]-960)/1920
    ok = (R['a'] > 7) & (R['b'] > 7); t = R['t'][ok]+a; fr = np.clip((t*FPS).astype(int), 0, 4266); az = M['az'][:, fr]; ht = M['height'][:, fr]; az = np.where(ht > 0, az, np.nan)
    return dict(t=t, ild=np.clip(R['ild'][ok], -20, 20), pan=pan[fr], az=az, ht=ht, f=R['f'][ok], ph=R['phase'][ok])
def world(p, pan): return p[0]*np.cos(p[2]*pan-p[1])+p[3]
def fitw(d, w):
    best = None
    for th in np.linspace(-3, 3, 9):
        for k in (.95, 1.15, 1.35):
            r = least_squares(lambda p: (world(p, d['pan'])-d['ild'])[w], [8, th, k, 0], bounds=([0, -7, .8, -10], [25, 7, 1.6, 10]), loss='soft_l1', f_scale=3)
            if best is None or r.cost < best.cost: best = r
    return best.x
def X(d): a = np.nan_to_num(d['az'], nan=0.); v = np.isfinite(d['az'])*1.; return np.c_[a[0]*v[0], a[1]*v[1], np.ones(len(d['t']))]
def fitp(d, w): return np.linalg.lstsq(X(d)[w], d['ild'][w], rcond=None)[0]
def r2(y, p, base): return 1-((y-p)**2).sum()/((y-base)**2).sum()
if __name__ == '__main__':
    mode, mot, rd, a, b, mf = sys.argv[1:7]; d = load_(mot, rd, float(a), float(b)); y = d['ild']; bl = (d['t']//6).astype(int); u = np.unique(bl); print('n', len(y), 'blocks', len(u), 'ILD sd', y.std().round(1), 'pan range', d['pan'].min().round(2), d['pan'].max().round(2))
    if mode == 'fit':
        pw, pp, pc = np.zeros(len(y)), np.zeros(len(y)), np.zeros(len(y))
        for k in u: w = bl != k; h = ~w; pw[h] = world(fitw(d, w), d['pan'])[h]; pp[h] = (X(d)@fitp(d, w))[h]; pc[h] = y[w].mean()
        print('leave-6s-block-out R2 | world', r2(y, pw, pc).round(3), '| players', r2(y, pp, pc).round(3)); al = np.ones(len(y), bool); m = dict(world=fitw(d, al).tolist(), players=fitp(d, al).tolist(), mean=float(y.mean())); json.dump(m, open(mf, 'w')); print(m)
    else:
        m = json.load(open(mf)); W = world(m['world'], d['pan']); P = X(d)@np.array(m['players']); o = {}; rng = np.random.default_rng(1)
        for nm, p in (('world', W), ('players', P)):
            bs = []; idx = [np.flatnonzero(bl == k) for k in u]
            for _ in range(1000): i = np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))]); bs.append(np.corrcoef(p[i], y[i])[0, 1])
            # null: reassign whole blocks of predictions
            s = np.corrcoef(p, y)[0, 1]; nul = [np.corrcoef(np.roll(p, k), y)[0, 1] for k in rng.integers(40, len(y)-40, 2000)]; o[nm] = dict(r=float(s), ci95=np.percentile(bs, [2.5, 97.5]).tolist(), R2_vs_constant=float(r2(y, p, m['mean'])), p=float((1+(np.array(nul) >= s).sum())/2001))
        o['rig (constant)'] = dict(phase_resultant=float(abs(np.exp(1j*d['ph']).mean())), ild_sd=float(y.std())); o['n'] = len(y); json.dump(o, open(sys.argv[7], 'w'), indent=1); print(json.dumps(o))
