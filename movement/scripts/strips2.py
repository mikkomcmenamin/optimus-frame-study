"""Second read of the sheets whose raters happened to get no drawn figures (00-12, 25-36). Same match rows, new order, and new drawn figures for each
of the two fresh raters (3 rows each: 9 impossible, 9 normal). Writes work/strips/t??.jpg and data/strip_key2.json"""
import json, glob, numpy as np, cv2
from common import *
from figure3d import *
W = R/'work/strips'; SZ = 300; C = {}; [C.update(np.load(f)) for f in sorted(glob.glob(str(W/'c*.npz')))]; K0 = json.load(open(R/'data/strip_key.json')); r = np.random.default_rng(2027); rows = {}
for c, v in K0.items():
    if v['kind'] == 'match' and (int(c[:2]) <= 12 or 25 <= int(c[:2]) <= 36): rows.setdefault(c[:4], []).append(dict(v, img=C[f"{v['player']-1}_{v['frame']}"]))
rows = [rows[k] for k in sorted(rows)]; rows = [rows[i] for i in r.permutation(len(rows))]; h = len(rows)//2; bg = [cv2.GaussianBlur(q[0]['img'], (0, 0), 25) for q in rows[::9]]; key = {}; n0 = 0
for part in (rows[:h], rows[h:]):
    cells = []
    for k in ['K30', 'K45', 'K60', 'N150', 'N180', 'T120', 'T180', 'F180', 'K45']+['ok']*9:
        while True:
            q = human(r); yaw = r.uniform(-180, 180); a = int(k[1:]) if k != 'ok' else 0
            if k[0] == 'K': q['l_leg'] = (r.uniform(-10, 30), -a, 5, 0, 5); q['lean'] = 5
            if k[0] == 'N': q['head'] = q['chest']+a
            if k[0] in 'TF': q['chest'] = q['pelvis']+a; q['head'] = q['chest']
            if k[0] == 'F': q['l_leg'] = q['l_leg'][:3]+(0,)+q['l_leg'][4:]; q['r_leg'] = q['r_leg'][:3]+(0,)+q['r_leg'][4:]
            if k[0] != 'K' or abs(np.sin(np.radians(q['pelvis']+yaw))) > .7: break
        cells.append(dict(kind='drawn', truth=k, img=cv2.GaussianBlur(render(q, yaw, bg[r.integers(len(bg))]), (0, 0), 1.2)))
    r.shuffle(cells); part = part+[cells[i:i+6] for i in (0, 6, 12)]; part = [part[i] for i in r.permutation(len(part))]
    for s in range(0, len(part), 5):
        S_ = np.zeros((5*SZ+40, 6*SZ+20, 3), 'u1')
        for y, q in enumerate(part[s:s+5]):
            for x, c in enumerate(q): t = c['img'].copy(); nm = 'ABCDE'[y]+str(x+1); [cv2.putText(t, nm, (6, 24), 0, .75, k, w, 16) for k, w in (((0, 0, 0), 4), ((0, 255, 255), 2))]; S_[y*(SZ+8):y*(SZ+8)+SZ, x*(SZ+4):x*(SZ+4)+SZ] = t; key[f'{n0:02d}-{nm}'] = {k: v for k, v in c.items() if k != 'img'}
        cv2.imwrite(str(W/f't{n0:02d}.jpg'), S_, [1, 90]); n0 += 1
    print('sheets up to', n0-1)
json.dump(key, open(R/'data/strip_key2.json', 'w'))
