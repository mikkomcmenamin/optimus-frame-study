"""Uncovered gold robot: both elbows at x6, every 12th frame of showcase 375-447, same scale as elbow_zoom.py (half width 6.5 % of body height)."""
import numpy as np, cv2, pandas as pd
from common import *
m = pd.read_csv(R/'data/marks.csv'); m = m[(m.video != 'match') & (m.pas == 1) & m['id'].str.startswith('g')]; T = {'l': [], 'r': []}
for (i, f), g in m.groupby(['id', 'frame']):
    g = g.set_index('joint'); P = lambda j: g.loc[j, ['x', 'y']].to_numpy(float); hh = np.linalg.norm(P('crown')-(P('l_hip')+P('r_hip'))/2)+sum(np.linalg.norm(P(f'{d}_hip')-P(f'{d}_knee'))+np.linalg.norm(P(f'{d}_knee')-P(f'{d}_ankle')) for d in 'lr')/2; im = cv2.imread(str(R/f'work/frames/{i}.jpg'))
    for d in 'lr':
        c = P(f'{d}_elbow'); q = 250/(.065*hh); t = cv2.warpAffine(im, np.array([[q, 0, 250-q*c[0]], [0, q, 250-q*c[1]]]), (500, 500), flags=cv2.INTER_LANCZOS4); t = np.clip((t/255.)**.5*255, 0, 255).astype('u1'); cv2.putText(t, f'{i} {f} {d} x{q:.1f} s{int(g.state[f"{d}_elbow"])}', (8, 28), 0, .7, (0, 255, 255), 2, 16); T[d].append(t)
n = len(T['l']); k = np.linspace(0, n-1, min(5, n)).astype(int); cv2.imwrite(str(R/'work/cand/gold_elbow.jpg'), np.vstack([np.hstack([T[d][j] for j in k]) for d in 'lr']), [1, 92]); print(n)
