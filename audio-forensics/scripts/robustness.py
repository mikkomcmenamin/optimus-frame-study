"""Checks promised in the plan: V without the two passages used by the earlier study, time-reversed motion, C5/C6 per quarter.
usage: robustness.py match.wav motion.npz out.json"""
import sys; from common import *; import tests as T
def cut(d, holes):
    """remove whole video frames (2000 samples each) from sound and motion alike"""
    import events as ev
    n = d['n']; keep = np.ones(n, bool); s0 = int(round(d['off']*SR))
    for p, q in holes: keep[int((p-d['a'])*FPS):int((q-d['a'])*FPS)] = False
    x = d['x'][s0:s0+n*2000]; x = np.pad(x, ((0, n*2000-len(x)), (0, 0))).reshape(n, 2000, 2)[keep].reshape(-1, 2); new = np.cumsum(keep)-1; c = d['con']; c = c[keep[c[:, 0].astype(int)]].copy(); c[:, 0] = new[c[:, 0].astype(int)]; t, z = ev.onset(x)
    return dict(d, x=x, n=int(keep.sum()), V=d['V'][:, keep], ht=d['ht'][:, keep], az=d['az'][:, keep], H=d['H'][keep], con=c, t=t, z=np.clip(z, 0, 15), off=0.)
def rev(d):
    c = d['con'].copy(); c[:, 0] = d['n']-1-c[:, 0]; return dict(d, V=d['V'][:, ::-1], ht=d['ht'][:, ::-1], az=d['az'][:, ::-1], H=d['H'][::-1], con=c[::-1])
def job(q):
    import warnings; warnings.filterwarnings('ignore'); nm, a, b, mode, which, wav, mot = q; rng = np.random.default_rng(11); d = T.ctx(wav, mot, a, b)
    if mode == 'cut': d = cut(d, [(133, 140), (169, 174)])
    if mode == 'rev': d = rev(d)
    r = dict(name=nm, mode=mode, seconds=d['n']/FPS)
    if '1' in which: r['C1'] = T.evoked(d['con'][:, 0], d, rng, 3000)
    if '2' in which: r['C2'] = T.c2(d, rng)['all']
    if '3' in which: r['C3'] = T.c3(d, rng, 200)[0]
    if '5' in which: r.update(T.c5(d, rng))
    return r
if __name__ == '__main__':
    from multiprocessing import get_context
    w, m = sys.argv[1:3]; J = [('V minus earlier passages', 89, 177.8, 'cut', k, w, m) for k in ('1', '2', '3', '5')]+[(f'{s} reversed', a, b, 'rev', k, w, m) for s, a, b in (('D', 0, 89), ('V', 89, 177.8)) for k in ('1', '5')]
    J += [(f'{s} quarter {i+1}', a+i*(b-a)/4, a+(i+1)*(b-a)/4, '', '5', w, m) for s, a, b in (('D', 0, 89), ('V', 89, 176.9)) for i in range(4)]
    with get_context('spawn').Pool(5) as p: R = p.map(job, J, chunksize=1)
    json.dump(R, open(sys.argv[3], 'w'), indent=1, default=float)
    for r in R: print(r['name'], round(r['seconds'], 1), {k: {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a in ('n', 'effect', 'rho', 'p', 'max_z', 'null95', 'ci95')} for k, v in r.items() if isinstance(v, dict)})
