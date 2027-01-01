"""Score network keypoints against hand marks. Writes results/keypoint_validation.csv, results/marker_repeat.csv, data/marks.csv"""
import json, glob, pathlib, numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parents[1]; J = ['crown']+[f'{s}_{j}' for j in 'shoulder elbow wrist hip knee ankle heel toe'.split() for s in 'lr']
NET = dict(zip(J, [17, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 24, 25, 20, 21])); A = J+['waist_a', 'waist_b']
crops = pd.read_csv(R/'data/crops.csv', dtype={'code': str}).set_index('code'); samp = pd.read_csv(R/'data/sample.csv').set_index('id'); dots = json.load(open(R/'work/dots_truth.json')); rows, de = [], {}
for f in sorted(glob.glob(str(R/'work/marks?.json'))):
    m = json.load(open(f)); b = f[-6]; de[b] = [np.hypot(m['dots'][k][0]-v[0], m['dots'][k][1]-v[1]) for k, v in dots[b].items()]
    for code, q in m['marks'].items():
        c = crops.loc[code]; assert str(c.batch) == b, code
        for j in A: x, y, s = q[j]; rows.append(dict(id=c.id, pas=c.pas, marker=b, joint=j, x=c.x0+x/c.scale if s else np.nan, y=c.y0+y/c.scale if s else np.nan, state=s, view=q['view'], l_foot=q['l_foot'], r_foot=q['r_foot']))
D = pd.DataFrame(rows); D = D.merge(samp[['video', 'frame', 'side']], left_on='id', right_index=True); D.to_csv(R/'data/marks.csv', index=False, float_format='%.1f')
print('images', D.groupby(['id', 'pas']).ngroups, 'first-pass match frames', D[(D.pas == 1) & (D.video == 'match')].id.nunique()); print('pointing error px in 1000-px figure: median %.1f, 95%% %.1f, worst marker median %.1f' % (np.median(sum(de.values(), [])), np.percentile(sum(de.values(), []), 95), max(np.median(v) for v in de.values())))
P = {(i, p): g.set_index('joint')[['x', 'y', 'state']] for (i, p), g in D.groupby(['id', 'pas'])}
def xy(g, j): return g.loc[j, ['x', 'y']].to_numpy(float)
def chain(g):                                              # crown - mid-hip - knee - ankle, mean of the legs that are marked
    d = lambda a, b: np.linalg.norm(a-b); hip = np.nanmean([xy(g, 'l_hip'), xy(g, 'r_hip')], 0) if g.loc[['l_hip', 'r_hip'], 'state'].max() else np.full(2, np.nan)
    L = [d(xy(g, f'{s}_hip'), xy(g, f'{s}_knee'))+d(xy(g, f'{s}_knee'), xy(g, f'{s}_ankle')) for s in 'lr']; return d(xy(g, 'crown'), hip)+np.nanmean(L) if np.isfinite(L).any() else np.nan
F = {**{k: np.concatenate([np.load(f)[k] for f in sorted(glob.glob(str(R/'work/audio_copy/pose*.npz')))]) for k in ('frame', 'kpt', 'score')}}; Q = {k: np.concatenate([np.load(f)[k] for f in sorted(glob.glob(str(R/'work/ref?.npz')))]) for k in ('frame', 'kpt', 'score')}
def netchain(k): d = lambda a, b: np.linalg.norm(k[a]-k[b]); return np.linalg.norm(k[17]-(k[11]+k[12])/2)+(d(11, 13)+d(13, 15)+d(12, 14)+d(14, 16))/2
H, best, ratio = {}, {}, []
for key, g in P.items():
    s = samp.loc[key[0]]; Z = F if s.video == 'match' else Q; c = np.flatnonzero(Z['frame'] == s.frame); u = [j for j in J if g.loc[j, 'state'] > 0 and j[2:] not in ('wrist', 'heel', 'toe')]; h = chain(g); H[key] = h
    if not len(c) or len(u) < 4: continue
    hm = np.array([xy(g, j) for j in u]); e = []
    for i in c:
        k = Z['kpt'][i]*2; sw = [NET[j] if j == 'crown' else NET[('r' if j[0] == 'l' else 'l')+j[1:]] for j in u]
        e.append(min(np.median(np.linalg.norm(k[[NET[j] for j in u]]-hm, axis=1)), np.median(np.linalg.norm(k[sw]-hm, axis=1))))
    i = c[int(np.argmin(e))]; nh = netchain(Z['kpt'][i]*2); best[key] = (i, min(e)/nh, nh)
    if np.isfinite(h): ratio.append(h/nh)
rt = np.median(ratio); print('hand chain / network chain: %.3f (IQR %.3f-%.3f)' % (rt, *np.percentile(ratio, [25, 75])))
for k in H:
    if not np.isfinite(H[k]) and k in best: H[k] = best[k][2]*rt
miss = [k for k in P if k[1] == 1 and (k not in best or best[k][1] > .25)]; print('no matching detection:', len(miss), miss)
rows = []
for key, (i, e, nh) in best.items():
    if key[1] != 1 or e > .25 or not np.isfinite(H[key]): continue
    s = samp.loc[key[0]]; Z = F if s.video == 'match' else Q; k = Z['kpt'][i]*2; g = P[key]; h = H[key]
    for j in J:
        if g.loc[j, 'state'] == 0: continue
        v = k[NET[j]]-xy(g, j); r = dict(id=key[0], group={'m': 'match', 'g': 'gold', 'w': 'white'}[key[0][0]], frame=s.frame, half='explore' if s.frame < 2136 else 'confirm', H=h, joint=j, kind=j.split('_')[-1], state=int(g.loc[j, 'state']), score=Z['score'][i][NET[j]], ex=100*v[0]/h, ey=100*v[1]/h, err=100*np.hypot(*v)/h, err_px=np.hypot(*v), sep=np.nan, swap=np.nan, along=np.nan, across=np.nan)
        if j != 'crown':
            o = ('r' if j[0] == 'l' else 'l')+j[1:]
            if g.loc[o, 'state'] > 0:
                r['sep'] = 100*np.linalg.norm(xy(g, j)-xy(g, o))/h; a = np.linalg.norm(k[NET[j]]-xy(g, j))+np.linalg.norm(k[NET[o]]-xy(g, o)); b = np.linalg.norm(k[NET[o]]-xy(g, j))+np.linalg.norm(k[NET[j]]-xy(g, o))
                if r['sep'] > 6: r['swap'] = float(b < .5*a)
            ax = {'elbow': ('shoulder', 'elbow'), 'wrist': ('elbow', 'wrist'), 'hip': ('hip', 'knee'), 'knee': ('hip', 'knee'), 'ankle': ('knee', 'ankle'), 'shoulder': ('shoulder', 'elbow')}.get(j[2:])
            if ax and r['swap'] != 1 and min(g.loc[j[:2]+ax[0], 'state'], g.loc[j[:2]+ax[1], 'state']) > 0: w = xy(g, j[:2]+ax[1])-xy(g, j[:2]+ax[0]); w /= np.linalg.norm(w)+1e-9; r['along'] = 100*v@w/h; r['across'] = 100*(v[0]*-w[1]+v[1]*w[0])/h
        rows.append(r)
E = pd.DataFrame(rows); E.to_csv(R/'results/keypoint_validation.csv', index=False, float_format='%.3f')
rep = []
for (i, p), g in P.items():
    if p != 2 or (i, 1) not in P: continue
    a = P[(i, 1)]; h = H[(i, 1)]
    for j in A:
        if a.loc[j, 'state'] and g.loc[j, 'state']:
            r = dict(id=i, joint=j, kind=j.split('_')[-1] if 'waist' not in j else 'waist', err=100*np.linalg.norm(xy(a, j)-xy(g, j))/h, swap=np.nan, ex=100*(xy(a, j)-xy(g, j))[0]/h, ey=100*(xy(a, j)-xy(g, j))[1]/h); o = ('r' if j[0] == 'l' else 'l')+j[1:]
            if j[1] == '_' and a.loc[o, 'state'] and g.loc[o, 'state'] and 100*np.linalg.norm(xy(a, j)-xy(a, o))/h > 6: d = np.linalg.norm; r['swap'] = float(d(xy(a, j)-xy(g, o))+d(xy(a, o)-xy(g, j)) < .5*(d(xy(a, j)-xy(g, j))+d(xy(a, o)-xy(g, o))))
            rep.append(r)
W = pd.DataFrame(rep); W.to_csv(R/'results/marker_repeat.csv', index=False, float_format='%.3f')
pd.set_option('display.width', 200); O = ['crown', 'shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle', 'heel', 'toe']
def tab(q): g = q.groupby('kind'); return pd.DataFrame(dict(n=g.size(), px=g.err_px.median(), med=g.err.median(), p90=g.err.quantile(.9), swap=100*g.swap.mean(), nsw=g.swap.count(), along=g.along.mean(), across=g.across.mean(), ey=g.ey.mean())).reindex(O).round(2)
M = E[E.group == 'match']; t = tab(M); w = W.groupby('kind'); t['mk_med'] = w.err.median().round(2); t['mk_p90'] = w.err.quantile(.9).round(2); t['mk_swap'] = (100*w.swap.mean()).round(1)
t['gate'] = np.where(t.mk_med > 2.5, 'cannot validate', np.where((t.med <= 2.5) & (t.p90 <= 6) & ~(t.swap > 5), 'PASS', 'fail')); t.to_csv(R/'results/keypoint_summary.csv'); print(t); print('waist marker-marker', w.err.median().get('waist'), w.err.quantile(.9).get('waist'), (W.kind == 'waist').sum())
if __name__ == '__main__':
    for n, q in M.groupby('half'): print(n, tab(q)[['n', 'med', 'p90', 'swap']].T.to_string())
    for n, q in M.groupby(pd.qcut(M.H, 3)): print('H px 4K', n, tab(q)[['med', 'p90', 'swap']].T.to_string())
    for n in ('gold', 'white'): print(n, tab(E[E.group == n])[['n', 'med', 'p90', 'swap', 'along']].T.to_string())
