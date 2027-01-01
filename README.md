# Tesla Optimus Gen 3 · Robots or people in suits?

**Our conclusion: they’re robots.** The open elbow of a player sprinting on the pitch shows what look like joint parts, and bright spots at the players’ waists fit the narrow bare joint of an uncovered robot. This is our reading, not proof. A person in a rigid costume is the next most likely explanation, and a soft suit the least.

| Clue | What the footage shows | Points to |
|---|---|---|
| [Elbows](#what-do-the-elbows-show) | Separate parts inside an open elbow, on a player on the pitch | Robots, moderately |
| [Waists](#what-do-the-waists-show) | A dark strip between two bright spots, about as wide as a bare robot joint | Robots, weakly |
| [Clanks](#what-does-the-sound-show) | Short, hard knocks from where the players are, more often when they contest the ball | Hard shells, on a robot or a costume |
| [Motors, voices, breathing](#what-does-the-sound-show) | None found, but quiet ones would be missed | Neither |
| [Movement](#does-the-movement-help) | Nothing beyond human limits | Neither |

Tesla published both videos on 31 December 2026. Neither establishes whether an operator controlled the players.

[Elbow report](movement/ELBOW.md) · [Sound report](audio-forensics/README.md) · [Movement report](movement/README.md) · [Methods and reproduction](METHODS.md) · [Get the footage](#get-the-footage)

## What do the elbows show?

![Open elbows in the showcase video, and the different elbow of the uncovered gold robot](movement/figures/elbow_showcase.jpg)

At [1:02 in the showcase](https://www.youtube.com/watch?v=QdqXwaX1sqg&t=62s), a sprinting player’s open elbow shows a strut, a dark space and a curved row of evenly spaced bright dots. Indoor figures of the same design show similar parts. Loose cloth or a plain sleeve would not look like this, so a soft suit is unlikely.

**Both players have the opening.** Two AI readers separately checked 48 views of bent elbows in the [soccer recording](https://x.com/Tesla/status/2138683271575994818). Both saw an opening with something inside in the same 13 views, covering both arms of both players. Most other views show the closed side of the cover.

**A rigid costume remains possible.** It could have imitation parts there, and nobody has shown that there is too little room for a person’s arm. These frames were judged by eye, and the sprint may be a different take from the soccer recording. See the [elbow report](movement/ELBOW.md).

## What do the waists show?

![Two selected waist views and a separate uncovered joint. Arrows mark bright areas.](results/Waist-comparison.png)

Two bright spots move with the waist in the [outdoor front view](https://www.youtube.com/watch?v=QdqXwaX1sqg&t=6s) and the [indoor rear view](https://www.youtube.com/watch?v=QdqXwaX1sqg&t=142s). The exposed joint in the [hallway shot](https://www.youtube.com/watch?v=QdqXwaX1sqg&t=17s) leaves little apparent room for a wearer. A cut separates that shot from the covered players.

**The hallway robot looks like an older model.** Its elbow differs from the players’ and resembles the robot in [Tesla’s October 2025 video](https://x.com/Tesla/status/1975186370475012380). The players’ waists may be built differently, which weakens this comparison.

![Dark strip width in 11 consecutive frames of each covered view, and the width of the bare joint](results/waist-widths.png)

| View | Frames with a reading | Dark strip / body width | All rows and thresholds |
|---|---:|---:|---|
| Outdoor, covered | 11 of 11 | 31–41% | 145 of 220 readings, 28–50% |
| Indoor, covered | 2 of 11 | 30% and 38% | 45 of 220 readings, 26–58% |
| Hallway, bare joint | 8 of 11 | 32–37% of the hips, 40–47% of the torso | Gap read directly, [20 of 33 rows](results/joint.csv) |

**The widths overlap, but this is a weak test.** The result depends on whether the bare joint is compared with the hips or the torso, and the fabric hides which one applies. The indoor view gives a reading in only two neighboring frames, so neither value is reliable. See [every frame](results/widths.csv) and the [settings for the two pictured frames](results/profiles.csv).

The detector does not recognize a joint. On the bare one it often stops at a sheen on the surface instead of the visible gap. The spots also outshine the bands just above and below them in [all 22 frames](results/neighbors.csv), but that only confirms the tracking, because the tracking points were placed on the spots.

The detector also finds a dark strip between two light markings on an [opaque synthetic surface](test_study.py). It cannot distinguish reflected light from light passing through a gap. No continuous background detail was visible through the spots.

## What does the sound show?

![Impacts are louder on the side where the players are, and louder when the players are nearer](audio-forensics/figures/stereo.png)

**The clanks come from where the players are.** In the [soccer recording](https://x.com/Tesla/status/2138683271575994818), impacts are louder on the players’ side and when the players are nearer. This held in the half of the match kept aside for testing, and disappeared when sound and picture were deliberately mismatched. No trace of added effects was found, although a careful mix would leave none.

**They are hard knocks, mostly not footsteps.** The recording has 320 clear impacts, about 1.8 per second, and a typical one fades in about a hundredth of a second. They come 1.7 times as often when the players overlap in the picture. Hard shells hitting each other fit this. Ordinary football kit probably does not, but there was no fair recording to compare with.

**No leg motor, voice or breathing was found.** That favors neither side, because a quiet motor and most breaths would be missed. One machine is audible at a nearly constant 5,360 rpm. A leg motor has to stop and reverse, so this is something else, such as a fan or a drone. Its source is unknown.

**The clanks do not line up with foot plants.** Across the whole match, foot contacts came with no clear rise in sharp sound, apart from a slight one close to the camera. An earlier test of 66 foot plants marked by eye found a sharp sound within 50 ms of 35 of them, against 31.8 expected by chance ([details](METHODS.md#sound)).

See the [sound report](audio-forensics/README.md), [all results](audio-forensics/RESULTS.md) and [every detected sound](audio-forensics/results/events.csv).

## Does the movement help?

**No, not with this footage alone.** Robots and people in rigid suits would give the same results at the precision the video allows. A search of 7,899 tracked player positions, and of 1,971 images by eye, found no pose beyond human limits. That favors neither side. See the [movement report](movement/README.md).

## How much footage is shared?

The [YouTube showcase](https://www.youtube.com/watch?v=QdqXwaX1sqg) rearranges [seven shots](results/matches.csv) from the longer recording, totaling **471 frames, or 19.64 seconds**. The two videos therefore provide no independent confirmation of those shots.

The [hard-cut detector](results/cuts.csv) flagged 49 transitions in the showcase and only the end card at 2:57.83 in the match. It can miss hidden edits, speed changes and compositing.

## Get the footage

The videos are not included here. The soccer recording on X is the only source for the sound analysis. The YouTube showcase is the source for the waist measurements. With [yt-dlp](https://github.com/yt-dlp/yt-dlp), these commands request the exact versions used.

Soccer recording, about 516 MB:

```sh
yt-dlp --ignore-config -f http-25128 -o match.mp4 "https://x.com/Tesla/status/2138683271575994818"
```

Showcase without sound, about 180 MB:

```sh
yt-dlp --ignore-config -f 401 -o show.mp4 "https://www.youtube.com/watch?v=QdqXwaX1sqg"
```

Both versions were still listed on 1 January 2027. `python run.py show.mp4 match.mp4` checks their fingerprints before measuring anything. [METHODS.md](METHODS.md#inputs) lists the fingerprints and what to do if a platform has replaced a file. Check each platform’s terms before downloading, and link to the originals instead of reposting them.

## Credits

Footage and stills by Tesla. A [Reddit discussion](https://www.reddit.com/r/RealTesla/comments/1yyejax/this_latest_reveal_is_literally_humans_in_optimus/) prompted the waist analysis. Analysis prepared with GPT Astra 6.3 and Claude Opus 5.6.
