"""Test E on the footage. Openings outlined by hand on the 440 px crops. Brightness in linear light. Cloth = black leggings along thighs and shins, same player, same frame."""
import numpy as np, pandas as pd, cv2
from concurrent.futures import ThreadPoolExecutor
from common import *
K, S, H = load(.994)
POLY = {('a263', 259, 1): [(150,108),(165,128),(205,152),(215,172),(145,175),(140,150)], ('a263', 262, 1): [(157,190),(175,215),(210,238),(215,258),(145,262),(145,225)], ('k2467', 2467, 1): [(155,162),(168,175),(185,190),(225,210),(235,225),(145,232),(145,200)],
 ('e2513', 2512, 1): [(182,215),(190,238),(215,265),(245,290),(225,313),(185,318),(155,290),(160,250)], ('e2513', 2513, 1): [(222,218),(232,245),(255,270),(285,292),(265,312),(215,318),(190,290),(195,250)], ('j2562', 2562, 1): [(190,120),(225,124),(248,160),(252,200),(243,222),(200,238),(145,248),(168,190),(183,150)],
 ('f2599', 2602, 1): [(304,232),(310,274),(242,266),(242,256),(285,244)], ('f2599', 2604, 1): [(310,214),(322,264),(242,262),(242,252),(290,244)], ('g3332', 3326, 1): [(210,150),(256,210),(248,220),(207,213),(187,185),(192,162)], ('g3332', 3334, 1): [(200,178),(222,202),(236,230),(218,247),(187,238),(163,215),(182,192)],
 ('i4223', 4223, 2): [(190,172),(253,168),(268,200),(262,246),(207,258),(202,225)], ('i4223', 4226, 2): [(288,170),(328,163),(350,188),(352,236),(282,243),(286,200)]}
lin = lambda im: (lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)@np.array([.0722, .7152, .2126]))(im.astype(float)/255)
def one(a):
    cv2.setNumThreads(1); (n, f, p), poly = a; p -= 1; c = lin(cv2.imread(str(R/f'work/elbows/{n}_{f}.png'))); m = np.zeros(c.shape, 'u1'); cv2.fillPoly(m, [np.array(poly)], 1); v = c[m > 0]; cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, f); im = cap.read()[1]; L = lin(im); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); g = []
    for i, j in ((11, 13), (12, 14), (13, 15), (14, 16)):
        if min(S[p, f, i], S[p, f, j]) < .5: continue
        q = np.zeros(L.shape, 'u1'); A, B = K[p, f, i]*.85+K[p, f, j]*.15, K[p, f, i]*.15+K[p, f, j]*.85; cv2.line(q, tuple(A.astype(int)), tuple(B.astype(int)), 1, int(.03*H[p, f])); g.append(L[(q > 0) & (L < .25) & ((hsv[..., 1] < 110) | (L < .02))])
    g = np.concatenate(g) if g else np.array([np.nan]); return dict(run=n, frame=f, player=p+1, floor=np.quantile(v, .25), middle=np.median(v), glint=np.quantile(v, .95), cloth_sun=np.quantile(g, .9), cloth_mid=np.median(g), cloth_shade=np.quantile(g, .1), black=np.quantile(L, .001))
with ThreadPoolExecutor(6) as ex: d = pd.DataFrame(ex.map(one, POLY.items()))
d['middle/sun'] = d.middle/d.cloth_sun; d['floor/sun'] = d.floor/d.cloth_sun; d['floor/shade'] = d.floor/d.cloth_shade; d.to_csv(R/'results/elbow_light.csv', index=False, float_format='%.4f'); print(d.round(4).to_string())
z = np.load(R/'work/sim_elbow_light.npz'); g = d.groupby('run')['middle/sun'].median(); print('\nper sighting', g.round(2).to_dict())
for k in z: x = z[k][:, 0]; print(k, 'share of simulated views at or below each sighting', [round(float((x <= v).mean()), 2) for v in g], ' within ±25 %:', [round(float(((x > v*.75) & (x < v*1.25)).mean()), 2) for v in g])
