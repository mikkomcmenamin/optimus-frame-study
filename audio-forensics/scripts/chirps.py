"""Short falling chirps at 4.5-7.5 kHz: find them from sound alone, then ask whether they follow the players.
usage: chirps.py match.wav motion.npz out.json"""
import sys; from common import *; import tests as T
def bank(x):
    """matched filter: linear falling sweeps, 60-120 ms, normalised by local band energy"""
    y = signal.sosfiltfilt(signal.butter(6, [4200, 7800], 'band', fs=SR, output='sos'), x); n = len(y); best = np.zeros(n); arg = np.zeros(n, 'i2'); Q = []
    nf = 2**int(np.ceil(np.log2(n+6000))); Y = np.fft.rfft(y, nf)
    for d in (.06, .09, .12):
        m = int(d*SR); t = np.arange(m)/SR; w = np.hanning(m); e = np.sqrt(np.maximum(np.convolve(y**2, np.ones(m), 'valid'), 1e-9)); e = np.r_[e, np.full(n-len(e), 1e9)]
        for f0 in np.arange(5600, 7601, 200):
            for df in (800, 1200, 1600, 2000, 2400):
                if f0-df < 4300: continue
                for sgn in (-1,): 
                    ph = 2*np.pi*(f0*t+sgn*df*t*t/(2*d)); c = w*np.exp(1j*ph); c /= np.sqrt((abs(c)**2).sum()/2); r = abs(np.fft.irfft(Y*np.conj(np.fft.rfft(c.real, nf)), nf)[:n]+1j*np.fft.irfft(Y*np.conj(np.fft.rfft(c.imag, nf)), nf)[:n])/e; u = r > best; best[u] = r[u]; arg[u] = len(Q); Q.append((d, f0, sgn*df))
    return best, arg, Q
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    x = load(sys.argv[1])[:int(177*SR)]; L = 22*SR; seg = [(s, x[s:s+L+6000].mean(1)) for s in range(0, len(x), L)]; rng = np.random.default_rng(5)
    from ringing import aac
    with ThreadPoolExecutor(5) as p: R = list(p.map(lambda q: bank(q[1]), seg))
    b = np.concatenate([r[0][:L] for r in R])[:len(x)]; a = np.concatenate([r[1][:L] for r in R])[:len(x)]; Q = R[0][2]
    # null: same-band Gaussian noise with the recording's own slow envelope, AAC-coded
    y = x[:L]; h = np.sqrt(np.convolve(signal.sosfiltfilt(signal.butter(4, [4200, 7800], 'band', fs=SR, output='sos'), y.mean(1))**2, np.ones(960)/960, 'same')); nul = max(bank(aac(np.c_[h, h]*rng.standard_normal((len(h), 1)))[:L].mean(1))[0].max() for _ in range(2)); thr = max(.45, nul*1.05)
    pk, _ = signal.find_peaks(b, height=thr, distance=int(.05*SR)); C = [(round(float(i/SR), 3), round(float(b[i]), 2), *[float(v) for v in Q[a[i]]]) for i in pk]; ct = np.array([c[0] for c in C]); print('threshold', thr, 'noise max', nul, 'found', len(C)); print(C[:80])
    d = T.ctx(sys.argv[1], sys.argv[2], 0, 177); V = np.nan_to_num(d['V']); fast = T.smooth(V.max(0), 5); knee = T.smooth(np.maximum(V[1], np.maximum(V[4], np.maximum(V[7], V[10]))), 5); fr = ((ct-.02)*FPS).astype(int); o = dict(threshold=float(thr), noise_max=float(nul), n=len(C), chirps=C)
    for nm, s in (('fastest joint', fast), ('fastest knee', knee)):
        z = s[fr].mean(); nl = np.array([s[(fr+k) % d['n']].mean() for k in rng.integers(72, d['n']-72, 5000)]); o[nm] = dict(at_chirps=float(z), elsewhere=float(nl.mean()), p_two_sided=float((1+(abs(nl-nl.mean()) >= abs(z-nl.mean())).sum())/5001))
    dt = np.diff(ct); o['gaps within trains (s)'] = [round(float(q), 3) for q in dt if q < .4]
    # stereo side of each chirp against the players
    f0 = signal.sosfiltfilt(signal.butter(6, [4200, 7800], 'band', fs=SR, output='sos'), x, axis=0); il = np.array([10*np.log10((f0[int(t*SR):int((t+.08)*SR), 0]**2).sum()/(f0[int(t*SR):int((t+.08)*SR), 1]**2).sum()) for t in ct]); o['ild_db'] = [round(float(v), 1) for v in il]; h = np.nanmax(np.nan_to_num(d['ht']), 0)[fr]; o['player height at chirps'] = [int(v) for v in h]
    json.dump(o, open(sys.argv[3], 'w'), indent=1); print({k: v for k, v in o.items() if k != 'chirps'})
