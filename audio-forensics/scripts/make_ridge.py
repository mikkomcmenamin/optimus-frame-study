"""usage: make_ridge.py match.wav t0 t1 out.npz. Tone pair track with level, inter-channel level and phase. Ratio frozen at 1.0429 (from D)."""
import sys; from ridge import *
a, b = float(sys.argv[2]), float(sys.argv[3]); x = load(sys.argv[1])[int(a*SR):int(b*SR)]; r = 1.0429
t, f, la, lb = track(x, r); F, _, L = stft(x[:, 0], N1, HOP); _, _, Q = stft(x[:, 1], N1, HOP); i = np.arange(len(t)); X = pl = pr = 0
for q in (1, r):
    k = np.rint(f*q/F[1]).astype(int)
    for o in (-1, 0, 1): pl = pl+abs(L[k+o, i])**2; pr = pr+abs(Q[k+o, i])**2; X = X+L[k+o, i]*np.conj(Q[k+o, i])
np.savez(sys.argv[4], t=t, f=f, a=la, b=lb, ild=10*np.log10(pl/pr), phase=np.angle(X)); print(len(t), 'share of frames with both lines > 7 dB', ((la > 7) & (lb > 7)).mean().round(3))
