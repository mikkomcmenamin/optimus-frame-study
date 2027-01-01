"""S2 scoring: catch rate and false alarms on drawn figures per rater, and every report on a filmed crop. Writes results/pose_review_*.csv"""
import json, glob, pandas as pd
from common import R
K = [json.load(open(R/f'data/strip_key{s}.json')) for s in ('', '2')]; rows, rep = [], []
for f in sorted(glob.glob(str(R/'work/strips/rate/r?.json'))):
    i = int(f[-6]); key = K[i >= 6]; A = json.load(open(f)); E = {}
    for s, L in A.items():
        for e in L: E.setdefault(f"{s[-2:]}-{e['cell']}", []).append(e)
    for c, v in key.items():
        if c[:2] not in {s[-2:] for s in A}: continue
        L = E.get(c, []); flag = [e for e in L if e['code'] != 'X']; rows.append(dict(rater=i+1, cell=c, kind=v['kind'], truth=v.get('truth', ''), player=v.get('player'), frame=v.get('frame'), nofigure=any(e['code'] == 'X' for e in L), codes=''.join(sorted({e['code'] for e in flag})), sure=max([e['sure'] for e in flag], default=0), why=' | '.join(e['why'] for e in flag)))
d = pd.DataFrame(rows); d.to_csv(R/'results/pose_review_all.csv', index=False); d['hit'] = d.codes != ''; q = d[d.kind == 'drawn'].copy(); q['bad'] = q.truth != 'ok'; q['type'] = q.truth.str[0].where(q.bad, 'normal')
print('drawn, impossible: caught', q[q.bad].hit.sum(), 'of', q.bad.sum(), '| drawn, normal: false alarms', q[~q.bad].hit.sum(), 'of', (~q.bad).sum()); print(q.groupby('type').hit.agg(['sum', 'size'])); print(q.groupby(['rater', 'bad']).hit.agg(['sum', 'size']))
m = d[d.kind == 'match']; print('filmed crops read', len(m), '| distinct', len(m.drop_duplicates(['player', 'frame'])), '| no figure', int(m.nofigure.sum()), '| reported', int(m.hit.sum())); x = m[m.hit]; x.to_csv(R/'results/pose_review_reports.csv', index=False); print(x[['rater', 'cell', 'player', 'frame', 'codes', 'sure', 'why']].to_string())
