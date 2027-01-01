"""Steadiest close view of each bent elbow per second of the match, both players. Writes work/elbows/all.jpg (numbered) and data/elbow_views.csv"""
import numpy as np, pandas as pd, cv2
from concurrent.futures import ThreadPoolExecutor
from common import *
K, S, H = load(.994); C = []
for p in (0, 1):
    for e, s, h in ((7, 5, 9), (8, 6, 10)):
        v = np.full(N, np.nan); v[1:-1] = np.linalg.norm(K[p, 2:, e]-K[p, :-2, e], axis=-1)/4; a, b = K[p, :, s]-K[p, :, e], K[p, :, h]-K[p, :, e]; fl = 180-np.degrees(np.arccos((a*b).sum(-1)/np.linalg.norm(a, axis=-1)/np.linalg.norm(b, axis=-1)))
        ok = (H[p] > 800) & (fl > 30) & (S[p, :, [e, s, h]].min(0) > .55) & (v/H[p] < .006) & (K[p, :, e] > 80).all(-1) & (K[p, :, e, 0] < 3760) & (K[p, :, e, 1] < 1950); sc = np.where(ok, H[p]/(1+(v/3)**2), 0)
        while sc.max() > 0: i = int(sc.argmax()); C.append(dict(player=p+1, side='LR'[e-7], e=e, frame=i, flex=fl[i], blur_px=v[i], H=H[p, i])); sc[max(0, i-36):i+37] = 0
d = pd.DataFrame(C).sort_values('H', ascending=False).head(48).sample(frac=1, random_state=3).reset_index(drop=True); d['view'] = d.index+1; d.to_csv(R/'data/elbow_views.csv', index=False, float_format='%.1f')
def one(r):
    cv2.setNumThreads(1); cap = cv2.VideoCapture(str(R.parents[1]/'source/match.mp4')); cap.set(1, r.frame); im = cap.read()[1]; c = K[r.player-1, r.frame, r.e]; q = 210/(.075*r.H); t = cv2.warpAffine(im, np.array([[q, 0, 210-q*c[0]], [0, q, 210-q*c[1]]]), (420, 420), flags=cv2.INTER_LANCZOS4); t = np.clip((t/255.)**.55*255, 0, 255).astype('u1'); [cv2.putText(t, str(r.view), (8, 32), 0, 1, k, w, 16) for k, w in (((0, 0, 0), 5), ((0, 255, 255), 2))]; return t
with ThreadPoolExecutor(6) as ex: T = list(ex.map(one, d.itertuples()))
for k in range(0, 48, 24): u = T[k:k+24]; u += [np.zeros_like(T[0])]*(24-len(u)); cv2.imwrite(str(R/f'work/elbows/sheet{k//24+1}.jpg'), np.vstack([np.hstack(u[i:i+6]) for i in range(0, 24, 6)]), [1, 92])
print(len(C), len(d), d.groupby(['player', 'side']).size().to_dict())
