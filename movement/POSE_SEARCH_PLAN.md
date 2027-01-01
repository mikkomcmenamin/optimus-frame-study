# Search plan: poses beyond human range

Part of Test 5 in [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md). Written and frozen before any screening or review. Hash in `results/freeze.json`.
Known beforehand: the 160 hand-marked stills, several contact sheets and 8 overlays were seen in Stage 1. No impossible pose was noticed, but none was looked for.

## What each hypothesis predicts

| | H1 physical robots | H2 soft suit | H3 rigid or jointed suit | H4 altered or CGI |
|---|---|---|---|---|
| A pose no human can make | Possible, not required | Never, except loose costume parts (a helmet can turn on a head) | Never, same exception | Possible |
| No such pose | Expected if the controller was trained on human motion | Expected | Expected | Expected |

* A confirmed find favours H1 or H4 over H2 and H3. It does not separate H1 from H4.
* No find separates nothing. Strength "none", whatever the number of frames searched.
* There is no equally strong find for people in this search. That asymmetry is stated with the result.

## What counts as impossible

Human limit, then the limit used here with a margin for measurement error. Values from a brief literature search, not a full review.

| Code | Pose | Human limit | Counted as impossible |
|---|---|---|---|
| K | Knee bends backwards (shin goes forward of the thigh line, relative to the toes) | over 15 deg is called pathological | 25 deg or more |
| N | Head turned relative to the chest | total range 146 +/- 13 deg, so about 75 each side, 95 at the extreme | 120 deg or more |
| T | Chest turned relative to the pelvis | about 50 deg | 100 deg or more |
| F | Chest turned relative to both feet | trunk, hip and shin rotation together about 120 | 150 deg or more |
| O | Anything else a human joint cannot do (elbow backwards, limb through the body, limb detached) | - | judged, and labelled as judged |

Large splits, high kicks, deep bends and awkward balance are within human range and do not count.

## Two searches, because each misses different things

**S1, automatic, every frame.** Signs only, from the network points, over all tracked frames (not only usable bouts):
K: projected backward bend >= 15 deg, foot seen side-on (toe-to-heel offset across the shin >= 0.08 H), 2 or more frames in a row.
T: shoulder order and hip order reversed (|shoulder width| >= 0.08 H, |hip width| >= 0.05 H), 3 or more frames.
N: ear order and shoulder order reversed (|ear width| >= 0.03 H, |shoulder width| >= 0.08 H), 3 or more frames.
Scores >= 0.35 on every joint used. Low thresholds on purpose: this is a screen, not a result.
**Known weakness: the network was trained on people and may redraw an impossible pose as a possible one.** So S1 alone cannot support "none found".

**S2, by eye, every 4th frame (6 per second), both players, whole match.** Independent AI raters, not people, see strips of six crops (one second). Gaps in
tracking are filled with an interpolated box. Raters list any crop that looks like K, N, T, F or O and say how sure they are.
They are told the codes and that most strips contain nothing. They are not told the hypotheses or S1 results.
Computer-drawn figures with known poses, half impossible and half normal, are mixed in to measure how many raters catch and how often they raise a false alarm.
Drawn figures are clearer than the footage, so their catch rate is an upper bound.

A pose shorter than about 0.17 s can fall between S2 samples.

## Confirming a candidate

Every S1 run and every S2 entry is looked at in full resolution with the frames around it. It is confirmed only if all hold:

1. The pose passes the limit in the table by hand marks, after subtracting the 90th-percentile error (knee angle 9.5 deg), or unmistakably for N, T, F.
2. It lasts 3 or more consecutive frames.
3. It is not explained by: the other player's limb, left and right legs mixed up, motion blur, viewpoint, cloth or a slipped costume part.
4. Two fresh raters, who are not told what was suspected, describe it the same way.

Everything rejected is listed with its reason. Strength for a confirmed find: judged, at most "moderate" for a single event, because one event can be a compression or blur fault.
