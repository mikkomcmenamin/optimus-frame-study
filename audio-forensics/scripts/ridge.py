"""Track the coupled tone pair f and r*f with a Viterbi search. Audio only."""
from common import *
N1, HOP = 8192, 1200                                   # 171 ms window, 25 ms hop
def salience(x):
    P = 0
    for c in range(x.shape[1]):
        f, t, Z = stft(x[:, c], N1, HOP); k = (f > 5300) & (f < 7600); P = P+abs(Z[k])**2
    return f[k], t, whiten(P, 121, 41)
def pair(f, W, r):
    """mean whitened level at f and r*f, f on the grid below the lower line"""
    g = np.arange(6000, 6500, 2.); I = lambda q: np.array([np.interp(q, f, W[:, i]) for i in range(W.shape[1])]).T
    a, b = I(g), I(g*r); return g, a, b
def viterbi(E, maxstep):
    n, T = E.shape; cost = E[:, 0].copy(); back = np.zeros((n, T), int); pen = np.arange(-maxstep, maxstep+1)
    for i in range(1, T):
        C = np.full((len(pen), n), -1e9)
        for j, d in enumerate(pen):
            s = np.arange(n)-d; ok = (s >= 0) & (s < n); C[j, ok] = cost[s[ok]]-0.15*abs(d)
        b = C.argmax(0); cost = C.max(0)+E[:, i]; back[:, i] = np.arange(n)-pen[b]
    p = np.zeros(T, int); p[-1] = cost.argmax()
    for i in range(T-1, 0, -1): p[i-1] = back[p[i], i]
    return p
def track(x, r):
    f, t, W = salience(x); g, a, b = pair(f, np.clip(W, -3, 20), r); S = (a+b)/2
    p = viterbi(S, 8); i = np.arange(len(t)); return t, g[p], a[p, i], b[p, i]
