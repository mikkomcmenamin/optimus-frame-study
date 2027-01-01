"""Would the motion-free line search see a motor? Tones that follow a joint's measured speed are planted at rising levels.
usage: glide_power.py match.wav motion.npz out.json"""
import sys; from common import *; import tests as T, glides as G, sensitivity as S
def job(q):
    import warnings; warnings.filterwarnings('ignore'); wav, mot, lev, seed = q; rng = np.random.default_rng(seed); a = float(rng.uniform(5, 65)); d = T.ctx(wav, mot, a, a+15, rng.uniform(15, 160)); ok = np.flatnonzero(np.isfinite(d['V']).mean(1) > .7)
    if not len(ok): return None
    j = int(rng.choice(ok)); pk = np.nanpercentile(d['V'][j], 95); k = float(np.exp(rng.uniform(np.log(1500), np.log(7000))))/pk; y, f = S.motor(d, j, k, rng, harmonics=(1, 2)); x = S.add(d, y, f, lev)['x'] if lev is not None else d['x']
    F, t, B, A = G.score(x); P = [p for p in G.peaks(F, t, B, A, 9.5) if 300 < p[1] < 9000 and abs(p[2]) >= 2000]; u = np.arange(len(f))/SR; hit = 0
    for p in P: g = np.interp(p[0], u, f); hit += min(abs(p[1]-g), abs(p[1]-2*g)) < max(150, .05*p[1])
    return dict(level=-99 if lev is None else lev, found=len(P), on_track=int(hit))
if __name__ == '__main__':
    from multiprocessing import get_context; import pandas as pd
    J = [(*sys.argv[1:3], l, s) for s in range(10) for l in (None, -3, 3, 9, 15, 21)]
    with get_context('spawn').Pool(4) as p: R = [r for r in p.map(job, J, chunksize=2) if r]
    D = pd.DataFrame(R); D['any'] = D.on_track > 0; g = D.groupby('level').agg(runs=('any', 'size'), detected=('any', 'mean'), lines_per_run=('found', 'mean')); print(g); json.dump(g.reset_index().to_dict('records'), open(sys.argv[3], 'w'), indent=1)
