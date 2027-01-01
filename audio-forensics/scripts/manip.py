"""Editing and sound-effect checks. usage: manip.py match.wav t0 t1 out.json [proxy.mp4]"""
import sys; from common import *; import events as ev, scipy.fft
from scipy.ndimage import median_filter, uniform_filter1d
def loops(x):
    """repeated ambience: correlate 1 s blocks (1.5-12 kHz) with everything else"""
    y = signal.sosfiltfilt(signal.butter(4, [1500, 12000], 'band', fs=SR, output='sos'), x.mean(1)); n = len(y); nf = scipy.fft.next_fast_len(n+SR); Y = np.fft.rfft(y, nf); e = np.sqrt(np.maximum(uniform_filter1d(y**2, SR, origin=-SR//2+1)*SR, 1e-9)); o = []
    for s in range(0, n-SR, 2*SR):
        b = y[s:s+SR]; c = np.fft.irfft(Y*np.conj(np.fft.rfft(b, nf)), nf)[:n-SR]/(np.linalg.norm(b)*e[:n-SR]+1e-9); c[max(0, s-2400):s+2400] = 0; o.append(float(abs(c).max()))
    return o
def duplicates(x):
    t, _ = ev.detect(x); y = signal.sosfiltfilt(signal.butter(4, [800, 12000], 'band', fs=SR, output='sos'), x, axis=0); ix = [int(u*SR) for u in t if 2000 < u*SR < len(y)-4000]; r = {}
    def best(idx):
        S = np.array([y[i-240:i+1200].T.ravel() for i in idx]); S = S/np.linalg.norm(S, axis=1, keepdims=True); A = S.reshape(len(S), 2, -1); F = np.fft.rfft(A, 4096); m = []
        for i in range(len(S)): c = np.fft.irfft((F*np.conj(F[i])).sum(1), 4096); c = np.c_[c[:, -240:], c[:, :241]]; q = np.maximum(c.max(1), 0); q[i] = 0; m.append(q.max())
        return np.array(m)
    b = best(ix); rng = np.random.default_rng(2); z = best(rng.permutation(np.arange(4000, len(y)-4000, max(3000, (len(y)-8000)//(2*len(ix)))))[:len(ix)]); return dict(n=len(ix), max_event_pair=float(b.max()), median_event=float(np.median(b)), max_background_pair=float(z.max()), median_background=float(np.median(z)), exact_copy_expected='> 0.9 after one AAC generation')
def floor_steps(x):
    f, t, Z = stft(x.mean(1), 2048, 2400); D = 10*np.log10(abs(Z)**2+1e-12); o = {}
    for lo, hi in ((200, 1000), (1000, 4000), (4000, 9000), (9000, 15000)):
        b = D[(f >= lo) & (f < hi)].mean(0); q = np.array([np.percentile(b[max(0, i-20):i+1], 15) for i in range(len(b))]); r = np.array([np.percentile(b[i:i+21], 15) for i in range(len(b))]); s = r-q; i = np.argsort(-abs(s)); pk = []
        for j in i:
            if abs(s[j]) < 6 or len(pk) > 7: break
            if all(abs(t[j]-p[0]) > 1 for p in pk): pk.append((round(float(t[j]), 2), round(float(s[j]), 1)))
        o[f'{lo}-{hi}'] = dict(sd=float(s.std()), steps_over_6dB=pk)
    return o
def mdct_grid(x, frames=160):
    """share of near-zero MDCT coefficients per framing offset. A sharp peak marks a past AAC frame grid"""
    N = 1024; w = np.sin(np.pi*(np.arange(2*N)+.5)/(2*N)); n0 = (N/2+.5); k = np.arange(N); c = x[:, 0]; st = (np.linspace(SR, len(c)-SR, frames).astype(int)//N)*N; tw = np.exp(-1j*np.pi*np.arange(2*N)/(2*N)); pt = np.exp(-1j*np.pi/N*n0*(k+.5)); z = []
    for o in range(0, N):
        S = c[(st+o)[:, None]+np.arange(2*N)]*w; X = (np.fft.fft(S*tw, axis=1)[:, :N]*pt).real; X = X[:, 170:600]; z.append((abs(X) < .02*np.median(abs(X), 1, keepdims=True)+1e-12).mean())
    z = np.array(z); i = np.argsort(-z)[:6]; md = np.median(z); s = 1.4826*np.median(abs(z-md)); return dict(top=[(int(j), float(z[j]), float((z[j]-md)/s)) for j in i], median=float(md))
def timer(path, a, b):
    import cv2; c = cv2.VideoCapture(path); f0 = int(a*FPS); c.set(1, f0); p = None; ch = []
    for i in range(f0, int(b*FPS)):
        ok, im = c.read(); g = cv2.cvtColor(im[108:136, 296:420], cv2.COLOR_BGR2GRAY).astype('f4')
        if p is not None: ch.append((i, float(abs(g-p).mean())))
        p = g
    v = np.array([q[1] for q in ch]); i = np.array([q[0] for q in ch]); on = i[v > (np.percentile(v, 99)+np.median(v))/2]; return dict(changes=len(on), phase_mod24=np.bincount(on % 24, minlength=24).tolist())
if __name__ == '__main__':
    a, b = float(sys.argv[2]), float(sys.argv[3]); x = load(sys.argv[1])[int(a*SR):int(b*SR)]; l = loops(x)
    r = dict(loop_max=max(l), loop_median=float(np.median(l)), duplicates=duplicates(x), clipping_share=float((abs(x) > .98).mean()), noise_floor=floor_steps(x), mdct=mdct_grid(x))
    if len(sys.argv) > 5: r['timer'] = timer(sys.argv[5], a, b)
    json.dump(r, open(sys.argv[4], 'w'), indent=1); print(json.dumps(r))
