"""Known-answer scenes for test E. A bent arm made of two tubes and an open scoop at the outer elbow, lit by a sun and a sky. Inside: nothing (hollow), a person's
sleeved elbow with 1-2.5 cm clearance, or a shallow pocket 0.5-1.5 cm deep. Units cm. Output: floor brightness / sunlit cloth, only for views where the sun hits the rim."""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
def cap(p, a, b, r): d = b-a; t = np.clip(((p-a)@d)/(d@d), 0, 1)[..., None]; return np.linalg.norm(p-a-t*d, axis=-1)-r
def tube(p, a, b, R, w):                                       # open tube: wall of thickness w
    d = b-a; L = np.linalg.norm(d); u = d/L; t = (p-a)@u; r = np.linalg.norm(p-a-t[..., None]*u, axis=-1); q = np.stack([abs(r-(R-w/2))-w/2, abs(t-L/2)-L/2], -1); return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)
def scene(kind, fl, R, clr, gap):
    u = np.array([0, 0, 1.]); f = np.array([np.sin(fl), 0, -np.cos(fl)]); O = np.zeros(3); w = .35; ra = R-w-clr
    parts = [lambda p: tube(p, gap*u, 24*u, R, w), lambda p: tube(p, gap*f, 22*f, R, w)]; nshell = 2   # outer side is -x; the gap between the tubes opens there
    if kind == 'sleeve': parts.append(lambda p: np.minimum(cap(p, 24*u, O, ra), cap(p, O, 22*f, ra)))
    elif kind == 'pocket': parts.append(lambda p: np.minimum(cap(p, 24*u, O, R-w-clr), cap(p, O, 22*f, R-w-clr)))
    else: parts.append(lambda p: np.minimum(cap(p, 24*u, O, 1.6), cap(p, O, 22*f, 1.6)))                # hollow: only a slim central strut
    return parts, nshell
def march(parts, o, d, tmax=70, n=70):
    t = np.zeros(len(o)); hit = np.full(len(o), -1); live = np.ones(len(o), bool)
    for _ in range(n):
        i = np.flatnonzero(live)
        if not len(i): break
        D = np.stack([g(o[i]+t[i, None]*d[i]) for g in parts]); k = D.argmin(0); m = D.min(0); h = m < .02; hit[i[h]] = k[h]; live[i[h]] = False; t[i[~h]] += np.maximum(m[~h], .02); live[i[t[i] > tmax]] = False
    return t, hit
def one(a):
    kind, seed = a; g = np.random.default_rng(seed); fl = np.radians(g.uniform(40, 115)); R = g.uniform(5.2, 7.2); clr = {'sleeve': g.uniform(1, 2.5), 'pocket': g.uniform(.5, 1.5), 'hollow': 0}[kind]; gap = g.uniform(3.2, 5.5); parts, ns = scene(kind, fl, R, clr, gap)
    def unit(az, el): return np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
    out = np.array([-np.cos(fl/2), 0, -np.sin(fl/2)]); side = np.array([0, 1., 0])                        # outer direction of the bend
    v = out*g.uniform(.2, 1)+side*g.choice([-1, 1])*g.uniform(.1, 1)+g.normal(0, .25, 3); v /= np.linalg.norm(v); s = out*g.uniform(.1, 1)+side*g.uniform(-1, 1)+g.normal(0, .35, 3); s /= np.linalg.norm(s)
    x = np.cross(v, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, v); n = 44; G = np.linspace(-9, 9, n); X, Y = np.meshgrid(G, G); o = v*35+out*(R*.45)+X.ravel()[:, None]*x+Y.ravel()[:, None]*y; d = np.tile(-v, (n*n, 1)); t, h = march(parts, o, d); P = o+t[:, None]*d
    f = h >= 0; N = np.zeros_like(P); e = .05
    for k in range(3): q = np.zeros(3); q[k] = e; N[f, k] = np.stack([g2(P[f]+q) for g2 in parts]).min(0)-np.stack([g2(P[f]-q) for g2 in parts]).min(0)
    N[f] /= np.linalg.norm(N[f], axis=1)[:, None]+1e-9; Q = P[f]+N[f]*.12; _, sh = march(parts, Q, np.tile(s, (f.sum(), 1)), 40, 50); sky = np.zeros(f.sum())
    for _ in range(8): r = g.normal(size=(f.sum(), 3)); r /= np.linalg.norm(r, axis=1)[:, None]; r = np.where((r*N[f]).sum(1)[:, None] < 0, -r, r); _, b = march(parts, Q, r, 25, 30); sky += (b < 0)*(r*N[f]).sum(1)*2/8
    dif = np.clip(N[f]@s, 0, 1)*(sh < 0); E = np.zeros(n*n); E[f] = dif*1.0+.18*sky; inner = h >= ns
    # inside walls of the tubes seen through the gap count as floor too: shell hits whose normal points towards the axis
    ax = np.where((np.linalg.norm(P-np.clip(P@np.array([0, 0, 1.]), 0, 24)[:, None]*np.array([0, 0, 1.]), axis=1) < np.linalg.norm(P-np.clip(P@np.array([np.sin(fl), 0, -np.cos(fl)]), 0, 22)[:, None]*np.array([np.sin(fl), 0, -np.cos(fl)]), axis=1))[:, None], np.array([0, 0, 1.]), np.array([np.sin(fl), 0, -np.cos(fl)])); rad = P-(P*ax).sum(1)[:, None]*ax; inwall = (h >= 0) & (h < ns) & ((rad*N).sum(1) < 0)
    floor = inner | inwall; rim = (h >= 0) & (h < ns) & ~inwall; near = rim & (np.linalg.norm(P-out*R*.5, axis=1) < R*1.5)
    if floor.sum() < 25 or near.sum() < 25 or np.quantile(E[near], .9) < .6: return None
    return np.median(E[floor])/(.8+.18*.7), np.quantile(E[floor], .25)/(.8+.18*.7)       # cloth in sun: bright part of a leg, facing the sun at about 37 degrees
if __name__ == '__main__':
    M = 420; out = {}
    with ProcessPoolExecutor(7) as ex:
        for k in ('hollow', 'pocket', 'sleeve'): r = [x for x in ex.map(one, [(k, i) for i in range(M)], chunksize=10) if x]; out[k] = np.array(r); q = np.quantile(out[k][:, 0], [.05, .25, .5, .75, .95]); print(f'{k:7s} n={len(r):3d} floor/cloth 5-95%: {np.round(q, 2)}  share below 0.25: {(out[k][:, 0] < .25).mean():.2f}  share below 0.5: {(out[k][:, 0] < .5).mean():.2f}', flush=True)
    np.savez('../work/sim_elbow_light.npz', **out)
