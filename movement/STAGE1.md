# Stage 1: can the players' movement tell robots from people in suits?

**Not with this footage alone.** No test can separate physical robots from people in suits at the precision the video allows. That counts equally
against "the movement proves robots" and "the movement proves people". Three tests are dropped, three can only describe
the movement, and one can check playback speed if one more ball flight is found.

No result for or against any hypothesis has been computed. Stage 1 measured only how well things can be measured.
The plan was frozen before measuring: [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md), hash and time in [results/freeze.json](results/freeze.json), 15 deviations listed at its end.

H1 = physical robots, H2 = people in soft suits, H3 = people in rigid or jointed suits, H4 = altered footage.

**Added later:** the elbows were checked separately and point moderately to robots. That is appearance, not movement. See [ELBOW.md](ELBOW.md) and [VISUAL_CLAIMS.md](VISUAL_CLAIMS.md).

## Which tests are feasible

| Test | Decision | Expected precision | Rule in the plan | What it could separate at best |
|---|---|---|---|---|
| 1 Body proportions | Description only | Thigh/shank, 95% range: player A against B +/-8-9% in one half of the match, +/-6% with the whole match. Absolute ratio +/-9-10%. Arms worse | 5% or better: fails | If the players measured exactly equal, that would be only 1.2-1.7 times likelier for two identical bodies than for two random adults: strength "none" |
| 2 Trunk bending | **Dropped** | A hinge and an even bend differ by 0.4 / 0.9 / 1.3% of body height at 15 / 30 / 45 degrees. The waist edges can be marked to 1.9% | Difference at least 2 x noise: fails | Nothing. The cloth over the waist is loose |
| 3 Repeatability | **Dropped** | Joint angles carry about 4 degrees of error, likely as large as normal human step-to-step variation (from memory). No human control | Human controls: missing | Nothing without controls |
| 4 Gait | Description only, with hand-marked contacts | Automatic contact times hit within one frame in 36% of cases, chance 32% | Within one frame: fails | H1 and H3 predict overlapping results |
| 5 Joint behaviour | Description only | Angles: median error 3.9 degrees knee, 4.5 elbow. Peak speed reads 0.58-1.10 x the true value depending on how short the movement is | Angles pass, peak speed (15%) fails | Only a pose clearly beyond human range would separate H1 from H2 and H3. Ordinary limits cannot |
| 6 Standing still | **Dropped** | Longest standing phase 0.7 s | Two phases of 6 s: fails | Nothing. One breath takes 1.4-5 s |
| 7 Playback speed | Possible, needs a third flight | Gravity +/-10% per flight (95%). Footage sped up 1.25 x would read 15.3 instead of 9.8 m/s2 | Three flights: two found so far | Only H4 (speed). Says nothing about robots or people |

The random part of one player's thigh/shank ratio alone reaches +/-4.2% with the whole match pooled, inside the 5% rule. It does not help: it
leaves out the uncertainty about where the joints are under the costume, and pooling gives up the separate confirmation half.

Details: [results/precision_test1.txt](results/precision_test1.txt), [results/precision_tests_2_5_7.txt](results/precision_tests_2_5_7.txt),
[results/contact_timing.txt](results/contact_timing.txt), [results/standing_phases.txt](results/standing_phases.txt).

## Keypoint validation

160 match frames and 16 robot frames were marked by hand, 30 match frames twice and blind. **The markers were seven independent AI raters, not people.**
They saw only the image. Errors are distances between the network's point and the mark, px at 3840 x 2026.
Gate: median 2.5% of body height or less, 90th percentile 6% or less, left/right swaps 5% or less.

| Joint | Points | Median px | Median % | 90th % | Swaps % | Gate, all frames | Usable frames: median % | After bias removal % | Two markers differ, median % |
|---|---|---|---|---|---|---|---|---|---|
| Crown | 154 | 30.7 | 4.10 | 6.96 | - | fail | 4.71 | 4.44 fail | 0.50 |
| Shoulder | 275 | 14.5 | 1.89 | 4.17 | 0.9 | pass | 1.91 | 1.83 pass | 1.15 |
| Elbow | 255 | 12.0 | 1.60 | 3.94 | 1.0 | pass | 1.48 | 1.28 pass | 0.83 |
| Wrist | 253 | 9.1 | 1.17 | 3.83 | 0.0 | pass | 1.24 | 1.28 pass | 1.00 |
| Hip | 310 | 33.0 | 4.44 | 7.15 | 1.0 | fail | 4.50 | 2.32 pass | 1.52 |
| Knee | 300 | 11.8 | 1.45 | 4.32 | 4.8 | pass | 1.41 | 1.39 pass | 0.99 |
| Ankle | 289 | 10.3 | 1.37 | 3.76 | 6.1 | fail | 1.22 | 1.19 pass | 0.97 |
| Heel | 270 | 27.3 | 3.63 | 6.51 | 7.4 | fail | 3.65 | 2.36 pass | 0.73 |
| Toe | 254 | 18.8 | 2.56 | 6.60 | 4.5 | fail | 2.59 | 2.56 fail | 0.58 |

* The network puts the hip 3.9% of body height too high on the players, and 5-7% off on the uncovered robots. It pulls
  toward its own idea of a body.
* "Usable frames" are the 75 marked frames that meet the bout rules. They have no left/right swaps. This second gate was added after seeing the first.
* No matching detection in 3 of 160 frames, all with the players overlapping.
* Error hardly changes with player size, half of the match or image side: [results/keypoint_breakdown.csv](results/keypoint_breakdown.csv).
* Hips are marked through loose cloth. Agreement between markers does not prove that either found the real joint.

Picture of marks against network: [figures/keypoint_check.jpg](figures/keypoint_check.jpg). All points: [results/keypoint_validation.csv](results/keypoint_validation.csv).

## Camera motion

| | Error near the feet, per frame | Gate (0.5%) |
|---|---|---|
| Audio study's fit | median 2.27% of body height, 90th percentile 5.5% | fail |
| New fit, turf only | median 0.05%, 90th percentile 0.17% | pass |

Over 24 frames the new fit drifts 0.34% (median); 99.5% of windows stay under the 3% limit.

The audio study found the same weakness on its own and has replaced its foot-contact detector (deviation 2 in its plan). The copies used here
are from before that change, and only its poses are used, not its camera motion.

## Usable bouts

36 bouts, 143.9 player-seconds, in 24 independent groups: 13 in the exploration half and 11 in the confirmation half. Full list with first and last frame:
[results/bouts.csv](results/bouts.csv) (rows `full`; `legs` and `trunk` are the same rules with fewer joints).

| Half | Player track | Bouts | Seconds | Longest s | Median body height px |
|---|---|---|---|---|---|
| Exploration | 1 | 9 | 35.4 | 8.2 | 732 |
| Exploration | 2 | 11 | 41.0 | 8.2 | 667 |
| Confirmation | 1 | 8 | 36.6 | 13.7 | 909 |
| Confirmation | 2 | 8 | 30.9 | 12.1 | 910 |

Track numbers are not identities: nothing visible tells the players apart after they cross. About half of all frames are lost, mostly to motion blur
and overlap.

Ball flights found: frames 1242-1254 (ball partly hidden) and 1916-1926. A third, 740-750, touches the net. The search was not exhaustive.

## Control clips that would help

Nothing has been downloaded. Without controls of both kinds the plan allows description only. Controls would not rescue tests 1, 2 or 6,
whose limits are in this footage. They would make tests 3, 4 and 5 interpretable.

| Need | Candidate | State |
|---|---|---|
| People playing 1v1 football | **Best: film it.** Two people, turf, 24 fps, walking camera, 3-5 minutes, once in sportswear and once in padded or hard-shell costumes | Not done. Would give both human controls with the same camera work |
| | A public 1v1 clip, 60 s or more, full body in view | No suitable link found |
| People in suits | Tesla AI Day 2021, dancer in a robot bodysuit: youtube.com/watch?v=j0z4FweCy4M, embedded in The Drive's article | Link not opened. Dancing, not football |
| | Kotaro Tokuda, football freestyle in samurai armour | Named in search results, exact video not chosen |
| | Conan, Star Wars fans in costume playing football | Named in search results, exact video not chosen. May be American football |
| Known humanoid robots | Tesla's Optimus running in the lab, posted December 2025 | A few seconds, too short for the 8-group rule |
| | RoBoLeague 2025 or RoboCup 2026 humanoid matches (Booster robots) | Exact video not chosen. Smaller, simpler robots, so a weak comparison |
| | Uncovered gold and white robots in the showcase | Already have: 74 and 50 frames, no running |

## Limits

* The black layer hides waist, hips and knees, which is where robots and people would differ most.
* Both hypotheses allow rigid chest and arm shells, so stiff-looking shells are not evidence.
* A robot controller trained on human motion is expected to move like a person. Human-like movement is weak evidence for people.
* Adult body proportions in the simulations are from memory and need a source before Stage 2.
* The analyst had read the earlier study's conclusion ("favors physical robots, but inconclusive") before writing the plan.

## Proposed Stage 2

1. Test 7: go through the match frame by frame for a third clean flight, then measure playback speed.
2. Test 5: search all bouts for poses beyond human range, each candidate checked by hand marks. A find would favour robots; no find favours neither side.
   **Done 2027-01-01: none found, see [POSE_SEARCH.md](POSE_SEARCH.md).**
3. Tests 1 and 4: describe proportions and gait with uncertainty, no classification.

Not assessed: figures in the same outfit stand behind the walls (frames 372-408, and several around 2624-2864). One is in view for about 5 s.
They are not the players, but breathing or its absence could be looked for there. About 5 s is under the 6 s rule.

What would settle the question is not in this footage: an uncut shot of a player opening the cover or walking up to the camera, a player
standing still for 30 s in close-up, or the same camera work on known people in the same outfit.

## Rerunning

`work/` holds the Python environment and about 4 GB of intermediate files. It is not in the repository. From `scripts/`, in order:
`sample grab targets crops` (marking) -> `ground drift` (camera) -> `validate breakdown gate_usable` -> `bouts.py 0.994`, `finish_bouts` -> `still contacts2 ball balltrack` ->
`sim_proportions sim_other`. Arguments are in each file's first lines. The known-answer tests need none of it, see [README.md](README.md#files). 10 of 10 pass.
