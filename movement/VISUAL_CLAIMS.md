# Five visual claims, checked against the footage

The claims came from another AI. They were checked after Stage 1, without a plan made in advance, and mostly judged by eye.

**Corrected later, twice.** The claim about 1:03 was checked in the wrong video. It fits the showcase video, where a sprinting player's elbow does show
joint parts at 1:02. The uncovered gold robot is an older design, so comparing it with the players' elbows says little.
See [ELBOW.md](ELBOW.md), which replaces the elbow verdict below.

| Claim | What the footage shows | Helps decide? |
|---|---|---|
| The mechanism is visible inside the elbow | Yes, in the showcase video at 1:02 (frame 1497). In the match video both players' elbows have an open hollow with shiny parts, though not at 1:03. Clear views there: 0:11, 0:13, 0:20, 1:13, 1:43, 1:45, 1:47, 2:19 | Moderately, towards robots |
| Very little room for a human arm | Not shown. Forearm shells measure about 5–8 % of body height, 9–14 cm on a 1.73 m figure. An arm could fit in the shells. The hollow is the problem spot | Only at the elbow |
| Heads follow the torso | Not as stated. In at least 10 of 32 random moments the head is clearly turned away from the chest | No |
| Many small steps to turn | Not measured. Five quick turns were viewed, and all used a few ordinary steps. Quick turns were picked on purpose, so slow ones are missing | No |
| Wide elbows, still hands, crouch, similar recoveries | Crouch and wide elbows are visible. Hands appear both relaxed and spread. Similarity of recoveries was not measured | No: stiff costumes predict the same |

![Elbows of both players and of the uncovered robot](figures/elbows.jpg)

## The elbow

The 48 largest clear views of bent elbows were cut out automatically. Two AI readers coded each view separately. They agreed on 47 of 48.
Both saw an opening with something inside in the same 13 views, covering both arms of both players. Most other views show the closed side of the cover.

**For robots.** The opening is on the outer side of the bend, where a wearer's elbow point would press. It takes up about 25–75 % of the arm's width.
The uncovered gold robot also shows a small dark gap there, but its elbow is an older, different design.

**For people.** Nobody can see how deep the hollow is. A shallow dark pocket with shiny trim, or a glossy sleeve, could look similar. A costume
copied from the robot would copy the opening too.

**What the readers thought was inside**

| | Reader 1 | Reader 2 |
|---|---|---|
| Rigid joint parts | 46 % | 21 % |
| Cables or hoses | 15 % | 33 % |
| Glossy sleeve, boot or person's elbow in a sleeve | 17 % | 25.5 % |
| Imitation machinery | 5 % | 4 % |
| Everything else | 17 % | 16.5 % |

These are opinions, not measurements. Neither reader was fully blind: both could see the project name and the topic.

## Forearm width

The players' forearms first looked wider than the gold robot's: about 6.6 % of body height against 5 %. Long arms close to the camera explain much
of this. Compared with forearm length, the difference shrinks to 0.33–0.40 against 0.32. That is too small to count for people. Widths were
read by eye from a picture sheet that is not included.

## Effect on the overall answer

**Movement alone is still inconclusive.** The elbow is evidence from appearance, not movement. It leans moderately towards robots. It does not
rule out a costume with a detailed shell, or altered footage.

It would be settled by a sharp view through the joint to the other side, or by following one inner part through a full bend.

Files: `results/elbow_views.csv`, `results/elbow_reader1.json`, `results/elbow_reader2.json`, `results/elbow_reader_task.md`. Scripts: `elbow_scan.py`,
`elbow_zoom.py`, `gold_elbow.py`, `armwidth.py`, `headturn.py`, `elbow_figure.py`.
