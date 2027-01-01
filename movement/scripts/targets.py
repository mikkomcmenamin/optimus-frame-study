"""Choose the target box per sampled frame (two largest people, image-left or image-right) and draw check sheets."""
import json, glob, pandas as pd, numpy as np, cv2, pathlib
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[1]; d = pd.read_csv(R/'data/sample.csv'); B = {}
for f in glob.glob(str(R/'work/boxes?.json')): B.update(json.load(open(f)))
T = {}
for r in d.itertuples():
    b = [x[:4] for x in B[r.id] if x[3]-x[1] > 200]; b = sorted(b, key=lambda x: -(x[3]-x[1]))[:2 if r.video == 'match' else 1]; b.sort(key=lambda x: x[0]+x[2])
    T[r.id] = dict(n=len(b), box=(b[0] if r.side != 'right' else b[-1]) if b else None, other=[x for x in b])
json.dump(T, open(R/'work/targets_auto.json', 'w'))
def tile(r):
    im = cv2.imread(str(R/f'work/frames/{r.id}.jpg'), cv2.IMREAD_REDUCED_COLOR_4); s = 480/im.shape[1]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); s /= 4
    for x in T[r.id]['other']: a = (np.array(x)*s).astype(int); t = x == T[r.id]['box']; cv2.rectangle(im, a[:2].tolist(), a[2:].tolist(), (0, 255, 255) if t else (255, 120, 0), 2 if t else 1)
    cv2.putText(im, f'{r.id} {r.side[0]} n{T[r.id]["n"]}', (4, 20), 0, .6, (0, 0, 0), 4); cv2.putText(im, f'{r.id} {r.side[0]} n{T[r.id]["n"]}', (4, 20), 0, .6, (255, 255, 255), 1); return im
with ThreadPoolExecutor(4) as e: I = list(e.map(tile, d.itertuples()))
m = I[:160]; h = m[0].shape[0]
for k in range(0, 160, 32): cv2.imwrite(str(R/f'work/t{k//32}.jpg'), np.vstack([np.hstack(m[i:i+4]) for i in range(k, k+32, 4)]), [1, 85])
print('boxes found:', pd.Series([T[i]['n'] for i in d.id]).value_counts().to_dict(), [i for i in d.id if T[i]['n'] < 2 and i[0] == 'm'])
