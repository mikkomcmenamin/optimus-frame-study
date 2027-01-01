"""Exploratory: voiced human sounds (shouts, calls, speech, grunts) and how loud one must be to be caught.
A voice is a stack of evenly spaced harmonics. Score = level on the harmonics of a pitch minus level halfway between them, 300-3600 Hz,
along a pitch that may glide, over 0.2 s. The same score with its sign flipped (peaks halfway between) is the noise reference, so no voice-free audio is needed.
usage: voice.py match.wav voicesdir out.json label=clip.wav ..."""
import sys, glob; from common import *; from ringing import aac
F0 = 85*2**(np.arange(140)/48); HOP = 960                                     # 85 to 632 Hz, quarter-semitone steps
def rd(p): y, sr = sf.read(p, always_2d=True); y = y.mean(1); return signal.resample_poly(y, SR, sr) if sr != SR else y
def score(y):
    f, t, Z = signal.stft(y, SR, nperseg=4096, noverlap=4096-HOP, nfft=8192, boundary=None); L = 10*np.log10(abs(Z[:800])**2+1e-14); df = f[1]
    from scipy.ndimage import median_filter; L = np.clip(L-median_filter(L, (61, 1), mode='nearest'), -6, 15); C = np.empty((len(F0), L.shape[1]))
    for i, p in enumerate(F0):
        h = np.arange(np.ceil(300/p), np.floor(3600/p)+1)[:10]; at = lambda q: L[np.round(q*p/df).astype(int)].mean(0); C[i] = at(h)-.5*(at(h-.5)+at(h+.5))
    def best(C):
        out = np.full(C.shape[1], -99.)
        for s in (-2, -1, 0, 1, 2):                                            # pitch glide, steps per frame
            G = np.zeros_like(C); n = 10
            for k in range(n): G += np.roll(np.roll(C, -s*(k-n//2), 0), -(k-n//2), 1)/n
            m = 2*n//2+2; out = np.maximum(out, G[m:-m].max(0))
        out[:10] = out[-10:] = -99; return out
    return best(C), best(-C), t
def spans(z, t, thr):
    i = np.flatnonzero(z > thr); g = np.split(i, np.flatnonzero(np.diff(i) > 15)+1) if len(i) else []; return [(round(float(t[a[0]]), 2), round(float(t[a[-1]]), 2), round(float(z[a].max()), 1)) for a in g]
if __name__ == '__main__':
    x = load(sys.argv[1])[:int(175*SR)]; z, nz, t = score(x.mean(1)); thr = float(nz.max()); o = dict(threshold_db=thr, match=spans(z, t, thr)); o['match_per_min'] = len(o['match'])/175*60
    bp = signal.butter(4, [300, 3600], 'band', fs=SR, output='sos'); xb = signal.sosfiltfilt(bp, x.mean(1)); V = []
    for p in sorted(glob.glob(sys.argv[2]+'/*.aiff')):
        y = rd(p); e = np.convolve(y**2, np.ones(480)/480, 'same'); i = np.flatnonzero(e > e.max()*1e-3); V.append(y[i[0]:i[-1]][:int(.9*SR)])
    base = z > thr; o['power'] = []
    for lev in (-6, -3, 0, 3, 6, 9, 15):
        y = x.copy(); at = np.arange(1.5, 172, 2.5); hit = []
        for j, a in enumerate(at):
            u = V[j % len(V)]; i = int(a*SR); ub = signal.sosfiltfilt(bp, u); y[i:i+len(u)] += (u/np.sqrt((ub**2).mean())*np.sqrt((xb[i:i+len(u)]**2).mean())*10**(lev/20))[:, None]
        w = score(aac(y).mean(1))[0]; n = min(len(w), len(z))
        for j, a in enumerate(at):
            s = slice(int(a*50)-5, int((a+len(V[j % len(V)])/SR)*50)+5)
            if not base[s].any(): hit.append(bool((w[:n][s] > thr).any()))
        o['power'].append(dict(level_db=lev, detected=round(float(np.mean(hit)), 2), n=len(hit)))
    for a in sys.argv[4:]:
        k, p = a.split('=', 1); q, nq, tq = score(rd(p)); th = max(thr, float(nq.max())); s = spans(q, tq, th); o[k] = dict(threshold_db=th, per_min=round(len(s)/tq[-1]*60, 1), spans=s)
    json.dump(o, open(sys.argv[3], 'w'), indent=1); print(json.dumps(o))
