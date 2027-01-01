# Is the hollow in the players' elbows a real robot joint?

**Probably, but not proven.** Sharper views in the showcase video show what look like real joint parts inside the opening, including on a player on
the pitch. Nobody has yet measured whether a person's elbow could fit behind them.

## Added later: sharper views in the showcase video

![Open elbows in the showcase video](figures/elbow_showcase.jpg)

`footage.f401.mp4` was not used in the tests below. Its elbows are not larger than the best one in the match video, but the angle and
light show more of the inside.

- **Player on the pitch, 1:02.4 (frame 1497):** a strut, a dark space behind it and a curved row of evenly spaced bright dots.
- **Same design indoors, 1:39.8 and 1:58.0:** rounded parts with dark gaps between them. At 1:58 they change shape as the arm bends, though moving
  highlights could do some of that.

**For robots:** loose cloth or a plain sleeve cannot look like this. The same kind of parts appear on figures in three places. This moves the elbow
from a weak to a moderate lean towards robots.

**For people:** a rigid costume could have imitation parts there. The depth is unmeasured, the clips are Tesla's own edited promotion, the sprint may be a
different take from the match recording, and the indoor figures may not be the players. The waist cover also creases like ribbed cloth, which fits a suit or a cloth cover over a machine.

This was judged by eye by one AI that knew the question, and it was not in the plan.

**The uncovered gold robot is not a fair comparison.** Its elbow has a black patch in front and a separate guard behind. It matches the older model in
Tesla's October 2025 video, not the players.

## The tests on the match video

These used `match.mp4` only. They did not show a hollow too deep for a person's elbow.

![The inside of player 1's left elbow over 12 frames, 1:46.4 to 1:46.9](figures/elbow_closeup.jpg)

| Test | Result | Points to |
|---|---|---|
| A. Background visible through the joint | Not seen in any of nine sightings | Nobody. A robot joint can also block the view |
| B. Inner parts shift as if deep | No sign of it. Best estimates are 0.6, 1.2 and 2.1 cm, with ranges from 0 to 3.7 cm | Nobody. A wearer's elbow could sit at that depth |
| E. Inside stays darker than sunlit cloth | Only in one of seven sightings | Slightly against an empty hollow. Shiny parts could also brighten it |
| D. Room left for a person | Cannot be worked out without the depth | Nobody |
| Extra: row of teeth inside the cup | Three pieces, 1.0–1.7 cm apart in most frames, seen twice on the same arm | A made part, not loose cloth. A costume shell could have them too |

Test C was dropped because it could not separate the explanations. Centimetres assume a figure 1.73 m tall.

## What this changes

- **Against people in soft suits:** a bare sleeve does not explain the separate parts or the evenly spaced teeth.
- **Against a robot with an empty joint:** the inside is not dark enough in six of seven sightings.
- **Still open:** a robot joint full of parts, or a rigid costume with a detailed shell over a person's elbow.

## How far the tests can be trusted

- **Light (E).** In simulated scenes, half of the empty hollows came out below 0.09 times the brightness of sunlit cloth, and half of the sleeved elbows
  below 0.48. The footage gave 0.37 to 4.0. Several values are above anything simulated, so the cloth was probably in shade or the nearby cream
  shell spilled light into the opening. That makes E weak in both directions.
- **Depth (B).** Simulations show that 3 cm could be told from the surface in the better sighting, but not in the other. The estimate assumes the
  bright streaks stay on the same spot of a part. Highlights can slide, so the depth could be wrong.
- **Marks.** One AI that knew the question made every outline and mark.

## What would settle it

- A depth test on the sharper showcase frames, with predictions written first.
- The original camera file.
- A view straight through the bent joint.
- The bare elbow of this newer model bending, to compare the parts one by one. None was found online. A match would still not rule out a copied shell.

Files: [ELBOW_PLAN.md](ELBOW_PLAN.md) (frozen plan and changes), `results/elbow_light.csv`, `results/elbow_light_simulation.txt`, `results/elbow_depth.txt`.
Scripts: `elbow_runs.py`, `sim_elbow_light.py`, `elbow_light.py`, `elbow_depth.py`.
