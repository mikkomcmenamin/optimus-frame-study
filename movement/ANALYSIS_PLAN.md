# Analysis plan: movement of the two players

Written 2027-01-01, before any measurement. The SHA-256 and UTC time of this file are in `results/freeze.json`.
After freezing, the text above "Deviations" is not edited.

## What had been seen before freezing

* Contact sheet of match frames 0-2112 (every 120-144 frames), three full-resolution crops (1152, 1392, 1752), and
  the uncovered robots (375-447, 499-547). No match frame after 89 s.
* The earlier study's README, which concludes that the footage "favors physical robots, but the evidence is
  inconclusive", and the audio study's plan and scripts. No pose output, no audio result.
* Consequence: the analyst is not blind to the earlier conclusion. Rules are therefore numeric and fixed here.

## Question and hypotheses

What can movement alone tell us about whether the two players are physical robots or people in suits? Autonomy versus
remote control is out of scope. "Inconclusive" is a valid result.

H1 physical robots. H2 people in soft or passive suits. H3 people in rigid or articulated suits. H4 altered footage
(speed change, compositing, CGI). H4 can coexist with H1-H3.

**General limits, stated in advance**

* Both players wear gold shells on chest and arms and a loose black layer over neck, waist, hips and legs. Shells are rigid
  under H1, H2 and H3 alike. Rigid-looking arms or chest are therefore not evidence for robots.
* A shell edge or elbow band marks the costume or casing, not necessarily a joint centre.
* A capable robot controller trained on human motion is expected to move like a person. Human-like movement is therefore
  weak evidence for people. Clearly non-human movement is stronger evidence, in the other direction.
* H3 can be built to imitate H1. Where both predict the same result the test cannot separate them, and this is said.

## Data split

Exploration: match frames 0-2135 (0-89 s). Confirmation: frames 2136-4266 (89-177.8 s). Parameters are set on exploration only.
Stage 1 uses confirmation frames only for keypoint error, camera error, visibility, size, blur and counts of usable
material. No test statistic is computed on either half in Stage 1.

## Measurements

**Poses.** RTMPose body+feet (26 points) from the audio study if it passes validation, otherwise our own run. The network is
trained on people. Its output is used as noisy point locations, never as evidence of human likeness. No body model
(SMPL or similar) is used anywhere.

**Hand marks.** 160 match frames, one player per frame: one frame drawn uniformly at random from each of 160 equal time strata
over frames 0-4266 (NumPy seed 20270101). Target player: image-left or image-right, alternating by stratum, so that
selection does not depend on tracking. If only one player is in view, that one. Plus 16 reference frames (10 gold, 6 white).
17 points: crown, and left/right shoulder, elbow, wrist, hip, knee, ankle, heel, toe. Each gets a state: 2 clearly seen, 1 inferred
under fabric or partly hidden, 0 not markable. Left and right are the figure's own.
Markers see only the raw crop with a coordinate grid. They see no network output, no other marks and no hypothesis.
30 match frames (every 5th stratum from stratum 2, first 30) are marked again by a different marker with a shifted, rescaled crop.
Pointing accuracy is measured separately with planted targets at known positions.
**The markers are AI raters reading images, not people.** This is reported wherever "hand-marked" is used.

**Size unit.** H = body height in pixels, defined as crown-to-mid-ankle distance summed along crown-hip-knee-ankle (straightened,
mean of both legs) from the hand marks, or the same chain from network points scaled by the ratio measured in validation.

**Keypoint gate, per joint.** Pass if median error <= 2.5% H, 90th percentile <= 6% H, and left/right swap rate <= 5%, on points marked
state 2 or 1. Joints that fail are not used from the network. Report also the signed bias along and across the limb,
by player side, size (H tertiles) and exploration/confirmation. A joint whose marker-to-marker error exceeds 2.5% H cannot be validated, and is
reported as such.

**Camera motion.** Background registration between consecutive frames. Gate: on background points not used for the fit and
lying within 1 H of a player's feet, median residual <= 0.5% H per frame and accumulated drift <= 3% H over 24 frames.
Otherwise a separate ground-plane fit is made and gated the same way.

**Blur rule.** Shutter assumed half the frame interval. Blur length = 0.5 x image displacement between neighbouring frames (central
difference). A player-frame is excluded if camera-induced blur at the player exceeds 1% H. A joint-frame is also excluded from
positional tests (1, 2, 6) if its own blur exceeds 2% H. For tests 4 and 5 fast joints are kept, because excluding them would hide peak speed,
and the added error is carried into the interval.

**Foreshortening.** Lengths are never read from single frames. A segment's projected length is at most its true length, so
length ratios are estimated from the distribution over bouts under a model with unknown orientation and keypoint noise.
The estimator must recover known ratios on synthetic figures before use.

**Resolution in time.** 24 fps: event times +/- 21 ms at best, nothing above 12 Hz. No claim about jitter, tremor or motor vibration.

## Unit of evidence

A usable bout is a run of >= 24 consecutive frames in which one player has H >= 300 px, every joint the test needs is tracked
(score >= 0.35), at most 2 consecutive missing frames, camera gate passed, and blur rule passed in >= 80% of frames. Overlap between the two
players' boxes (intersection over smaller box > 0.3) ends a bout. Bouts that start within 2 s of each other share a cluster, for both players
together, because they react to each other. Intervals come from bootstrapping clusters (10,000 resamples). Holm correction at family-wise
0.05 over all confirmatory statistics kept after Stage 1.
Player identity has no known visual marker. It is trusted only within an uninterrupted track. Between-player comparisons use
only moments when both are visible at once, as an unsigned left/right difference.

## Predictions, written before measuring

| Test | H1 robots | H2 soft or passive suit | H3 rigid or articulated suit | H4 altered | Separates |
|---|---|---|---|---|---|
| 1 Proportions | Both players equal within error, equal to the gold robot | Two people differ by about 3-6% in limb ratios, ratios inside human range, no reason to equal the robot | Shell lengths may be equal by construction. Hips, knees and height still follow the wearer | CGI: as H1 | H1 from H2. H1 from H3 only if the robot's own ratios lie outside human range. Equal and human-range: cannot separate H1 from H3 |
| 2 Trunk | One bend point at a fixed height, two rigid blocks | Bend spread over the lumbar region. Rigid chest shell also makes the upper block rigid | As H2, or as H1 if the suit has a waist joint | none | H1 from H2 if the bend is resolvable. Not H1 from a jointed H3 |
| 3 Repeatability | Variation possibly below human. A reactive controller may vary as much as people | Human variation within and between players | As H2, possibly reduced by the suit | Looped footage: near-zero variation | Only a clearly sub-human result is informative. Needs human controls |
| 4 Gait | Possibly flat landing, bent knee at contact, small vertical movement, weak arm-leg coupling. A human-trained controller removes these signs | Human running and football ranges | Shorter steps, longer stance, stiffer knees: overlaps H1 | Speed change scales cadence | Weak. H1 and H3 overlap. Needs controls from football, not walking |
| 5 Joints | Hard, repeated angle limits, speed plateaus. Poses beyond human range possible | Soft limits, higher peak speed in kicks (knee over 1000 deg/s in hard kicks) | Hard limits from the shells: same as H1 | none | Only poses beyond human range separate H1 from H2 and H3. Limits alone cannot separate H1 from H3 |
| 6 Standing | No 0.2-0.7 Hz chest or shoulder motion. Balance sway possible | Breathing visible, larger after running | Shell may hide breathing: absence is uninformative | Freeze: no motion | Presence argues against H1. Absence argues against H2 only above the detection limit |
| 7 Playback speed | g = 9.8 m/s2 | same | same | Speed-up by k gives k^2 x 9.8 | H4 (speed) from the rest. Cannot separate H1, H2, H3 |

"Impossible for the robot" cannot be shown from the reference clips: they show the range used, not the range available.

## Stage 1 feasibility rules

Expected precision comes from synthetic figures with known answers, using the joint errors measured here and the real bouts' sizes,
counts and durations. A test is kept for classification, kept as description only, or dropped:

| Test | Kept if |
|---|---|
| 1 | 95% half-width <= 5% for a ratio with >= 8 clusters |
| 2 | Hinge-versus-arc difference >= 2 x trunk-midline noise, in >= 6 clusters with >= 15 deg of bend |
| 3 | >= 8 repeats of one action per player within 30 deg of the same view, and human controls available |
| 4 | >= 30 contacts in >= 8 clusters, contact time error <= 1 frame against marked contacts |
| 5 | Joint-angle error <= 10 deg (median), peak-speed bias known from simulation to <= 15% |
| 6 | >= 2 standing bouts of >= 6 s, and smallest detectable chest/shoulder movement <= 5 mm |
| 7 | >= 3 ball flights of >= 8 frames, ball >= 25 px across, expected error in g <= 10% |

A test whose rows above say "cannot separate" is description only, whatever its precision.

## Controls

Same pipeline, same gates: uncovered gold and white robots (have), people playing football filmed from a similar moving camera,
people in bulky or rigid suits, other humanoid robots. No control is fetched without permission. Without both human and robot controls no
classification is made.

## Strength scale

Likelihood-ratio language as in the audio study: none (about 1-3), weak (3-10), moderate (10-30), strong (over 30). Where no likelihood can be
estimated the rank is a judgement and is labelled so. Evidence for people and for robots is reported with equal prominence.

## Deviations

None at freeze.

Logged at the end of Stage 1. Nothing above this heading has changed; `work/ANALYSIS_PLAN.frozen.md` is the frozen copy.
No test statistic has been computed on either half.

**Changes to the measurement**

1. Two extra points (front and back waist edge), view direction and foot state were added to the marking form before marking began.
2. In 14 crops the two players' boxes had merged, so the target was named by head position instead of by box.
3. The audio study's camera motion failed the camera gate. A separate turf-only fit replaces it, as the plan allows. The audio study's
   poses and track linking are used, from copies.
4. The blur rule is applied to the trunk's image movement (camera plus the player's own), not to camera movement alone. This is stricter.
5. H is a running 1 s median of the network chain x 0.994, the ratio found in validation.
6. Clusters are formed by single linkage: each start within 2 s of the previous one joins it.

**Made after seeing validation results**

7. The keypoint gate is also reported on frames that satisfy the bout rules, and after subtracting the average bias learned on the other half.
   On all frames hip, ankle, heel, toe and crown fail. Any use of hip, ankle or heel in Stage 2 rests on this later rule.
8. Overlap was first counted as zero while the hidden player was untracked. Found by eye in frame 642, fixed, covered by a test, and
   everything that depends on it was rerun. This made the bout list shorter.
9. A second contact detector was tried after the first was too inaccurate. Tuned on exploration contacts only. It also failed.

**Looser than planned**

10. Confirmation frames were viewed on contact sheets to look for ball flights and standing phases. Only counts and durations were noted.
11. The search for ball flights is not exhaustive (every 12th frame plus frames where the ball was tracked).
12. Adult limb lengths and their spread, used only to set the scale of the simulations, are from memory and must be checked against a source
    before Stage 2.

**Checked and harmless**

13. A helper script shared by the markers sent 16 entries to the wrong batch file. All 16 were identical in the right file; each final
    file holds exactly its own batch.

**After Stage 1**

14. The pose search of Test 5 was run alone, at the user's request, under its own frozen plan (`POSE_SEARCH_PLAN.md`). It covers all tracked frames, not
    only usable bouts. Its deviations are listed in `POSE_SEARCH.md`. No other test has been run.
15. Five visual claims from another AI were checked at the user's request (`VISUAL_CLAIMS.md`). This was not planned in advance. The elbow views were
    chosen by size, sharpness and bend, but the decision to study elbows closely came after seeing them.
