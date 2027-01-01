"""Test 1 precision. Synthetic players with known limb lengths, seen from random directions, with the joint errors measured in Stage 1.
usage: sim_proportions.py seed [net|hand clusters]   (default net 13)"""
import numpy as np, sys
from estimators import envelope_ratio
rng = np.random.default_rng(int(sys.argv[1])); L = dict(thigh=.245, shank=.246, upper=.186, fore=.146)   # textbook adult values, % of height, from memory: only sets the scale here
SD = dict(hip=2.31, knee=1.41, ankle=1.21, shoulder=1.84, elbow=1.29, wrist=1.26); HAND = len(sys.argv) > 2 and sys.argv[2] == 'hand'; M = int(sys.argv[3]) if len(sys.argv) > 3 else 13
if HAND: SD = {k: v/2**.5 for k, v in dict(hip=1.52, knee=.99, ankle=.97, shoulder=1.15, elbow=.83, wrist=1.00).items()}   # one marker's share of the marker-to-marker error
SD = {k: v/1.177/100 for k, v in SD.items()}   # median radial error -> SD per axis, share of H
def ar(n, sd, tau, m): e = rng.normal(0, 1, (m, n)); a = np.exp(-1/(tau*24)); x = np.zeros((m, n)); x[:, 0] = e[:, 0]; [x.__setitem__((slice(None), i), a*x[:, i-1]+np.sqrt(1-a*a)*e[:, i]) for i in range(1, n)]; return sd*x
def noise(s, m, n, keep=.6): return np.stack([np.sqrt(keep)*rng.normal(0, s, (m, 1))+ar(n, np.sqrt(1-keep)*s, .1, m) for _ in 'xy'], -1)   # 60% of the error variance stays constant within a cluster
def limb(l1, l2, a1, f1, s1, s2, s3, view, m, n):
    th = np.radians(a1[0]+ar(n, a1[1], .3, m)); ab = np.radians(ar(n, 8, .5, m)+4); fl = np.radians(np.abs(f1[0]+ar(n, f1[1], .3, m))); u = lambda p: np.stack([np.sin(p)*np.cos(ab), np.sin(ab), -np.cos(p)*np.cos(ab)], -1)
    d1, d2 = l1*u(th), l2*u(th-fl) if f1[2] < 0 else l2*u(th+fl); psi = np.radians(view); P = lambda d: np.stack([d[..., 0]*np.cos(psi)+d[..., 1]*np.sin(psi), d[..., 2]], -1)
    n1, n2, n3 = noise(SD[s1], m, n), noise(SD[s2], m, n), noise(SD[s3], m, n); return np.linalg.norm(P(d1)+n2-n1, axis=-1), np.linalg.norm(P(d2)+n3-n2, axis=-1)
def study(m=M, n=8 if HAND else 60, pose=(20, 20, 40, 20), tl=1., ta=1.):
    view = rng.uniform(0, 360, (m, 1))+ar(n, 25, 1., m); c = np.repeat(np.arange(m), n); s = rng.uniform(.9, 1.1, (m, 1))
    a, b = limb(L['thigh']*tl, L['shank'], pose[:2], (*pose[2:], -1), 'hip', 'knee', 'ankle', view, m, n); d, e = limb(L['upper']*ta, L['fore'], (0, 25), (60, 25, 1), 'shoulder', 'elbow', 'wrist', view, m, n)
    return envelope_ratio((a*s).ravel(), (b*s).ravel(), c)[0]/(L['thigh']*tl/L['shank']), envelope_ratio((d*s).ravel(), (e*s).ravel(), c)[0]/(L['upper']*ta/L['fore'])
K = 150; res = {}
for name, pose in (('running', (20, 20, 40, 20)), ('crouched', (35, 15, 60, 15)), ('upright', (5, 15, 20, 15))):
    X = np.log(np.array([study(pose=pose) for _ in range(K)])); res[name] = (X.mean(0), X.std(0)); print(name, 'one player, %d clusters' % M+': bias %% leg %.1f arm %.1f | SD %% leg %.1f arm %.1f' % (*100*X.mean(0), *100*X.std(0)))
sd = np.mean([r[1] for r in res.values()], 0); spread = np.ptp([r[0] for r in res.values()], 0)/2
D = np.log(np.array([np.array(study())/np.array(study()) for _ in range(K)])); w = 196*D.std(0); print('player A versus B, same kind of movement: 95%% half-width %% leg %.1f arm %.1f' % tuple(w))
hip = np.array([2.0/24.5, 1.0/18.6])*100; tot = np.sqrt((196*sd)**2+(196*spread/np.sqrt(3))**2+hip**2); print('absolute ratio: random %s, pose-mix %s, landmark definition %s -> total 95%% half-width %s %%' % tuple(np.round(x, 1) for x in (196*sd, 100*spread, hip, tot)))
for nm, hw in zip(('thigh/shank', 'upper arm/forearm'), w): se = hw/1.96; print(nm, 'if the players measure exactly equal, likelihood ratio same-build : two random adults = %.1f' % (np.hypot(se, 3.8)/se))
