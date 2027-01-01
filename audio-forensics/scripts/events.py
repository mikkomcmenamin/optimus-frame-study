"""Transient inventory and ringing test. Audio only.
usage: events.py match.wav t0 t1 out_prefix"""
import sys
from common import *
from scipy.ndimage import median_filter, uniform_filter1d
N, HOP = 512, 96                                        # 10.7 ms window, 2 ms hop
BANDS = [(150, 600), (600, 2000), (2000, 5000), (5000, 9000), (9000, 15000)]
def onset(x):
    """Robust z of positive log-spectral flux, averaged over channels and 300 Hz - 15 kHz."""
    O = 0
    for c in range(x.shape[1]):
        f, t, Z = stft(x[:, c], N, HOP); k = (f >= 300) & (f < 15000)
        D = np.log10(abs(Z[k])**2+1e-10); O = O+np.maximum(D[:, 3:]-D[:, :-3], 0).mean(0)
    o = np.r_[np.zeros(3), O/x.shape[1]]; n = int(2.0*SR/HOP)|1
    med = median_filter(o, n); mad = median_filter(abs(o-med), n)*1.4826+1e-9
    return t-1.5*HOP/SR, (o-med)/mad
def detect(x, thr=5.0, gap=.06):
    t, z = onset(x); p, _ = signal.find_peaks(z, height=thr, distance=int(gap*SR/HOP)); return t[p], z[p]
def ring_stat(seg, pre, rng, ns=60):
    """Largest narrow spectral peak in the 4-54 ms tail against noise bursts with the same smooth spectrum and envelope."""
    n = len(seg); nf = 8192; f = np.fft.rfftfreq(nf, 1/SR); k = (f > 400) & (f < 14500)
    env = np.sqrt(uniform_filter1d(seg**2, 192)+1e-16); w = signal.windows.tukey(n, .2)
    def peaky(y):
        P = np.log10(abs(np.fft.rfft(y*w, nf, axis=-1))**2+1e-14)[..., k]
        sm = np.log10(uniform_filter1d(10**P, 171, axis=-1)+1e-14); return 10*(P-sm)          # 1 kHz smoothing
    A = peaky(seg); sm = np.sqrt(uniform_filter1d(abs(np.fft.rfft(seg*w, nf))**2, 171)+1e-16)
    Y = np.fft.rfft(rng.standard_normal((ns, n)), nf, axis=-1)*sm; y = np.fft.irfft(Y, nf, axis=-1)[:, :n]
    y = y/np.sqrt(uniform_filter1d(y**2, 192, axis=-1)+1e-16)*env; B = peaky(y)
    i = A.argmax(); return A.max(), (B.max(1) >= A.max()).mean(), f[k][i], A
def features(x, times, seed=1):
    rng = np.random.default_rng(seed); m = x.mean(1); rows = []; SP = []
    sos = [signal.butter(4, b, 'band', fs=SR, output='sos') for b in BANDS]; sub = [signal.sosfiltfilt(s, x, axis=0) for s in sos]
    hp = signal.sosfiltfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), x, axis=0); hm = hp.mean(1)
    for t in times:
        i = int(t*SR); a, b = i-int(.005*SR), i+int(.12*SR)
        if a < int(.1*SR) or b+10 > len(m): rows.append({}); SP.append(None); continue
        e = np.sqrt(uniform_filter1d((hp[a:b]**2).mean(1), 48)); bg = np.sqrt((hp[a-int(.08*SR):a-int(.01*SR)]**2).mean()); j = e[:int(.045*SR)].argmax(); pk = e[j]
        up = np.flatnonzero(e[:j+1] < bg+.1*(pk-bg)); hi = np.flatnonzero(e[:j+1] >= bg+.9*(pk-bg)); att = (hi[0]-(up[-1] if len(up) else 0))/SR*1e3 if pk > 1.12*bg and len(hi) else np.nan
        tail = 20*np.log10(uniform_filter1d(e[j:], 96)+1e-9); floor = 20*np.log10(bg+1e-9); q = np.flatnonzero(tail < max(tail[0]-20, floor+2)); q = q[0] if len(q) else len(tail)-1
        dec = -np.polyfit(np.arange(q+1)/SR, tail[:q+1], 1)[0] if q > 48 else np.nan; i0 = a+j
        S = abs(np.fft.rfft(hm[i0-96:i0+864]*np.hanning(960), 4096))**2; B = abs(np.fft.rfft(hm[i0-96-1920:i0-96-960]*np.hanning(960), 4096))**2; f = np.fft.rfftfreq(4096, 1/SR); k = (f > 300) & (f < 15000)
        P = np.maximum(S[k]-B[k], 1e-14); fk = f[k]; p = P/P.sum(); cen = (fk*p).sum(); c = np.cumsum(p)
        seg = hm[i0+192:i0+192+2400]; rs, rp, rf, A = ring_stat(seg, None, rng); SP.append(A)
        lev = [10*np.log10((s[i0-48:i0+960]**2).mean()+1e-14) for s in sub]; lv0 = [10*np.log10((s[a-3840:a-480]**2).mean()+1e-14) for s in sub]
        l, r = hp[i0-96:i0+480].T; C = np.fft.irfft((lambda X: X/abs(X).clip(1e-9))(np.fft.rfft(l, 2048)*np.conj(np.fft.rfft(r, 2048))), 2048*8); C = np.r_[C[-400:], C[:401]]
        rows.append(dict(t=round(i0/SR, 4), peak_db=20*np.log10(pk), snr_db=20*np.log10(pk/bg), attack_ms=att, decay_db_s=dec, t20_ms=q/SR*1e3, centroid=cen, bandwidth=np.sqrt((((fk-cen)**2)*p).sum()),
            flatness=np.exp(np.log(P).mean())/P.mean(), rolloff85=fk[np.searchsorted(c, .85)], ring_db=rs, ring_p=rp, ring_hz=rf, ild_db=10*np.log10((l**2).mean()/(r**2).mean()), itd_us=(C.argmax()-400)/(8*SR)*1e6, gcc_peak=C.max(),
            **{f'b{n}': v-u for n, (v, u) in enumerate(zip(lev, lv0))}))
    return rows, SP
if __name__ == '__main__':
    import pandas as pd
    x = load(sys.argv[1]); a, b = float(sys.argv[2]), float(sys.argv[3]); y = x[int(a*SR):int(b*SR)]
    t, z = detect(y); rows, SP = features(y, t); keep = [i for i, r in enumerate(rows) if r]
    d = pd.DataFrame([dict(rows[i], onset_z=z[i]) for i in keep]); d['t'] += a; d.to_csv(sys.argv[4]+'.csv', index=False, float_format='%.5g'); np.savez_compressed(sys.argv[4]+'_ring.npz', A=np.array([SP[i] for i in keep], 'f4'), t=d['t'].values)
    print(len(d), 'events'); print(d.describe().T[['mean', '25%', '50%', '75%']].round(2)); print('ring p<.02:', (d.ring_p < .02).mean().round(3), ' expected about .02')
