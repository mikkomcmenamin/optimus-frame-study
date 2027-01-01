"""Blind marking crops with a coordinate grid, coded names, batches for 7 markers. Repeats get another crop, scale, code and marker."""
import json, numpy as np, pandas as pd, cv2, pathlib
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[1]; d = pd.read_csv(R/'data/sample.csv').set_index('id'); T = json.load(open(R/'work/targets_auto.json'))
rng = np.random.default_rng(7); NB = 7; only = {'m058', 'm059', 'm132', 'm133', 'm150', 'm151', 'm152', 'm153'}   # checked by eye: one player in view
def grid(im):
    h, w = im.shape[:2]; o = im.copy()
    for x in range(0, w, 50): cv2.line(o, (x, 0), (x, h), (255, 255, 255), 1)
    for y in range(0, h, 50): cv2.line(o, (0, y), (w, y), (255, 255, 255), 1)
    im = cv2.addWeighted(o, .16, im, .84, 0)
    for x in range(0, w, 100): cv2.line(im, (x, 0), (x, h), (255, 255, 0), 1); [cv2.putText(im, str(x), (x+2, y), 0, .45, c, t) for y in (12, h-4) for c, t in (((0, 0, 0), 3), ((0, 255, 255), 1))]
    for y in range(0, h, 100): cv2.line(im, (0, y), (w, y), (255, 255, 0), 1); [cv2.putText(im, str(y), (x, y-2), 0, .45, c, t) for x in (2, w-36) for c, t in (((0, 0, 0), 3), ((0, 255, 255), 1))]
    return im
ids = list(d.index); first = {i: k % NB for k, i in enumerate(rng.permutation(ids))}; rep = [i for i in ids if d.repeat[i]]
jobs = [(i, 1, first[i]) for i in ids]+[(i, 2, (first[i]+1+k % (NB-1)) % NB) for k, i in enumerate(rng.permutation(rep))]
codes = [f'{c:04d}' for c in rng.choice(9000, len(jobs), False)+1000]; rows = []; out = R/'work/crops'; out.mkdir(exist_ok=True)
for (i, p, b), c in zip(jobs, codes):
    x0, y0, x1, y1 = T[i]['box']; H = y1-y0; tall, mar = (1000, .11) if p == 1 else (900, .16)
    jx, jy = (0, 0) if p == 1 else rng.uniform(-.05, .05, 2)*H; s = tall/H; cx = (x0+x1)/2+jx; W = max((x1-x0)*1.35, H*.72)
    two = T[i]['n'] == 2 or (i[0] == 'm' and i not in only)
    txt = ('the only figure' if not two else f'the player whose HEAD is further {d.side[i].upper()} of the two players') if i[0] == 'm' else 'the only figure'
    rows.append(dict(code=c, id=i, pas=p, batch=b, x0=cx-W/2, y0=y0-mar*H+jy, scale=s, w=int(W*s), h=int((1+2*mar)*H*s), target=txt))
def make(r):
    im = cv2.imread(str(R/f'work/frames/{r["id"]}.jpg')); M = np.array([[r['scale'], 0, -r['x0']*r['scale']], [0, r['scale'], -r['y0']*r['scale']]])
    if r['scale'] < .8: im = cv2.GaussianBlur(im, (0, 0), .35/r['scale'])
    c = cv2.warpAffine(im, M, (r['w'], r['h']), flags=cv2.INTER_CUBIC); g = np.clip((c/255.)**.75*255, 0, 255).astype('u1')        # lifted shadows, same for all
    cv2.imwrite(str(out/f'{r["code"]}.jpg'), grid(g), [1, 92])
with ThreadPoolExecutor(5) as e: list(e.map(make, rows))
q = pd.DataFrame(rows); q.to_csv(R/'data/crops.csv', index=False); dots = {}
for b in range(NB):
    r = rows[int(rng.integers(len(rows)))]; im = cv2.imread(str(out/f'{r["code"]}.jpg')); h, w = im.shape[:2]; dots[b] = {}
    im = grid(cv2.GaussianBlur(im, (0, 0), 12))
    for n in 'ABCDEFGHIJKL': x, y = int(rng.integers(40, w-40)), int(rng.integers(40, h-40)); dots[b][n] = [x, y]; cv2.circle(im, (x, y), 4, (0, 0, 255), -1); cv2.putText(im, n, (x+8, y-8), 0, .7, (0, 0, 0), 4); cv2.putText(im, n, (x+8, y-8), 0, .7, (255, 255, 255), 2)
    cv2.imwrite(str(out/f'dots{b}.jpg'), im, [1, 92]); g = q[q.batch == b].sample(frac=1, random_state=b)
    (R/f'work/batch{b}.txt').write_text('\n'.join(f'{a.code}.jpg  target: {a.target}' for a in g.itertuples())+'\n')
json.dump(dots, open(R/'work/dots_truth.json', 'w')); print(q.batch.value_counts().to_dict(), q[['w', 'h', 'scale']].describe().round(2).loc[['min', '50%', 'max']])
m = q[q.pas == 2].merge(q[q.pas == 1], on='id'); print('repeats', len(m), 'same marker', (m.batch_x == m.batch_y).sum())
