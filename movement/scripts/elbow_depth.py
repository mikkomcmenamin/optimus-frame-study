"""Test B: depth of inner bright parts below the rim, from hand marks on the ruled 440 px crops (18.2 px = 1 cm on a 1.73 m figure), and spacing of the inner teeth.
Marks carry an assumed error of 3 px (1 s.d.). First step: could a 3 cm deep part be told from a surface mark? Second step: the footage."""
import numpy as np, cv2
from scipy.signal import find_peaks
from scipy.ndimage import map_coordinates, gaussian_filter1d
g = np.random.default_rng(5); PX = 18.2; n = 40000; e = lambda *s: g.normal(0, 3, (n,)+s)
def row(t1, t2, a1, a2):
    """Row of teeth seen twice: spacing ratio gives the turn; part offset along the row gives depth. t = spacing over two teeth gaps, a = offset of the part from the middle tooth."""
    T1, T2 = t1+e(), t2+e(); face = np.maximum(T1, T2)*g.uniform(1, 1.25, n); c1, c2 = np.clip(T1/face, .05, 1), np.clip(T2/face, .05, 1); s1, s2 = np.sqrt(1-c1**2), np.sqrt(1-c2**2); A1, A2 = a1+e()*1.4, a2+e()*1.4; D = c2*s1-c1*s2; ok = abs(D) > .1; return np.where(ok, (A1*c2-A2*c1)/np.where(ok, D, 1), np.nan)/PX
def ring(h1, h2, f1, f2):
    """Opening seen from above twice: its height gives the tilt, the part's place between the two rims gives depth below the plane of the rims."""
    H1, H2 = h1+e()*1.4, h2+e()*1.4; D = np.maximum(H1, H2)*g.uniform(1, 1.5, n); a1, a2 = np.arcsin(np.clip(H1/D, .05, 1)), np.arcsin(np.clip(H2/D, .05, 1)); d = 1/np.tan(a2)-1/np.tan(a1); ok = abs(d) > .1; return np.where(ok, (f2+e()/h2-f1-e()/h1)*D/np.where(ok, d, 1), np.nan)/PX
q = lambda x: np.round(np.nanquantile(abs(x), [.05, .5, .95]), 1)
print('DETECTABILITY: middle and 90 % range of |depth| in cm recovered for known depths')
for z in (0, 1, 2, 3, 5):
    c1, c2 = .75, .97; s1, s2 = np.sqrt(1-c1**2), np.sqrt(1-c2**2); X = 35; r = row(74*c1, 74*c2, X*c1+z*PX*s1, X*c2+z*PX*s2); D, a1, a2 = 115, np.arcsin(.83), np.arcsin(.70); k = ring(D*np.sin(a1), D*np.sin(a2), .55+z*PX/D/np.tan(a1), .55+z*PX/D/np.tan(a2)); print(f'  true {z} cm   row of teeth {q(r)}   opening from above {q(k)}')
print('FOOTAGE'); print('  2559 to 2562, upper streak', q(row(57, 73, 31, 38)), '  lower streak', q(row(57, 73, 47, 42))); print('  4224 to 4227, dot         ', q(ring(95, 80, .62, .69)))
print('TEETH: peaks along the inner edge of the cup (positions in cm)')
for run, f, a, b in (('j2562', 2556, (150, 223), (235, 213)), ('j2562', 2558, (145, 236), (228, 229)), ('j2562', 2559, (160, 236), (245, 224)), ('j2562', 2562, (122, 254), (228, 238)), ('f2599', 2603, (215, 252), (302, 252)), ('f2599', 2604, (228, 256), (302, 252)), ('f2599', 2605, (222, 252), (302, 252))):
    t = cv2.cvtColor(cv2.imread(f'../work/elbows/{run}_{f}.png'), 6).astype(float); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); s = np.arange(0, L, .5); P = a+(b-a)*s[:, None]/L; nn = np.array([-(b-a)[1], (b-a)[0]])/L; v = np.mean([map_coordinates(t, [P[:, 1]+k*nn[1], P[:, 0]+k*nn[0]], order=1) for k in (-3, 0, 3)], 0); v = gaussian_filter1d(v, 3); k = find_peaks(v, prominence=6)[0]; print(f'  {run} {f}: at {np.round(s[k]/PX, 2)}  gaps {np.round(np.diff(s[k])/PX, 2)}')
