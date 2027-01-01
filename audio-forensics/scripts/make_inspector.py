"""Data and spectrogram tiles for inspector/index.html. usage: make_inspector.py match.wav"""
import sys, pandas as pd; from common import *; from PIL import Image; import matplotlib.cm
O = ROOT/'inspector'; x = load(sys.argv[1])[:int(178*SR)]; M = np.load(DATA/'motion.npz'); E = pd.read_csv(RES/'events.csv'); T = pd.read_csv(RES/'tone_passages.csv')
f, t, L = stft(x[:, 0], 1024, 480); _, _, R = stft(x[:, 1], 1024, 480); P = 10*np.log10((abs(L)**2+abs(R)**2)/2+1e-13); P -= np.percentile(P[:, t < 175], 20, axis=1)[:, None]; P = P[1:301][::-1]; C = (seqmap()(np.clip((P-3)/35, 0, 1))[..., :3]*255).astype('u1'); W = 3000                 # 46.9 Hz x 10 ms per pixel
for i in range(0, C.shape[1], W): Image.fromarray(C[:, i:i+W]).quantize(64, dither=0).save(O/f'spec{i//W}.png', optimize=True)
J = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 19]; K = M['kpt'][:, :, J]*(1280/1920); H = M['height']; V = np.abs(M['vel'])
k = [[None if not np.isfinite(H[p, i]) else [int(round(v)) for v in np.nan_to_num(K[p, i]).ravel()] for i in range(4267)] for p in (0, 1)]; v = [[None if not np.isfinite(q) else round(float(q), 1) for q in r] for r in V]
D = dict(fps=FPS, size=[1280, 676], tiles=-(-C.shape[1]//W), tileSeconds=W*480/SR, t0=float(t[0]), fmax=float(f[300]), joints=[str(s) for s in M['names']], kpt=k, vel=v, contacts=[[int(r[0]), int(r[1]), int(r[2])] for r in M['contacts']], events=json.loads(E.to_json(orient='records')), tone=json.loads(T.to_json(orient='records')))
(O/'data.js').write_text('window.DATA='+json.dumps(D, separators=(',', ':'))+'\n'); print((O/'data.js').stat().st_size//1000, 'kB', D['tiles'], 'tiles')
