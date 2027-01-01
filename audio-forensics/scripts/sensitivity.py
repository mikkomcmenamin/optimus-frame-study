"""Positive controls: what would the tests have caught? Synthetic sources follow the measured motion and are added to the real audio
after the same AAC coding. Levels are SNR relative to the local background, measured in a 1/3-octave band around each tone.
usage: sensitivity.py match.wav motion.npz t0 t1 kind level_db seed out.json"""
import sys; from common import *; import tests as T, events as ev; from ringing import aac
import os; ROT = os.environ.get('ROT') == '1'      # rotate motion against audio first, so the base recording holds no real effect
def motor(d, j, k, rng, err=True, harmonics=(1, 2, 3)):
    """tone at k x |joint speed| with realistic pose error: +/-1 frame jitter in time, 15% slow scale error from projection"""
    n = d['n']; v = np.nan_to_num(d['V'][j]); u = np.arange(int(n/FPS*SR))/SR
    if err: v = np.roll(v, rng.integers(-1, 2))*np.interp(np.arange(n), np.arange(0, n+24, 24), 1+.15*rng.standard_normal(len(np.arange(0, n+24, 24))))
    w = np.interp(u, np.arange(n)/FPS+d['off'], v); f = k*w; ph = 2*np.pi*np.cumsum(f)/SR; y = sum(np.where((h*f > 150) & (h*f < 15000), np.sin(h*ph+rng.uniform(0, 6)), 0)/h for h in harmonics); return y*np.clip(w/3, 0, 1), f
def add(d, y, f, level):
    x = d['x'].copy(); m = x[:len(y)]; fc = np.median(f[f > 200]); lo, hi = max(fc/1.12, 100), min(fc*1.12, 15000); s = signal.butter(4, [lo, hi], 'band', fs=SR, output='sos'); b = np.sqrt(np.median(signal.sosfiltfilt(s, m.mean(1))**2)*2.2); a = np.sqrt((y[abs(y) > 1e-6]**2).mean()) if (abs(y) > 1e-6).any() else 1
    m = m+(y/a*b*10**(level/20))[:, None]; z = aac(m); x[:len(m)] = z[:len(m)] if len(z) >= len(m) else np.pad(z, ((0, len(m)-len(z)), (0, 0))); return dict(d, x=x)
def clicks(d, fr, lev, rng):
    """short band-limited impacts at the given frames plus 5-45 ms of travel time; level = first 5 ms against local background"""
    L = 2400; tt = np.arange(L)/SR; x = d['x'].copy(); bb, aa = signal.butter(2, [700, 4000], 'band', fs=SR)
    for q in fr:
        i = int((q/FPS+d['off']+rng.uniform(.005, .045))*SR)
        if i < 4800 or i+L > len(x): continue
        n = signal.lfilter(bb, aa, rng.standard_normal(L))*np.exp(-tt/.004); n /= np.sqrt((n[:240]**2).mean()); x[i:i+L] += (n*np.sqrt((x[i-3840:i-480].mean(1)**2).mean())*10**(lev/20))[:, None]
    z = aac(x); z = np.pad(z, ((0, max(0, len(x)-len(z))), (0, 0)))[:len(x)]; e = dict(d, x=z); t, zz = ev.onset(z); e['t'], e['z'] = t, np.clip(zz, 0, 15); return e
def job(q):
    import warnings; warnings.filterwarnings('ignore'); wav, mot, a, b, kind, lev, frac, seed = q; rng = np.random.default_rng(seed); d = T.ctx(wav, mot, a, b, ROT and rng.uniform(15, 160)); o = dict(kind=kind, level=lev, frac=frac, seed=seed)
    if kind == 'motor':
        ok = np.flatnonzero(np.isfinite(d['V']).mean(1) > .5); j = int(rng.choice(ok)); k = float(np.exp(rng.uniform(np.log(60), np.log(1500)))); y, f = motor(d, j, k, rng); r, _ = T.c3(add(d, y, f, lev), rng, 100); m = np.log(r['k_hz_per_rad_s']/k); o.update(joint=d['names'][j], k=k, p=r['p'], hit=bool(r['p'] <= .05 and min(abs(m), abs(m-np.log(2)), abs(m-np.log(3))) < .15), right_joint=r['joint'] == d['names'][j])
    elif kind == 'contact':
        c = d['con'][:, 0]; true = c[(rng.random(len(c)) < .8*frac)]; fr = true-rng.choice(T.LABEL_ERR, len(true)); r = T.evoked(c, clicks(d, fr, lev, rng), rng, 800); o.update(p=r['p'], effect=r['effect'], hit=r['p'] <= .05)
    else:
        v = np.nanmax(np.nan_to_num(d['V']), 0); p, _ = signal.find_peaks(v, distance=5, height=np.nanpercentile(v, 50)); fr = p[rng.random(len(p)) < frac]+rng.uniform(-1, 1); r = T.c2(clicks(d, fr, lev, rng), rng)['all']; o.update(p=r['p'], effect=r['rho'], hit=r['p'] <= .05)
    return o
if __name__ == '__main__':
    from multiprocessing import get_context; import itertools, pandas as pd; import events as ev
    wav, mot, a, b, out = sys.argv[1:6]; n = int(sys.argv[6]); J = []
    LOW = len(sys.argv) > 7                                     # second ladder: weaker clicks, louder motor
    for lev in ((9, 15) if LOW else (-15, -9, -3, 3)): J += [(wav, mot, float(a), float(b), 'motor', lev, 1., s) for s in range(n)]
    for lev, fr in itertools.product((2, 5, 8) if LOW else (8, 14, 20), (.1, .25) if LOW else (.5, 1.)): J += [(wav, mot, float(a), float(b), k, lev, fr, 100+s) for s in range(n) for k in ('contact', 'swing')]
    if ROT:
        J = [(wav, mot, float(a), float(b), 'motor', lev, 1., s) for lev in (-9, -3, 3, 9, 15) for s in range(n)]+[(wav, mot, float(a), float(b), k, 8, 0., 100+s) for s in range(2*n) for k in ('contact', 'swing')]
        J += [(wav, mot, float(a), float(b), k, lev, fr, 100+s) for lev in (2, 8, 14) for fr in (.25, .5, 1.) for s in range(n) for k in ('contact', 'swing')]
    with get_context('spawn').Pool(8) as p: R = p.map(job, J, chunksize=2)
    D = pd.DataFrame(R); D.to_csv(out, index=False); print(D.groupby(['kind', 'level', 'frac']).hit.agg(['mean', 'size']).to_string())
