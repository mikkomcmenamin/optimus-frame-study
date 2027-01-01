"""Ringing and recurring-resonance tests with empirical nulls.
Synthetic impacts are placed in this recording's own background and passed through AAC-LC 128 kb/s, like the match.
usage: ringing.py match.wav events.csv t0 t1 out.json"""
import sys, subprocess, tempfile, os, pandas as pd
from common import *
from scipy.ndimage import uniform_filter1d
NF = 8192; F = np.fft.rfftfreq(NF, 1/SR); K = (F > 500) & (F < 14000); FK = F[K]
def aac(x):
    with tempfile.TemporaryDirectory() as d:
        sf.write(d+'/a.wav', x, SR, subtype='FLOAT'); subprocess.check_call(['ffmpeg', '-v', 'error', '-i', d+'/a.wav', '-c:a', 'aac', '-b:a', '128k', d+'/a.m4a'])
        subprocess.check_call(['ffmpeg', '-v', 'error', '-i', d+'/a.m4a', '-c:a', 'pcm_f32le', d+'/b.wav']); return sf.read(d+'/b.wav', always_2d=True)[0]
def peakiness(m, idx):
    """event spectrum (0-45 ms after peak) minus the preceding background, dB over its own 800 Hz smooth"""
    w = np.hanning(4320)[2160:]; w0 = np.hanning(2160); out = []
    for i in idx:
        S = abs(np.fft.rfft(m[i:i+2160]*w, NF))**2; B = (abs(np.fft.rfft(m[i-2880:i-720]*w0, NF))**2+abs(np.fft.rfft(m[i-5040:i-2880]*w0, NF))**2)/2
        P = np.maximum(S-B, 0)[K]; sm = uniform_filter1d(P, 137)+1e-14; out.append(P/sm)
    return np.array(out)
def single(P): return 10*np.log10(np.sort(P, 1)[:, -1]+1e-9)                    # strongest narrow line in one event
def recurring(P, rng, n=400):
    """max over frequency of mean capped peakiness; null rolls each event by up to +/- 400 Hz"""
    Q = uniform_filter1d(np.minimum(P, 6), 7, axis=1); s = Q.mean(0); nul = np.zeros(n)
    for j in range(n):
        r = rng.integers(-68, 69, len(Q)); nul[j] = np.mean([np.roll(q, v) for q, v in zip(Q, r)], 0).max()
    return s, nul
def bursts(bgm, idx, snr_db, tau, rng, kind):
    """insert one synthetic impact per idx. kind: 'noise' or a list of (Hz, Q) modes shared by all impacts"""
    y = bgm.copy(); L = 3600; tt = np.arange(L)/SR; b, a = signal.butter(2, [700, 4000], 'band', fs=SR)
    for i, s, tu in zip(idx, snr_db, tau):
        n = signal.lfilter(b, a, rng.standard_normal(L))*np.exp(-tt/tu); n /= np.sqrt((n[:240]**2).mean())
        if kind != 'noise':
            g = sum(np.sin(2*np.pi*f*tt+rng.uniform(0, 6.28))*np.exp(-np.pi*f/q*tt) for f, q in kind); g /= np.sqrt((g[:240]**2).mean()); n = .5*n+.87*g   # half the amplitude is ringing
        y[i:i+L] += (n*np.sqrt((bgm[i-3840:i-480]**2).mean())*10**(s/20))[:, None]
    return y
if __name__ == '__main__':
    a, b = float(sys.argv[3]), float(sys.argv[4]); x = load(sys.argv[1])[int(a*SR):int(b*SR)]; d = pd.read_csv(sys.argv[2]); d = d[(d.snr_db > 8) & (d.t > a+.3) & (d.t < b-.3)]
    hp = signal.sosfiltfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), x, axis=0); rng = np.random.default_rng(11); allt = pd.read_csv(sys.argv[2]).t.values
    bg = [u for u in rng.uniform(a+.5, b-.5, 6000) if abs(allt-u).min() > .13]; u = []
    for v in bg:
        if not u or min(abs(np.array(u)-v)) > .13: u.append(v)
    bi = ((np.array(u[:160])-a)*SR).astype(int); pick = rng.integers(0, len(d), len(bi)); snr = d.snr_db.values[pick]; tau = np.clip(d.t20_ms.values[pick]/2303*1, .002, .02)
    modes = [(1710, 40), (2930, 40), (4630, 40)]
    sets = {'match events': hp[:, :].mean(1), 'background only': hp.mean(1), 'noise bursts': aac(bursts(hp, bi, snr, tau, rng, 'noise')).mean(1), 'shared ringing modes Q40': aac(bursts(hp, bi, snr, tau, rng, modes)).mean(1)}
    ei = ((d.t.values-a)*SR).astype(int); R = {}; spec = {}
    for nm, m in sets.items():
        P = peakiness(m, ei if nm == 'match events' else bi); R[nm] = single(P); s, nul = recurring(P, rng); spec[nm] = s
        thr = np.percentile(nul, 95); pk, _ = signal.find_peaks(s, height=thr, distance=12); R[nm+'|rec'] = dict(n=len(P), max=float(s.max()), at_hz=float(FK[s.argmax()]), null95=float(thr), p=float((1+(nul >= s.max()).sum())/(len(nul)+1)), lines=[(round(float(FK[i])), round(float(s[i]), 2)) for i in pk])
    thr = np.percentile(R['noise bursts'], 95); out = {nm: dict(median_line_db=float(np.median(R[nm])), share_above_noise95=float((R[nm] > thr).mean()), recurring=R[nm+'|rec']) for nm in sets}
    json.dump(out, open(sys.argv[5], 'w'), indent=1); np.savez_compressed(sys.argv[5][:-5]+'.npz', f=FK, **{k.replace(' ', '_'): v for k, v in spec.items()})
    for k, v in out.items(): print(k, '| line', round(v['median_line_db'], 1), 'dB | above noise 95%:', round(v['share_above_noise95'], 2), '| recurring p', round(v['recurring']['p'], 4), v['recurring']['lines'][:10])
