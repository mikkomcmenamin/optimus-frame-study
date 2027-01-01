# Limitations

**The biggest one: nothing like-for-like to compare with.** No recording of people in rigid costumes or of a modern humanoid robot was available. Three clips of ordinary
football were found, all filmed from too far away to compare. Statements about what those would sound like are
judgement, not measurement. See [REFERENCES.md](REFERENCES.md).

## The recording

* It is one continuous match from one camera, published by the company whose product it shows. Two halves of one recording are not independent recordings.
* It is a compressed platform copy. AAC removes quiet detail next to loud sounds, and nothing above about 15.5 kHz survives.
* Wind, crowd noise and the running camera operator share the same microphones. Automatic gain and noise reduction may have been applied and cannot be
  ruled out.
* The microphones are too close together to place a sound by arrival time. Direction rests on level differences only, and both players are often in the same direction.

## The motion measurements

* Joint speeds come from a 2D view. Movement toward the camera is underestimated.
* 24 frames per second blurs fast swings. A tone that follows a joint for only 50 ms would be hard to match.
* The contact detector was checked against only 7 held-out labels from one annotator (the AI analyst). Roughly one contact in seven is missed or false.
* Ball contacts were not tracked automatically. Ball involvement was judged by eye for the 32 loudest impacts only, without blinding.
* "Players overlap" means their outlines meet in the image at similar apparent size. It does not prove touch.

## What the tests could miss

| Signal | Found reliably from | Could hide below |
|---|---|---|
| Clicks at a quarter of all foot contacts | 8 dB over background | about 2 dB |
| Clicks in every fast swing | 8 dB | about 2 dB |
| Clicks in a quarter of fast swings | never (17% at 14 dB) | any level tested |
| Motor tone following a leg joint | 9 dB | 3 dB (50% found) |
| Breathing | never (29% at 9 dB) | any level tested |
| One short call or shout | never (68% at 15 dB) | any level tested |

* Motor tones were assumed to be proportional to joint speed. A motor with constant switching noise, a clutch or a pitch above 15 kHz would not be found.
* The quiet-motor case matters. Modern actuators outdoors, several metres from the microphone and in wind, may well stay under 9 dB.
  **Finding no motor does not show there is no motor.**

## The statistics

* Seven tests were planned and corrected together. Everything else is exploratory. That includes the near-contact, overlap, swing-average,
  chirp and tone-origin work, and its p-values are uncorrected unless stated.
* The smallest p-value possible for the two location tests was 0.0007, because 1,500 shifts were used.
* The stereo result has a confidence interval that touches zero (0.00 to 0.61) when 4 s blocks are resampled.
* The loudness result weakens (p = 0.02) when two held-out passages used by the earlier study in this repository are removed.
* Evidence ranks are judgements. No defensible likelihood ratio could be calculated, because the chance of each sound under "person in a suit"
  or "robot" is unknown.
* The plan was hashed locally, not registered with a third party.
