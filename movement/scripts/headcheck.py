"""Upper-body close-ups (first, middle, last frame) of every head-turn flag. Writes work/cand/heads.jpg"""
import numpy as np, pandas as pd, cv2
from concurrent.futures import ProcessPoolExecutor
from common import *
SRC = str(R.parents[1]/'source/match.mp4'); d = pd.read_csv(R/'results/pose_screen.csv'); d = d[d.code == 'N'].reset_index(drop=True)
def one(a):
    cv2.setNumThreads(1); i, p, f0, f1 = a; z = np.load(R/'work/tracks0.npz')['kpt'][p-1]*2; T = []; cap = cv2.VideoCapture(SRC)
    for g in (f0, (f0+f1)//2, f1):
        cap.set(1, int(g)); im = cap.read()[1]; k = z[g]; c = (k[18]+k[[11, 12]].mean(0))/2; sz = 1.9*np.linalg.norm(k[17]-k[[11, 12]].mean(0)); c = (k[17]+k[[11, 12]].mean(0))/2; s = 290/sz; t = cv2.warpAffine(im, np.array([[s, 0, 145-s*c[0]], [0, s, 145-s*c[1]]]), (290, 290), flags=cv2.INTER_AREA); t = np.clip((t/255.)**.6*255, 0, 255).astype('u1'); [cv2.putText(t, f'{i+1}: {g}', (6, 24), 0, .7, q, w, 16) for q, w in (((0, 0, 0), 4), ((0, 255, 255), 2))]; T.append(t)
    return np.hstack(T+[np.zeros((290, 10, 3), 'u1')])
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: L = list(ex.map(one, [(i, r.player, r['first'], r['last']) for i, r in d.iterrows()]))
    cv2.imwrite(str(R/'work/cand/heads.jpg'), np.vstack([np.hstack(L[i:i+3]) for i in range(0, 21, 3)]), [1, 90]); print(d[['player', 'first', 'last']].T.to_string())
