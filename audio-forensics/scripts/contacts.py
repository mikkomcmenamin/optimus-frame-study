"""Foot contacts from foot speed over local turf. Silent video only. Rewrites motion.npz fields foot, contacts.
usage: contacts.py motion.npz segdir out.npz"""
import sys, numpy as np
FT = [(15, 20, 24), (16, 21, 25)]
def speed(d, G):
    v = np.full((2, 2, 4267), np.nan)
    for p in (0, 1):
        for s in (0, 1): c = d['kpt'][p][:, FT[s]].mean(1); v[p, s, 1:] = np.linalg.norm(c[1:]-c[:-1]-G[1:, p, s, :2], axis=1)*24/d['height'][p, 1:]
    return v
def med3(v): return np.array([np.nanmedian(v[max(0, i-1):i+2]) if np.isfinite(v[max(0, i-1):i+2]).sum() > 1 else np.nan for i in range(len(v))])
def detect(v, lo, peak, back=8):
    m = med3(v); o = []; last = -99
    for i in range(back, len(m)-3):
        w = m[i-back:i]
        if np.isfinite(m[i-3:i+3]).all() and m[i] < lo <= m[i-1] and m[i+1:i+3].max() < lo*1.25 and np.nanmax(w) > peak and i-last > 4: o.append((i, np.nanmax(w))); last = i
    return o
if __name__ == '__main__':
    d = dict(np.load(sys.argv[1])); G = np.concatenate([np.load(f'{sys.argv[2]}/gnd{i}.npz')['R'] for i in range(8)]); v = speed(d, G); c = []
    for p in (0, 1):
        for s in (0, 1): c += [(i, p, s, k, d['height'][p, i], d['az'][p, i]) for i, k in detect(v[p, s], .6, 1.2)]
    d['foot'] = v; d['contacts'] = np.array(sorted(c)); np.savez_compressed(sys.argv[3], **d); f = d['contacts'][:, 0]; print('contacts', len(c), 'D', (f < 2136).sum(), 'V', (f >= 2136).sum(), 'per player', [(d['contacts'][:, 1] == p).sum() for p in (0, 1)])
