"""Frames to hand-mark, exactly as fixed in ANALYSIS_PLAN.md. Writes data/sample.csv. No tracking is used."""
import numpy as np, pandas as pd, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; rng = np.random.default_rng(20270101)
edge = np.linspace(0, 4267, 161); rows = []
for s in range(160):
    f = int(rng.integers(int(np.ceil(edge[s])), int(np.ceil(edge[s+1])))); rows.append(dict(id=f'm{s:03d}', video='match', frame=f, side='left' if s % 2 == 0 else 'right', repeat=int(s >= 2 and (s-2) % 5 == 0 and (s-2)//5 < 30)))
for k, f in enumerate(np.linspace(375, 447, 10).round().astype(int)): rows.append(dict(id=f'g{k:03d}', video='show', frame=int(f), side='only', repeat=0))
for k, f in enumerate(np.linspace(499, 547, 6).round().astype(int)): rows.append(dict(id=f'w{k:03d}', video='show', frame=int(f), side='only', repeat=0))
d = pd.DataFrame(rows); d.to_csv(R/'data/sample.csv', index=False); print(len(d), d.repeat.sum(), d.frame[:5].tolist())
