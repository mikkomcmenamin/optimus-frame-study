"""Keypoint error by body size (H tertiles), half of the match and image side. Writes results/keypoint_breakdown.csv."""
import pandas as pd, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; e = pd.read_csv(R/'results/keypoint_validation.csv'); print(list(e.columns)); e = e[e.group == 'match'].copy(); s = pd.read_csv(R/'data/sample.csv').set_index('id'); print(list(s.columns))
f = e.id.map(s.frame); e['half'] = (f < 2136).map({True: 'explore', False: 'confirm'}); h = e.drop_duplicates('id').set_index('id').H; e['size'] = e.id.map(pd.qcut(h, 3, labels=['small', 'middle', 'large']).astype(str)); print(h.quantile([0, 1/3, 2/3, 1]).round().tolist())
e['side'] = e.id.map(s.side) if 'side' in s else ''
err = 'err' if 'err' in e else 'pct'; out = [dict(split=k, level=l, joint=j, n=len(g), median=g[err].median(), p90=g[err].quantile(.9)) for k in ('half', 'size', 'side') for (l, j), g in e.groupby([k, 'kind'])]
d = pd.DataFrame(out); d.to_csv(R/'results/keypoint_breakdown.csv', index=False, float_format='%.2f'); print(d.pivot_table(index='joint', columns=['split', 'level'], values='median').round(2).to_string())
