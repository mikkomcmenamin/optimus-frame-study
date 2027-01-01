# What the match sound can and cannot tell us

**The sound does not settle whether the players are robots or people in suits.** The clanks come from where the players are.
People in ordinary kit would probably not sound like this, but people in hard costumes could.
No motor was heard that follows a moving leg. A quiet one could be hidden in the wind and background noise.

| Question | Answer | Evidence |
|---|---|---|
| Are the clanks recorded in the scene, near the players? | Yes, as a group | strong |
| Are they footsteps? | Mostly not. They cluster where players contest the ball | moderate |
| Do they ring like metal parts? | No repeating ring was found. They are short, dull knocks | inconclusive on material |
| Does a motor tone follow a knee, hip or ankle? | None found | moderate against a loud motor, inconclusive on a quiet one |
| Does it sound like two people in ordinary football kit? | Probably not. Hard shells fit better, but there was no fair recording to compare with | weak |
| Is any machine audible? | Yes, one shaft at about 5,360 rpm and nearly constant speed. Its source is unknown | very strong that it exists |
| Is breathing audible? | None confirmed, but the test would miss most breaths | inconclusive |
| Are the players' voices audible? | No clear voice was found. Frequent loud calls would probably have been caught | weak |
| Were sounds added afterwards? | No trace found. That is not proof | weak |
| Does the sound favour robots over people in suits? | Slightly at most, and only if the machine is on a player | weak at best |

## Clanks, a steady machine and no human sounds: what do they add up to?

| Explanation | Clanks | Steady machine | No human sounds |
|---|---|---|---|
| Two people in ordinary kit | poor fit | needs a machine nearby | possible |
| People in hard suits | fits | needs a fan in the suit, or a machine nearby | possible |
| Robots | fits | fits, for example a cooling fan | fits |

Together they count against ordinary kit. Between robots and hard suits, the steady machine matters most. It gets louder as the players come closer, as a machine on a player would, but both tests of where it comes from failed.

## The strongest finding

![Side and distance of impacts](figures/stereo.png)

Impacts are louder on the side where the players are, and louder when they are closer. This held in the half of the match kept aside for testing, and disappeared when sound and picture were deliberately mismatched.
It shows where the clanks come from. It does not show what makes them.

## The motor search

![Joint tracking](figures/motor.png)

Each row is a leg joint and each column a possible gear ratio. A motor that turns with a joint would light up like the planted one on the right. Neither half of the match shows that.
The test notices a motor reliably only when it is about 9 dB louder than the noise around its pitch.

## Look and listen

![The inspector during a contest for the ball at 17.46 s, with both skeletons, foot contacts and the sound picture](figures/inspector-contest.jpg)

The inspector at 17.46 s, while both players contest the ball. The dark upright stripes in the sound picture are impacts. Orange ticks mark the ones it detected.

![The inspector at 82.60 s, with the steady machine tone marked by black bars](figures/inspector-machine.jpg)

At 82.60 s the steady machine shows as two thin level lines near 6.3 and 6.5 kHz. Black bars mark when it is heard. Footage by Tesla.

* **[Inspector](inspector/index.html)**: the match with the measured skeletons, the sound picture and every detected impact. Open it in a browser. It uses `excerpts/match_720p.mp4`, or asks for your own copy of the match.
* **Clips**, made with `scripts/clip.py`: `impacts_contest`, `impacts_boards`, `ball_touches`, `steady_tone` and `fast_swings`.
* **[Whole-match spectrogram](figures/spectrogram.png)**

The videos and clips are not included, because the footage is not ours to redistribute. With your own copy of the match, `scripts/clip.py` makes the clips in `excerpts/`, and `scripts/make_inspector.py` rebuilds the data for the inspector.

## Files

| File | Content |
|---|---|
| [RESULTS.md](RESULTS.md) | every result, and the ten questions answered one by one |
| [METHODS.md](METHODS.md) | how it was measured, and how to rerun it |
| [LIMITATIONS.md](LIMITATIONS.md) | what could be wrong or missed |
| [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) | the plan fixed in advance, and every change to it |
| [REFERENCES.md](REFERENCES.md) | comparison recordings, and the ones that could not be obtained |
| [results/events.csv](results/events.csv), [inventory.json](results/inventory.json) | 419 timestamped sounds, tone passages and other notes |
| `results/`, `data/`, `figures/`, `scripts/` | all numbers, motion data, charts and code |
