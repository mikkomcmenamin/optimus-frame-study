"""Impact character: this match against ordinary football clips. Same detector, same features. Descriptive only.
usage: human_football.py match.wav out.json label=clip.wav ..."""
import sys, pandas as pd; from common import *; import events as ev
def one(x):
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x+1e-6*np.random.default_rng(0).standard_normal(x.shape); t, z = ev.detect(x); d = pd.DataFrame([r for r in ev.features(x, t)[0] if r]); d = d[d.snr_db > 8]; n = len(x)/SR; q = lambda c: [round(float(v), 2) for v in d[c].quantile([.25, .5, .75])] if len(d) else None
    f, P = signal.welch(x.mean(1), SR, nperseg=8192, average='median'); top = f[np.flatnonzero(10*np.log10(P) > 10*np.log10(P[(f > 300) & (f < 2000)].max())-60)[-1]]
    return dict(seconds=round(n, 1), impacts=len(d), impacts_per_s=round(len(d)/n, 2), over_15dB_per_s=round(float((d.snr_db > 15).sum()/n), 2), centroid_hz=q('centroid'), rolloff85_hz=q('rolloff85'), t20_ms=q('t20_ms'), attack_ms=q('attack_ms'), rise_5_to_9kHz_db=q('b3'), times=[round(float(v), 2) for v in d.t], usable_bandwidth_hz=round(float(top)))
if __name__ == '__main__':
    o = {'this match': one(load(sys.argv[1])[int(.1*SR):int(175*SR)])}
    for a in sys.argv[3:]: k, p = a.split('=', 1); o[k] = one(load(p))
    json.dump(o, open(sys.argv[2], 'w'), indent=1); [print(k, {a: b for a, b in v.items() if a != 'times' or len(b) < 60}) for k, v in o.items()]
