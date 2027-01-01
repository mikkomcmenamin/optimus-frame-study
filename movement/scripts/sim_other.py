"""Tests 2, 5 and 7: expected precision."""
import numpy as np
from estimators import gravity, peak_speed
rng = np.random.default_rng(3)
print('TEST 2: largest gap between a hinge and an even bend, region 0.13 H long'); [print('  bend %d deg: gap %.2f %% of H (needs midline noise <= %.2f %%)' % (b, 100*.13*np.radians(b)/8, 50*.13*np.radians(b)/8)) for b in (15, 30, 45)]
out = []
for T in (.08, .12, .16, .24):                              # length of the fast phase, s
    for pk in (400, 800, 1200):
        r = []
        for _ in range(400):
            t0 = rng.uniform(0, 1/24); ts = np.arange(-8, 9)/24+t0; f = lambda t: pk*T/np.pi*(1-np.cos(np.pi*np.clip(t/T+.5, 0, 1)))/1.0/1.0*1.0    # speed = pk*sin(pi*(t/T+.5))
            a = np.mean([f(ts+x) for x in np.linspace(-1/96, 1/96, 5)], 0)+rng.normal(0, 5.8, 17); r.append(peak_speed(a)/pk)
        out.append((T, pk, np.mean(r), np.std(r)))
print('TEST 5: measured / true peak knee speed'); [print('  fast phase %.2f s, true %4d deg/s: %.2f +/- %.2f' % o) for o in out]
print('TEST 7: gravity from one flight, camera removed, ball 0.22 m')
for name, n, d, hide in (('1242-1254, partly hidden', 13, 130, [9, 10, 11]), ('1916-1926', 11, 98, []), ('740-750 in net', 11, 72, [])):
    for sp in (1, 1.25):
        g = []
        for _ in range(1500):
            t = np.arange(n)/24; k = [i for i in range(n) if i not in hide]; px = d/.22; y = -2.2*t*sp+.5*9.81*sp**2*t**2; cam = rng.normal(0, .4)*t**2/2                 # leftover camera acceleration, SD 0.4 m/s2
            g.append(gravity(t[k], ((y+cam)*px+rng.normal(0, 1.5, n))[k], np.full(len(k), d*(1+rng.normal(0, .025)))))
        print('  %s, playback x%.2f: g = %.1f +/- %.1f (SD)' % (name, sp, np.mean(g), np.std(g)))
