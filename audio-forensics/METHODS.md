# Methods

Plan, hypotheses and the seven planned tests: [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md). Results: [RESULTS.md](RESULTS.md).

## Source recording

| Item | Value |
|---|---|
| File | published match video, X post 2138683271575994818 |
| SHA-256 | `c2b4db1e498b8b04ce0a6270a8ad54b3662ad28c4e47055f07313b57e15b1bf9` |
| Video | H.264, 3840 x 2026, 24 fps, 4,421 frames, 184.208 s |
| Audio | AAC-LC stereo, 48 kHz, 128 kb/s, 184.213 s |
| Start times | 0 for both streams |
| Decoded WAV | 32-bit float, SHA-256 starts `e52279d290d9a60e` |

The audio was decoded once, at its own sample rate, and never filtered or normalised before measurement. The file is
a platform copy, not the camera original. It is not stored here.

**What the audio format allows.** The sound is true stereo (channel correlation 0.4 to 0.85 over 4 s blocks). Nothing is
left above about 15.5 kHz. Peaks reach 0.77 of full scale and nothing clips. The two microphones behave as if about 2 cm
apart, so arrival-time differences stay within about 50 microseconds. GCC-PHAT was run on every impact and is listed in the
inventory, but it cannot place a source. Level difference between the channels can, roughly.

## Splitting the recording

0 to 89 s was used to build and tune everything. 89 to 177.8 s was held out. The plan was hashed before any spectrogram of the
match was viewed. The test code, the motion data and the fitted tone-origin models were hashed before the held-out audio was
analysed (`results/freeze.json`). Everything written after that point is marked exploratory.

## Motion, from silent video only

1. `pose.py`: 26 body points per player on a video copy with no audio track (YOLOX-m and RTMPose-m).
2. `camera.py`: camera movement between frames, from background points.
3. `tracks.py`: links the two players and measures hip, knee and ankle angles and angular speeds. Spectators are removed.
   Speeds over 30 rad/s are dropped as tracking jumps.
4. `ground.py`, `contacts.py`: foot speed against the turf beside that foot, then foot contacts.

Players were tracked in 93% and 92% of frames. Joint speeds exist for about 90% of frames. The contact detector found 605
contacts. Against 7 contacts labelled by eye and not used for tuning, it found 6 and raised 1 false alarm. It fires 0.9 frame
late on average (SD 1.4). An earlier version agreed with marks made by eye only at chance, and was replaced.

## Sound events

`events.py` looks for sudden rises across 300 Hz to 15 kHz, using a rolling 2 s background. It found 419. Each one has level, attack,
decay, centroid, bandwidth, rolloff, flatness, level difference and time difference in `results/events.csv`. Of these, 320 stand at
least 8 dB over the local background and are called impacts.

A sound is only called ringing if it has a narrow line that outlasts the hit and repeats across events. High frequency alone never counts.

## Lining up sound and picture

Both streams start at zero, so no offset was fitted. The allowed window comes from physics and from the contact detector's measured delay:
sound takes 0 to 50 ms to arrive, and the detector is late by a known amount. That gives -96 to +70 ms around each detected contact. No other delay was tried.

Chance levels come from shifting the motion against the sound by a random amount of at least 3 s. This keeps the rhythm of both. Confidence
intervals resample 4 s or 6 s blocks, because neighbouring moments are not independent. The seven planned tests are corrected together (Holm).

## Looking for motors

* **Joint tracking (C3).** A motor geared to a joint makes a tone at a fixed multiple of joint speed. For 12 leg joints and 110 multiples
  from 20 to 5,000 Hz per rad/s, the sound level along that moving frequency is compared with 300 shifted versions. The reported
  limit already accounts for trying every joint and multiple. `upper.py` repeats this for elbows, shoulders and trunk (exploratory).
* **Line search.** `glides.py` looks for any steady or sliding tone lasting 150 ms, without using motion.
* **Swing average.** `swings.py` averages the sound around 89 fast knee swings with no detected contact within 150 ms.
* **Steady tone.** `ridge.py` tracks the tone pair near 6.3 and 6.5 kHz. `lines_check.py` rescales the spectrum by the
  tracked speed, so that lines from one shaft fall on whole numbers.
* **Falling chirps.** `chirps.py` is a matched filter for short falling sweeps.

## Controls

* **Planted signals.** Fake clicks and fake motor tones that follow the measured motion were added to the real sound and AAC-coded. For the
  reported figures the motion was first shifted to a wrong time, so a real effect could not help. An earlier version without that step
  overstated sensitivity and was discarded. With nothing planted, the click tests fired in 1 of 24 runs each.
* **Wrong pairing.** Motion moved by 60 s, and motion played backwards.
* **Random contact times.**
* **Ringing.** Three shared resonances planted in the background were recovered at the right frequencies.
* **Breathing.** Breaths from other recordings were planted at known levels.
* **Voices.** `voice.py` looks for evenly spaced harmonics between 85 and 630 Hz pitch. 20 short calls made with the computer's speech voices were planted at known levels. Real shouts may be easier or harder to catch.

## Looking for editing

`manip.py` checks for reused samples, looped ambience, clipping, jumps in the noise floor and traces of an earlier AAC encode.
It also checks that the on-screen timer steps evenly.

## Running it

```bash
python -m venv .venv
```

```bash
.venv/bin/pip install -r audio-forensics/requirements.txt
```

```bash
audio-forensics/scripts/run_all.sh .venv/bin/python /path/to/match.mp4 /path/to/workdir
```

It needs `ffmpeg` and about 8 CPU cores. Add `pose` at the end to redo the motion measurements as well.

It does not rebuild three things, because they need recordings that are not stored here or a choice of moment:

* `references.py in.wav t0 t1 label out.json` measures one comparison recording.
* `human_football.py` and `voice.py` compare the match with the football clips listed in [REFERENCES.md](REFERENCES.md).
* `clip.py match.wav video.mp4 t0 t1 name "caption"` makes one annotated clip. The clips here cover 16.2-22.4 s, 123.6-127.6 s, 45.2-47.4 s, 81-86 s and 103.0-105.2 s.

**Rebuild check.** The whole chain was rerun once from the original file, apart from the motion measurements. Every saved number came out the same except one. The first-half C7 value had been saved before the
last edit to the test code, and the reports now use the rebuilt value.
