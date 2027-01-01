"""Breathing detectability. Templates and planted breaths always come from different recordings. usage: breath.py match.wav refsdir out.json"""
import sys, glob, pandas as pd; from common import *; from ringing import aac
def rd(p): y, sr = sf.read(p, always_2d=True); y = y.mean(1); return signal.resample_poly(y, SR, sr) if sr != SR else y
MEL = 700*(10**(np.linspace(np.log10(1+300/700), np.log10(1+11000/700), 26))-1)
def mel(y):
    f, t, Z = stft(y, 2048, 960); P = abs(Z)**2; B = np.array([10*np.log10(P[(f >= a) & (f < b)].mean(0)+1e-13) for a, b in zip(MEL[:-1], MEL[1:])]); k = 101; from scipy.ndimage import median_filter; return B-median_filter(B, (1, k), mode='nearest')
def units(y, k=5):
    """loudest separated 0.6 s breath units"""
    e = np.convolve(y**2, np.ones(4800)/4800, 'same'); p, _ = signal.find_peaks(e, distance=int(.8*SR)); p = p[np.argsort(-e[p])][:k]; return [y[i-int(.3*SR):i+int(.3*SR)] for i in p if i > .35*SR and i+.35*SR < len(y)]
def score(Y, Ts):
    """best normalised mel-template match per 50 Hz column"""
    best = np.full(Y.shape[1], -1.)
    for Q in Ts:
        L = Q.shape[1]; q = (Q-Q.mean())/np.linalg.norm(Q-Q.mean()); W = np.lib.stride_tricks.sliding_window_view(Y, L, axis=1).transpose(1, 0, 2); m = W.mean((1, 2), keepdims=True); c = ((W-m)*q).sum((1, 2))/np.sqrt(((W-m)**2).sum((1, 2))+1e-9); best[:len(c)] = np.maximum(best[:len(c)], c)
    return best
if __name__ == '__main__':
    x = load(sys.argv[1])[:int(175*SR)]; d = sys.argv[2]; rng = np.random.default_rng(1); S = {k: units(rd(f'{d}/w_c_{k}.wav'), 6) for k in ('Heavy_breathing_2', 'Heavy_breathing_3', 'Breathing_man')}; m = pd.read_csv(d+'/esc50.csv'); E = [u for f in m[m.category == 'breathing'].filename[::3] for u in units(rd(f'{d}/esc/{f}'), 1)]
    pad = lambda u: np.r_[np.zeros(SR), u, np.zeros(SR)]; tm = lambda u: mel(pad(u)+1e-5*rng.standard_normal(len(u)+2*SR))[:, 48:78]
    Ts = [tm(u) for k in ('Heavy_breathing_2', 'Breathing_man') for u in S[k][:3]]+[tm(u) for u in E[::2]]; held = S['Heavy_breathing_3']+E[1::2]; Y = mel(x.mean(1)); real = score(Y, Ts); pk, _ = signal.find_peaks(real, distance=30); blocks = [real[i:i+50].max() for i in range(0, len(real)-50, 50)]; thr = np.percentile(blocks, 95); out = dict(templates=len(Ts), held_out=len(held), real_block_95=float(thr), real_max=float(max(blocks)), real_max_at_s=float(real.argmax()*.02))
    bp = signal.butter(4, [800, 8000], 'band', fs=SR, output='sos'); xb = signal.sosfiltfilt(bp, x.mean(1)); rows = []
    for lev in (-12, -6, -3, 0, 3, 6, 9):
        y = x.copy(); at = np.arange(2, 172, 2.0); H = 0
        for j, t in enumerate(at):
            u = held[j % len(held)]*np.hanning(int(.6*SR))[:len(held[j % len(held)])]; ub = signal.sosfiltfilt(bp, u); i = int((t+.5)*SR); bg = np.sqrt((xb[i:i+len(u)]**2).mean()); y[i:i+len(u)] += (u/np.sqrt((ub**2).mean())*bg*10**(lev/20))[:, None]
        z = score(mel(aac(y).mean(1)), Ts); hit = [z[int((t+.5)*50)-8:int((t+.5)*50)+12].max() > thr for t in at]; rows.append(dict(level_db=lev, detected=float(np.mean(hit))))
    out['power'] = rows; q = [np.sqrt((xb[int(t*SR):int((t+.6)*SR)]**2).mean()) for t in np.arange(0, 174, .6)]; out['background_db_percentiles_5_50_95'] = (20*np.log10(np.percentile(q, [5, 50, 95]))).tolist(); json.dump(out, open(sys.argv[3], 'w'), indent=1); print(json.dumps(out))
