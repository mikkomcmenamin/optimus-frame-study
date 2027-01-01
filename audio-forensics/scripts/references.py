"""Same measurements on one recording at a time. usage: references.py in.wav t0 t1 label out.json"""
import sys, pandas as pd; from common import *; import events as ev, glides as G
from scipy.ndimage import median_filter
if __name__ == '__main__':
    x = load(sys.argv[1]); a, b = float(sys.argv[2]), min(float(sys.argv[3]), len(x)/SR); x = x[int(a*SR):int(b*SR)]; x = x+1e-6*np.random.default_rng(0).standard_normal(x.shape); t, z = ev.detect(x); rows, _ = ev.features(x, t); d = pd.DataFrame([r for r in rows if r]); d = d[d.snr_db > 8] if len(d) else d
    f, tt, B, A = G.score(x); thr = G.score(G.surrogate(x, np.random.default_rng(1)))[2].max(); P = [p for p in G.peaks(f, tt, B, A, float(thr)) if p[1] < 9000]; gl = [p for p in P if abs(p[2]) >= 2000]
    F, S = signal.welch(x.mean(1), SR, nperseg=16384, average='median'); D = 10*np.log10(S+1e-20); W = D-median_filter(D, 151); pk, _ = signal.find_peaks(W, height=6); pk = [i for i in pk if 150 < F[i] < 9000]
    o = dict(label=sys.argv[4], seconds=b-a, impacts_per_s=len(d)/(b-a), centroid_hz=d.centroid.quantile([.25, .5, .75]).tolist() if len(d) else None, t20_ms=d.t20_ms.quantile([.25, .5, .75]).tolist() if len(d) else None, attack_ms=float(d.attack_ms.median()) if len(d) else None, tonal_threshold_db=float(thr), steady_lines_per_min=60*(len(P)-len(gl))/(b-a), gliding_lines_per_min=60*len(gl)/(b-a), strongest_glides=gl[:8], persistent_lines=[(round(float(F[i])), round(float(W[i]), 1)) for i in sorted(pk, key=lambda i: -W[i])[:10]])
    json.dump(o, open(sys.argv[5], 'w'), indent=1); print(json.dumps({k: (np.round(v, 2).tolist() if isinstance(v, list) and v and not isinstance(v[0], tuple) else v) for k, v in o.items()}))
