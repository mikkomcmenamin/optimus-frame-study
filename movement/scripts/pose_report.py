"""Fills POSE_SEARCH.md from the result files."""
import pandas as pd
from common import *
d = pd.read_csv(R/'results/pose_review_all.csv', keep_default_na=False); d['hit'] = d.codes != ''; q = d[d.kind == 'drawn'].copy(); q['bad'] = q.truth != 'ok'; q['t'] = q.truth.str[0]; c = lambda s: f'{int(s.hit.sum())} of {len(s)}'
m = d[d.kind == 'match'].copy(); m['k'] = m.player.astype(str)+'_'+m.frame.astype(str); _, _, H = load(.994); tr = [np.isfinite(H[int(float(p))-1, int(float(f))]) for p, f in zip(m.player, m.frame)]; m['tracked'] = tr; s1 = pd.read_csv(R/'results/pose_candidates_s1.csv'); two = m[m.tracked].groupby('k').size()
raters = ', '.join(f"{r}: {c(g)}" for r, g in q[q.bad].groupby('rater')); rep = m[m.hit]
txt = f'''# Search for poses no human could make

**None found.** {int(np.isfinite(H).sum()):,} tracked player-frames were screened automatically and {m[m.tracked].k.nunique():,} crops (every 4th frame of the whole match, both players)
were reviewed by eye. Every flag had an ordinary explanation.

**This favours neither side.** People cannot make such poses, and a robot trained on human movement would not be expected to. Strength: none.
A find would have favoured a robot or altered footage. The search had no result that could have favoured people equally strongly.

Rules were frozen before the search: [POSE_SEARCH_PLAN.md](POSE_SEARCH_PLAN.md), hash in [results/freeze.json](results/freeze.json).

## Results

| Search | Covered | Flags | Confirmed |
|---|---|---|---|
| Automatic, every frame | {int(np.isfinite(H).sum()):,} player-frames | {len(s1)} short runs: {int((s1.code.str[0] == 'K').sum())} knee, {int((s1.code == 'N').sum())} head, {int((s1.code == 'T').sum())} trunk | 0 |
| By eye, 6 per second | {m[m.tracked].k.nunique():,} crops, {int((two > 1).sum()):,} of them read twice | {len(rep)} | 0 |

* Knee flags: overlapping players, left and right legs mixed up, or a player seen from behind. Both knees fold normally in the full-resolution frames.
* Head flags: visor and chest face roughly the same way. The network misreads ears on a smooth helmet.
* Trunk flag: dark cloth in shadow, chest and hips both seen from behind.
* The flag by eye (player 1, frame 2712, 12% sure) is a sideways push-off with the hip turned inward.

Reasons per flag: [results/pose_candidates_s1.csv](results/pose_candidates_s1.csv). All answers: [results/pose_review_all.csv](results/pose_review_all.csv).

## How much would the search have caught?

Drawn figures with known poses were mixed into the review.

| Drawn pose | Reported |
|---|---|
| Knee bent backwards 30-60 deg | {c(q[q.t == 'K'])} |
| Head turned 150-180 deg from the chest | {c(q[q.t == 'N'])} |
| Chest turned 120-180 deg from the hips | {c(q[q.t == 'T'])} |
| Chest facing opposite to both feet | {c(q[q.t == 'F'])} |
| **All impossible poses** | **{c(q[q.bad])}** |
| Normal poses wrongly reported | {c(q[~q.bad])} |

Impossible poses reported per rater: {raters}. Drawn figures are clearer than the footage, so these rates are upper bounds.
The automatic screen catches 86% of 25-degree backward knees when the foot is side-on, in simulation with the measured errors
([results/pose_screen_simulation.txt](results/pose_screen_simulation.txt)).

## Limits

* The reviewers were eight independent AI raters, not people.
* A pose shorter than about 0.17 s can fall between reviewed frames. The automatic screen covers every frame, but its network was trained on people and may
  redraw an impossible pose as a possible one.
* The chest facing away from the feet is the pose the review was worst at.
* A player hidden behind the other one or outside the picture was not reviewed. That is {100-100*np.isfinite(H).mean():.0f}% of player-frames.
* Backward elbows were looked for by eye only. Twisting limits of hips, shins and shoulders cannot be measured here.
* Human limits come from a brief literature search, with a wide margin added. Poses only slightly beyond human range would pass unnoticed.

## Deviations from the search plan

1. Drawn figures were shuffled freely, and raters 1 and 3 happened to get none. Their 25 sheets were read again by two fresh raters, each given nine impossible and nine normal
   drawings. Added after both had reported nothing.
2. The plan's last check, two fresh raters per surviving candidate, was not needed: no candidate survived the full-resolution look. That look was done by the
   analyst alone, not by independent raters.
'''
open(R/'POSE_SEARCH.md', 'w').write(txt); print(txt[:5200])
