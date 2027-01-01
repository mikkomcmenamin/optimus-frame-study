# Results

Jump to: [planned tests](#the-seven-planned-tests) · [clanks](#the-clanks) · [motors](#the-search-for-motors) · [steady tone](#the-steady-machine-tone) · [location](#where-the-sounds-come-from) · [people](#breathing-and-other-human-sounds) · [editing](#signs-of-editing) · [the ten questions](#the-ten-questions)

"First half" is 0 to 89 s, used to build the tests. "Held-out half" is 89 to 177.8 s, tested once with everything fixed.
ρ is a rank correlation: 0 means unrelated, 1 means perfectly in step.

## The seven planned tests

![Seven planned tests](figures/tests.png)

| Test | First half | Held-out half | Passes after correction |
|---|---|---|---|
| C1 Clicks at foot contacts | +2.2%, p = 0.16 | +0.6% [−4.9, +6.1], p = 0.38 | no |
| C2 Clicks follow limb speed away from contacts | ρ 0.06, p = 0.16 | ρ 0.00 [−0.17, 0.19], p = 0.47 | no |
| C3 Motor tone follows a leg joint | 3.3 SD, limit 3.9, p = 0.41 | 3.6 SD, limit 3.9, p = 0.17 | no |
| C4 Steady tone changes with motion (best of three, p tripled) | ρ 0.07, p = 0.8 | ρ 0.25 [0.10, 0.37], p = 0.02 | no (0.11) |
| C5 Impact side follows the players | ρ 0.28, p = 0.008 | ρ 0.35 [0.00, 0.61], p = 0.0007 | **yes** |
| C6 Impact loudness follows player distance | ρ 0.51, p = 0.0007 | ρ 0.38 [0.09, 0.61], p = 0.0007 | **yes** |
| C7 Clicks at the camera operator's steps | p = 0.58 | p = 1.0 | no |

An eighth test, fitted on the first half, asked where the steady tone comes from. Neither a fixed position in the scene (r = 0.03)
nor the players (r = −0.10) predicted it in the held-out half.

**Checks on the two that pass.** Both vanish when the motion is moved by 60 s (C5 p = 0.10 and 0.57, C6 p = 0.94 and 1.0) or played backwards
(all p > 0.35). Without the two held-out passages used by the earlier study, C5 holds (ρ 0.38, p = 0.0013) and C6 weakens (ρ 0.38, p = 0.02).
Cut into eight sections of 22 s, C5 reaches p < 0.05 in five and C6 in four.

## The clanks

![Close-ups of six impacts](figures/impacts.png)

**Measured**

* 320 impacts stand at least 8 dB over the background, about 1.8 per second. All 419 detected sounds are in [events.csv](results/events.csv).
* A typical impact is centred near 1.5 kHz and drops 20 dB in about 9 ms. In the 40 clearest, every band from 500 Hz to 11 kHz falls 10 dB in about 4 to 7 ms.
* No resonance repeats across impacts in the first half (p = 0.06). Planted resonances were found at the right pitch (p = 0.0025).
* In the held-out half two weak lines appeared, at 504 and 1,219 Hz (1.8 and 1.3 times the smooth level, against 4 to 6 for planted ones). Both are equally strong just before the impacts,
  so they belong to the background.
* Impacts attributed to one player cannot be told from the other's: 48% correct, where guessing gives 50% (88 impacts, p = 0.70).
* Impacts show slightly more comb-like spectra than background (13% above the 95th percentile, 5% expected), with no common spacing.

**When they happen** (exploratory)

![Impacts and player overlap](figures/contact.png)

* Impacts come 1.7 times as often when the players overlap in the picture: 2.5 per second against 1.5 (95% interval 1.2 to 2.2, p = 0.0002).
  Each half shows it alone: 1.8 times (p = 0.003) and 1.6 times (p = 0.03). The strictest overlap setting, 2% of body height, gives only 1.2 times (p = 0.13).
* Among the loudest quarter, 54% fall during overlap, against 15% of the rest.
* In the 32 loudest, by eye, bodies touch or overlap in 30 and the ball is at a foot in 18.
* Impacts are no more frequent in busy play than in calm play: 1.7 per second against 1.9 (p = 0.77).
* 45% of impacts have a detected foot contact at the same moment. Luck alone gives 46% (95% range 41 to 51%), so a "contact seen" mark does not mean the foot made the sound.
* Near the camera, foot contacts come with slightly more sharp sound: +7.9% (p = 0.014) and +7.8% (p = 0.013) for the nearer half of contacts in each half of the match.
  Combined p is 0.002, or 0.014 after allowing for the eight subgroups examined. Planted clicks gave a similar rise when a quarter to a half of contacts clicked. Far contacts show nothing.

**Interpretation.** The prominent clanks are mostly not footsteps. They cluster where players contest the ball, and behave like short, heavily damped knocks.
That fits hard shells, shoes and a ball hitting each other. It does not show metal, and it does not show what is inside the shell.

## The search for motors

![Joint tracking](figures/motor.png)

**Measured**

* No tone follows any of 12 leg joints at any of 110 speed ratios, in either half.
* The same test on elbows, shoulders and trunk also found nothing (3.2 and 3.5 SD, limits 3.7 and 3.9; exploratory).
* Averaging 89 fast knee swings with no detected foot contact nearby shows no extra tone (strongest 0.8 dB, chance limit 1.2 dB).
* The general search found no tone below 9 kHz that slides by 4 kHz per second or more for 150 ms.
* Short falling chirps, about 6.5 to 5 kHz, come in sets of three roughly 0.12 s apart (21.1, 27.5, 31.2, 36.3, 38.5 s). They do not go with joint or knee speed (p = 0.41 and 0.54, 12 chirps).
  The pattern is like birdsong and unlike a leg. At least a few more, fainter ones are visible.

![Sensitivity](figures/power.png)

**How loud would a motor have to be?** Planted motor tones were noticed in 92% of runs at 9 dB over the local background, 50% at 3 dB and 25% at −9 dB. At 9 dB and above, the
correct speed ratio was named in about 6 of 10. The swing average needs about 12 dB.

**Interpretation.** There is no audible joint motor in this recording. A quieter one could be there. This neither supports nor excludes robots.

## The steady machine tone

![The steady machine tone](figures/tone.png)

**Measured**

* A pair of lines sits near 6.25 and 6.52 kHz, clearly visible in about a fifth of the match. Their ratio is 1.0429, steady to 0.0006.
* After rescaling by the tracked speed, lines fall on whole multiples of about 89 turns per second (5,360 rpm): 4, 6, 8, 10, 12, 14, 16, 20, 24, 70, 71 and 73 in the first half,
  and 10, 12, 70, 71 and 73 again in the held-out half. Even multiples dominate at the low end.
* The speed stays within about 3% of its mean. Joint speeds range from near 0 to over 15 rad/s.
* Lower lines of the same machine, at 6 to 20 times the shaft speed, can be seen around 82 to 83 s.
* Its phase between the microphones is scattered, so it is not fixed to the camera rig.
* It gets louder as the players get closer, by 4.8 dB per halving of distance [0.9, 8.6]. A source on a player should give about 6. Planted tones of constant level gave 0.1 to 2.3.
* Its pitch has a weak link to the fastest joint: ρ 0.17 over the whole match, p = 0.06, and p = 0.11 after allowing for camera motion and distance.
* A stereo direction test was uninformative, because its own control (impacts in the same band) also failed.

**Interpretation.** One real rotating machine is audible. Its near-constant speed fits a fan, pump, propeller or tool, and does not fit a joint actuator, which has to stop and reverse.
It could be a cooling fan or pump on a player, a drone, or equipment beside the pitch. The recording does not settle which.

## Where the sounds come from

![Side and distance of impacts](figures/stereo.png)

**Measured.** Impacts are louder in the channel on the players' side, and louder when players are nearer: 5.9 dB per halving of distance [3.1, 8.4], where about 6 dB is expected for a small source in the open.

**Interpretation.** As a group, the impacts come from the area where the players and ball are, not from the operator or the crowd. The link is modest. Single sounds cannot be assigned to a player, and
the players cannot be separated from the ball.

## Breathing and other human sounds

The best match to breathing (130.5 s) is not convincing. The detector is weak: of breaths planted 3 dB **above** the background it found 14%, and at 9 dB 29%. So the absence of breathing
says nothing. Fabric noise could not be separated from wind.

No clear voice was found either (exploratory, [numbers](results/voice.json)). The one long voice-like stretch, 82.1 to 83.3 s, is the steady machine: its lines sit at 6, 10, 14, 16 and 20 times the shaft speed.
Four others last under 0.1 s and barely pass the limit. A half-second call at 40.5 s, near 1.4 and 2.7 kHz, comes from a spectator or a bird. The voice test caught 47% of planted calls at 3 dB over the
background and 68% at 15 dB, so one shout could be missed but frequent loud calling would probably not. The same test found at most one voice per clip in the three ordinary football clips, so silence is not special to this match.

**Interpretation.** No human sound can be pinned on the players. That fits robots. It also fits people who do not talk, inside headgear, recorded from several metres away in wind.

## Signs of editing

* No sound is reused. The closest pair correlates 0.74 (45.77 and 45.88 s), where a copy should exceed 0.9. A third, similar one follows at 46.68 s, while one player taps the ball.
* No looped ambience (best 0.18), no clipping, one AAC frame grid and no trace of an earlier AAC encode.
* Two edits are plain: a fade-out at 175.6 to 177.4 s, and the score and timer graphic. The timer steps every 24 frames.

**Interpretation.** Nothing points to added effects. A careful sound mix made before the single export would leave none of these traces, so this is not proof that the sound is untouched.

## Against other recordings

![Reference recordings](figures/references.png)

The same search finds 17 to 22 sliding tones per minute in three ASIMO recordings and none in a single harmonic-drive actuator test, against 0 to 1 in the match. The ASIMO films contain music
and narration, so this is not a fair comparison.

Three short clips of ordinary football were also measured ([numbers](results/human_football.json)). Their impacts are centred near 0.9 to 1.1 kHz, against 1.5 kHz in the match, and only one clip comes close to the
match's rate. All three were filmed from the far side of a pitch, and two have little sound above 7 kHz. Distance alone could explain the difference, so they settle nothing.
See [REFERENCES.md](REFERENCES.md) for what was not available.

## The ten questions

Ranks describe the strength of evidence for the answer given. They are judgements, for the reasons in [LIMITATIONS.md](LIMITATIONS.md).

### 1. Are there objectively measurable metallic or mechanical signatures?
* **Observed:** a pair of lines and up to ten other partials locked to one shaft speed. 320 short impacts with no repeating ring.
* **Interpretation:** a rotating machine is audible. Nothing shows that the impacts are metallic.
* **Rank: very strong** for a machine, because independent partials agree in both halves. **Inconclusive** for metal impacts.

### 2. Do these signatures repeat consistently?
* **Observed:** the machine tone keeps the same ratios for the whole match. Impacts share no resonance and carry no player signature.
* **Interpretation:** the machine is one source. The impacts are varied knocks.
* **Rank: strong.** The tone repeats in held-out data, and the impact test could find planted repeats.

### 3. Do they synchronise with visible mechanical movements?
* **Observed:** not with foot contacts overall, and not with limb speed. A small rise at near foot contacts. 1.7 times more impacts when players overlap.
* **Interpretation:** sounds go with contests, and faintly with close footsteps. They do not go with limb motion as such.
* **Rank: moderate** for contests, which hold in both halves but were found by looking. **Weak** for close footsteps.

### 4. Are speed-dependent motor or transmission signatures present?
* **Observed:** none found by three methods. Reliable detection starts at about 9 dB over background.
* **Interpretation:** no loud joint motor. A quiet one cannot be excluded.
* **Rank: moderate** against loud motors. **Inconclusive** on whether motors exist.

### 5. Do sounds spatially follow the visible players?
* **Observed:** impact side and loudness follow the players in both halves, and not when sound and motion are mismatched.
* **Interpretation:** the impacts as a group come from the play.
* **Rank: strong** for impacts as a group. Not very strong, because the links are modest (ρ about 0.35) and one interval touches zero. **Inconclusive** for the machine tone.

### 6. Can ordinary soccer interactions explain the sounds?
* **Observed:** impacts are short knocks, mostly at ball contests. In three clips of ordinary football they are fewer and duller, but those clips were filmed from far away.
* **Interpretation:** the timing fits football. The sound probably does not fit players in ordinary kit, who would be expected to give soft thuds, scuffs and voices rather than about two hard
  knocks a second. Hard-shelled bodies playing football fit better, whatever is inside them. The machine tone needs a machine somewhere nearby.
* **Rank: weak** against ordinary kit, because no usable comparison exists. **Moderate** that football between hard-shelled bodies explains the impacts.

### 7. Can a passive robotic costume explain the sounds?
* **Observed:** no measured impact property requires a motor, a gearbox or metal.
* **Interpretation:** yes for the impacts. The machine tone would then need another source, such as a drone, or a fan in the suit.
* **Rank: moderate.** Nothing contradicts it, but no recording of a costume was tested.

### 8. Is there evidence of audio manipulation or added effects?
* **Observed:** a fade-out and a graphic. No copies, loops, second AAC encode or mismatch in direction.
* **Interpretation:** the impacts tracking the players' side and distance argues for sound recorded on the spot, or for very careful mixing.
* **Rank: weak** against added effects. Traces can be absent from edited sound.

### 9. How much independent evidence does the audio give for the robot hypothesis?
* **Observed:** hard knocks at contests, a machine at nearly constant speed, and no confirmed human sound.
* **Interpretation:** together these count against two people in ordinary kit. They fit robots, and they also fit people in hard suits with a cooling fan, or with a drone nearby. Between a robot and a suit they lean
  slightly toward robots at most, and only if the machine is on a player. Its loudness hints at that, but both tests of where it comes from failed.
* **Rank: weak at best.** The clanks are expected under both explanations, the missing breathing is uninformative, and the machine has no established source.

### 10. What is the single strongest reproducible audiovisual finding?
* **Observed:** impact loudness and stereo side follow the players' distance and position (held-out ρ 0.38 and 0.35, each p = 0.0007).
* **Interpretation:** the clanks are real events in the scene, where the players are. That says where they come from, not what makes them.
* **Rank: strong.**
