# Analysis plan

Written 2027-01-01, before any spectrogram of the match was inspected and before any audio-motion
statistic was computed. Only container metadata, overall RMS/peak per 4 s, a long-term average
spectrum, channel correlation and a silent contact sheet (one frame per 2 s) had been seen.
The SHA-256 and UTC time of this file are recorded in `results/freeze.json`. Any later change is
listed under "Deviations" at the bottom, never silently edited in.

## Data split

| Set | Match time | Use |
|---|---|---|
| Discovery (D) | 0 - 89 s | exploration, parameter choice, clustering, template building |
| Validation (V) | 89 - 177.8 s | frozen tests only. No spectrogram viewed before the code is frozen |
| End card | 177.8 - 184.2 s | silence / noise-floor reference |

Two V passages (133-140 s, 169-174 s) were used by the earlier study in this repository. V results are
therefore also reported with them removed.

## Hypotheses

H1 physical robots making the sounds. H2 people in passive rigid suits. H3 people in powered or
articulated suits. H4 ordinary football and environmental sound heard as mechanical. H5 added or edited
sound. **Added nuisance hypothesis H0c:** sound made by the camera operator or camera rig. The operator's
shadow is visible, the operator moves quickly, and a gimbal contains electric motors. H0c can imitate
footsteps, breathing, handling rattles and motor whine, so it is tested directly.

## Independence rules

* Motion comes from a pose network and background registration run on a video file with no audio stream.
* Acoustic events are detected and clustered from audio alone. Cluster names are given from acoustic
  features before any motion comparison.
* A sound is called "ringing" only if it has narrow decaying modes (Q >= 15 in at least one mode, above the
  local noise). High-frequency content alone never qualifies. "Metallic" is an interpretation, not a class.

## Confirmatory tests (on V, parameters frozen on D)

Null for all timing tests: circular shifts of the motion series against the audio, shift drawn from
>= 3 s to (length - 3 s). This preserves the autocorrelation of both series. 5,000 shifts unless the exact
set is smaller. Allowed lag window, fixed from physics: sound arrives 0-50 ms after the visible event for
sources up to 17 m away, plus +/- 1 video frame (42 ms). Hence **-42 to +92 ms**. No lag is fitted.

| ID | Question | Statistic |
|---|---|---|
| C1 | Are transients locked to foot contact? | mean onset strength (robust z) in the lag window after contacts |
| C2 | Do transients follow limb speed without contact? | Spearman rho between joint-speed envelope and transient rate, with all frames within 150 ms of any contact or ball strike masked |
| C3 | Speed-tracking motor tone | order spectrum: mean whitened log power along f(t) = k x joint speed(t), maximised over k (200 - 20,000 Hz per rad/s-normalised unit, log grid) and over joints. Max-statistic null corrects for every k and joint |
| C4 | Is a fixed tone modulated by motion? | Spearman rho between tonal-line level and joint speed, max over lines |
| C5 | Do sounds follow the players in stereo? | Spearman rho between event ILD / ITD and image azimuth of the nearest moving player |
| C6 | Level versus distance | Spearman rho between event level and apparent player height |
| C7 | Operator confound | as C1, with camera-bob footfall estimates instead of player contacts |

Family-wise alpha = 0.05 with Holm correction across C1-C7. Effect sizes with block-bootstrap 95% intervals
(4 s blocks). Tests are repeated per player and per 4 equal gameplay intervals for replication.

## Controls

* Negative: wrong-section pairing (D motion with V audio and the reverse), time-reversed motion,
  contacts replaced with uniformly random times.
* Positive: synthetic motor tones that really follow the measured joint speed, synthetic ringing impacts at
  measured contacts and mid-swing, and recorded breathing, each added to the actual audio after the same AAC
  coding at a ladder of levels. Report the level at which each test reaches 80% power. **A null result
  is only reported as evidence of absence above that level.**

## Manipulation checks

Repeated identical samples (normalised cross-correlation of all event pairs against same-length background
pairs), noise-floor steps, bandwidth changes, double-AAC traces, clipping, gain riding, timer-overlay
continuity, channel swaps. Absence of traces will not be reported as proof of authenticity.

## References

Independent recordings from different publishers, provenance logged. Comparisons use level- and
bandwidth-matched features. If a classifier is used at all, evaluation is leave-one-source-out.
With few sources it is descriptive only.

## Evidence scale

Likelihood-ratio language: inconclusive (LR about 1-3), weak (3-10), moderate (10-30), strong (30-100),
very strong (> 100). Where a likelihood cannot be estimated the rank is a judgement and is labelled so.

## Deviations

None at the first freeze. The following were made on D or on silent video only, **before any V audio was analysed**,
and hashed at stage `before-validation` in `results/freeze.json`.

1. **Ringing statistic replaced.** The first version (surrogate noise bursts) flagged 64% of plain background. It was discarded.
   The replacement compares events with synthetic noise bursts placed in the same background and AAC-coded.
2. **Foot-contact detector replaced.** The first version used distant background registration and agreed with the earlier manual
   marks at chance (21 of 66, 20.1 expected). Foot speed is now measured against turf tracked next to each foot.
   Held-out eye labels: recall 6/7, precision 6/7.
3. **C1/C7 lag window** changed from -42..+92 ms to **-96..+70 ms**, because eye labels show the detector fires 0.9 frame late on
   average (SD 1.4 frames). Derived from silent labels, not from audio.
4. **C3 grid** set to 20-5,000 Hz per rad/s (gear ratio x pole pairs / 2 pi, and tooth-mesh orders). The planned upper range
   would put every fast joint beyond the 15.5 kHz audio bandwidth. 300 permutations instead of 5,000, for run time.
5. **C5 uses level difference only.** The microphones are about 2 cm apart, so time differences are at most ~50 us.
6. **C8 added.** A steady tone pair near 6.25 / 6.52 kHz was found in D. Models for a source fixed in the world and for a source
   on the players were fitted on D. C8 scores both on V without refitting.
7. **Power.** Positive controls are run per planted source, not as a full 80% ladder for every test.

## Added after the held-out half was opened

Everything above this heading is the frozen text. Its SHA-256 is the `before-validation` entry for this file in `results/freeze.json`.
All test code listed there is unchanged, except `sensitivity.py`, which tests planted signals only.

1. **Line search range.** The search over 89 to 177.8 s was invalid, because the fade-out upset the background estimate. It was rerun on 89 to 175 s.
2. **Sensitivity.** The first planted-signal runs used the true pairing of sound and motion, so a real effect could have helped. They were discarded.
   The reported runs first shift the motion to a wrong time. Weaker clicks and louder motor tones were added.
3. **Promised checks.** V without the two earlier passages, reversed motion, and C5 and C6 per quarter are in `robustness.py`. C5 and C6 were not split by player,
   because most impacts cannot be assigned to one.
4. **Exploratory additions.** Tone partials, loudness and direction (`tone_*.py`, `lines_check.py`), player overlap (`proximity.py`), player signature, cepstrum and band decay
   (`signature.py`), swing average (`swings.py`), falling chirps (`chirps.py`), arms and trunk (`upper.py`), breathing (`breath.py`), voices (`voice.py`) and references (`references.py`, `human_football.py`).
   The overlap idea came from viewing the 32 loudest impacts.
5. **References.** Most planned YouTube references could not be downloaded. There is no costume or armour recording, the only human football clips
   found were too distant to compare, and no classifier was trained.
6. **C7, first half.** An early value (p = 0.40) came from test code that was edited before the freeze. The frozen code gives p = 0.58, which is the value reported.
7. **Evidence scale.** No likelihood ratio could be estimated, so all ranks are judgements.
