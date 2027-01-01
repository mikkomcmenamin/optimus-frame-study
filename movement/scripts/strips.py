"""S2 material: strips of six crops (every 4th frame, one player) from the whole match, with drawn known poses mixed in. usage: strips.py part parts | strips.py sheets"""
import sys, json, glob, numpy as np, cv2, pathlib
from common import *
from figure3d import *
cv2.setNumThreads(1); W = R/'work/strips'; SZ = 300
def boxes():
    z = np.load(R/'work/tracks0.npz')['kpt']; b = np.concatenate([np.nanmin(z, 2), np.nanmax(z, 2)], -1); t = np.arange(N)
    for p in (0, 1):
        ok = np.isfinite(b[p, :, 0])
        for k in range(4): b[p, :, k] = np.interp(t, t[ok], b[p, ok, k])
    return b                                               # 1920-wide proxy pixels, gaps interpolated
if sys.argv[1] != 'sheets':
    p0, n = int(sys.argv[1]), int(sys.argv[2]); b = boxes(); F = np.arange(0, N, 4); e = np.linspace(0, len(F), n+1).astype(int); F = F[e[p0]:e[p0+1]]; cap = cv2.VideoCapture(str(R/'work/p1920i.mp4')); cap.set(1, int(F[0])); f = int(F[0]); out = {}
    for g in F:
        while f < g: cap.grab(); f += 1
        im = cap.read()[1]; f += 1
        for p in (0, 1):
            x0, y0, x1, y1 = b[p, g]; c = np.array([(x0+x1)/2, (y0+y1)/2]); s = SZ/(1.28*max(x1-x0, y1-y0)); A = np.array([[s, 0, SZ/2-s*c[0]], [0, s, SZ/2-s*c[1]]]); t = cv2.warpAffine(im, A, (SZ, SZ), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); out[f'{p}_{g}'] = np.clip((t/255.)**.7*255, 0, 255).astype('u1')
    np.savez(W/f'c{p0}.npz', **out); print(p0, len(out))
else:
    C = {}; [C.update(np.load(f)) for f in sorted(glob.glob(str(W/'c*.npz')))]; r = np.random.default_rng(99); rows = []
    for p in (0, 1):
        F = list(range(0, N, 4))
        for i in range(0, len(F), 6): rows.append([dict(kind='match', player=p+1, frame=g, img=C[f'{p}_{g}']) for g in F[i:i+6]])
    print('match rows', len(rows), 'cells', sum(map(len, rows))); bg = [cv2.GaussianBlur(x['img'], (0, 0), 25) for q in rows[::40] for x in q[:1]]; kinds = ['K30', 'K45', 'K60', 'N150', 'N180', 'T120', 'T180', 'F180']*3; cells = []
    for k in kinds+['ok']*24:
        while True:
            q = human(r); yaw = r.uniform(-180, 180); a = int(k[1:]) if k != 'ok' else 0
            if k[0] == 'K': q['l_leg'] = (r.uniform(-10, 30), -a, 5, 0, 5); q['lean'] = 5
            if k[0] == 'N': q['head'] = q['chest']+a
            if k[0] == 'T': q['chest'] = q['pelvis']+a; q['head'] = q['chest']
            if k[0] == 'F': q['chest'] = q['pelvis']+a; q['head'] = q['chest']; q['l_leg'] = q['l_leg'][:3]+(0,)+q['l_leg'][4:]; q['r_leg'] = q['r_leg'][:3]+(0,)+q['r_leg'][4:]
            if k[0] != 'K' or abs(np.sin(np.radians(q['pelvis']+yaw))) > .7: break      # a backward knee can only be seen from the side
        im = render(q, yaw, bg[r.integers(len(bg))]); cells.append(dict(kind='drawn', truth=k, img=cv2.GaussianBlur(im, (0, 0), 1.2)))
    r.shuffle(cells); rows += [cells[i:i+6] for i in range(0, 48, 6)]; order = r.permutation(len(rows)); rows = [rows[i] for i in order]; key = {}
    for s in range(0, len(rows), 5):
        S_ = np.zeros((5*SZ+5*8, 6*SZ+5*4, 3), 'u1')
        for y, q in enumerate(rows[s:s+5]):
            for x, c in enumerate(q):
                t = c['img'].copy(); n_ = f'{s//5:02d}-{"ABCDE"[y]}{x+1}'; [cv2.putText(t, n_[3:], (6, 24), 0, .75, k, w, 16) for k, w in (((0, 0, 0), 4), ((0, 255, 255), 2))]; S_[y*(SZ+8):y*(SZ+8)+SZ, x*(SZ+4):x*(SZ+4)+SZ] = t; key[n_] = {k: v for k, v in c.items() if k != 'img'}
        cv2.imwrite(str(W/f's{s//5:02d}.jpg'), S_, [1, 90])
    json.dump(key, open(R/'data/strip_key.json', 'w')); print('sheets', len(rows)//5+(len(rows) % 5 > 0)); cv2.imwrite(str(W/'drawn_check.jpg'), np.vstack([np.hstack([c['img'] for c in cells[i:i+12]]) for i in range(0, 48, 12)])); print([c['truth'] for c in cells])
