"""Search for any narrowband line, steady or gliding, without using motion.
usage: glides.py match.wav t0 t1 out_prefix"""
import sys; from common import *; from ringing import aac
from scipy.ndimage import uniform_filter, maximum_filter
SL = np.array([0, 1, 2, 4, 7, 12, 20, 32, 50, -1, -2, -4, -7, -12, -20, -32, -50])*1e3    # Hz per s
def score(x, n=2048, hop=480, half=7):
    P = 0
    for c in range(2): f, t, Z = stft(x[:, c], n, hop); P = P+abs(Z)**2
    k = f < 15000; f = f[k]; W = np.clip(whiten(P[k], 61, 31), -6, 14).astype('f4'); best = np.full(W.shape, -99, 'f4'); arg = np.zeros(W.shape, 'i1'); df, dt = f[1], hop/SR
    for i, s in enumerate(SL):
        A = np.zeros_like(W)
        for m in range(-half, half+1): A += np.roll(W, (-int(round(s*m*dt/df)), -m), (0, 1))
        A /= 2*half+1; u = A > best; best[u] = A[u]; arg[u] = i
    best[:20] = best[-20:] = -99; best[:, :10] = best[:, -10:] = -99; return f, t, best, arg
def surrogate(x, rng):
    Y = []
    for c in range(2): f, t, Z = signal.stft(x[:, c], SR, 'hann', 1024, 768); A = np.sqrt(np.maximum(uniform_filter(abs(Z)**2, (15, 5)), 0)); _, y = signal.istft(A*(rng.standard_normal(Z.shape)+1j*rng.standard_normal(Z.shape))/np.sqrt(2), SR, 'hann', 1024, 768); Y.append(y[:len(x)])
    return aac(np.array(Y).T)
def peaks(f, t, B, A, thr):
    q = (B == maximum_filter(B, (41, 31))) & (B > thr); i, j = np.nonzero(q); o = np.argsort(-B[i, j]); return [(round(float(t[j[u]]), 3), round(float(f[i[u]])), float(SL[A[i[u], j[u]]]), round(float(B[i[u], j[u]]), 2)) for u in o]
def _job(q):
    x, seed = q; return score(x if seed is None else surrogate(x, np.random.default_rng(seed)))
if __name__ == '__main__':
    from multiprocessing import get_context
    a, b = float(sys.argv[2]), float(sys.argv[3]); x = load(sys.argv[1])[int(a*SR):int(b*SR)]; rng = np.random.default_rng(3)
    with get_context('spawn').Pool(3) as p: J = p.map(_job, [(x, None), (x, 1), (x, 2)])
    f, t, B, A = J[0]; nul = [j[2] for j in J[1:]]; mx = np.sort(np.concatenate([[q.max()] for q in nul]).ravel()); thr = float(mx.max())
    P = peaks(f, t, B, A, thr); P = [(round(u[0]+a, 3), *u[1:]) for u in P]
    json.dump(dict(threshold_db=thr, n=len(P), lines=P), open(sys.argv[4]+'.json', 'w')); print('threshold from surrogates', round(thr, 2), 'lines found', len(P)); g = [p for p in P if abs(p[2]) >= 4000]; print('steady', len(P)-len(g), 'gliding >=4 kHz/s', len(g)); print('strongest gliding', g[:30]); h = [p for p in P if abs(p[2]) < 4000 and not 6000 < p[1] < 6700]; print('steady outside 6.0-6.7 kHz', h[:30])
