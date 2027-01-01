# Movement and elbows: robots or people in suits?

**They look like physical robots, but this is not proof.** The evidence comes from how the elbows look. Movement alone is inconclusive.

**Judgement:** a physical robot is most likely, then a person in a rigid costume, then a person in a soft suit. This is an opinion based on the
evidence below, not a calculated probability. Altered footage has not been ruled out. Whether the robots act on their own or are remotely controlled was not studied.

![Open elbows in the showcase video](figures/elbow_showcase.jpg)

## For robots

- **Open elbows.** A player sprinting on the pitch at [1:02 in the showcase](https://www.youtube.com/watch?v=QdqXwaX1sqg&t=62s) shows what look like
  joint parts inside the elbow: a strut, a dark space and a curved row of evenly spaced bright dots. Figures of the same design show similar parts indoors.
  This is the strongest single clue. It was judged by eye, and the shot may be a different take from the long match recording.
- Loose cloth or a plain sleeve would not look like that, so a soft suit is unlikely.

## For people

- **No movement beyond human range was found.** A search of the match turned up no pose a person could not make.
- A rigid costume with imitation parts in the elbows still fits. Nobody has shown that there is too little room for a person's arm.
- Cloth hides the waist, hips and legs, where robots and people would differ most.
- All the footage is Tesla's own, and no independent inspection of this model was found.

## Favours neither side

- **Movement measurements.** Robots and people in rigid suits would give the same results at the precision this footage allows. There were no reference
  clips of people in suits or of known robots running, so the movement can be described but not classified.
- **The design.** It was [in Tesla's app by August 2026](https://www.humanoidsdaily.com/news/tesla-app-optimus-gen3-renders), months before the
  videos. A costume could copy it.
- **The uncovered gold robot.** It appears to be an older model with a different elbow, so its visible joints say little about the players.

## Reports

| Report | Question | Answer |
|---|---|---|
| [STAGE1.md](STAGE1.md) | Can movement separate robots from people? | Not with this footage alone |
| [POSE_SEARCH.md](POSE_SEARCH.md) | Does any pose go beyond human limits? | None found |
| [ELBOW.md](ELBOW.md) | Is the opening in the elbow a real joint? | Probably, but not proven |
| [VISUAL_CLAIMS.md](VISUAL_CLAIMS.md) | Do five common visual claims hold up? | One does, the others do not decide it |

Plans were written before measuring: [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md), [POSE_SEARCH_PLAN.md](POSE_SEARCH_PLAN.md) and [ELBOW_PLAN.md](ELBOW_PLAN.md).
Changes made afterwards are listed at the end of each plan. The showcase elbows were found later and were not part of any plan.

## Files

`data/` and `results/` hold the marks and measurements, `scripts/` the code and `tests/` its known-answer tests. The scripts cannot be rerun from these
files alone. They also need the two videos, as `match.mp4` and `footage.f401.mp4` (the showcase), in a folder called `source` beside the repository folder, and about 4 GB of working files in `work/` that are not included.

The tests run without the videos. From this folder, with the main [requirements](../requirements.txt) and `pandas` installed:

```sh
python -m unittest discover -s tests
```

This part was prepared with Claude. The markers and reviewers were AI raters, not people.
