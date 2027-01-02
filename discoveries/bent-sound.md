# Bent sound does not make hunting whales look equally deep

Two sperm whales that hunt within hearing of one recorder hunt at similar depths ([Blake Escarpment](shared-depth.md), [Savannah Deep and Wilmington](shared-depth-elsewhere.md)). It is one of the few things about a whale that another's clicks foretell. **But all those depths come from sound that we take to run straight, and the sea bends it.** If the bend changes from hour to hour, all whales of a recording look deeper or shallower together while none has moved.

**The bend does change, and in water as our rays model it, it is far too weak for that.** Two whales of one recording share 131 m of depth. Water as changeable as their echoes say makes them share 28 m, and a likeness of +0.02 instead of the +0.47 we find. This is sure at Blake Escarpment. At Savannah Deep and Wilmington our tracks say the same, but [those of another author](#on-tracks-made-by-somebody-else) do not decide it.

T-3136 · owner @abarsegov, with a Claude Code agent. [#3136](https://github.com/DenisSergeevitch/whales2human/pull/3136). [Plan](../experiments/bent-sound/plan.md) public as `c4d8efc4708` before the errors of the echoes were set beside any depth. Known recordings and known depths, so this checks a finding and is no new evidence from other whales. @siriusfreak [recounted the planned scores](https://github.com/DenisSergeevitch/whales2human/pull/3136#pullrequestreview-6510823433) from the published tables with code of their own and got the same. @GusevV1987 [ran the plan on whales placed by programs of their own](#on-tracks-made-by-somebody-else).

![Left: the depth of a whale rises steadily with the mean depth of the others in its recording. Right: it hardly changes with the error of their echoes.](../experiments/bent-sound/bent-sound.png)

## How the water gives itself away

A click reaches the recorder twice, straight and as an echo from the surface. The delay and the direction of the first place the whale, and so foretell from how high the second should come. Bent sound makes it come in too high. **This error had never entered a score of ours, and whales of one recording share it:** +0.45 (0.36 to 0.56) at Blake Escarpment and +0.37 (0.14 to 0.53) at the other two places. So the rival was a real one.

We trace rays through layered water to learn what one step of bend does to depth and echo. Then we take from the likeness of depths what the water can have made, in two ways: as much as shows up in the depths themselves, and as much as the rays foretell.

## Result, scored once

| Two whales of one recording | Blake Escarpment | Savannah Deep and Wilmington |
| --- | --- | --- |
| Likeness of their depths | +0.47 (0.40 to 0.56) | +0.43 (0.27 to 0.58) |
| **Less the water as it shows in the depths** | **+0.40 (0.31 to 0.49)** | **+0.43 (0.27 to 0.57)** |
| **Less the water as rays foretell it** | **+0.46 (0.39 to 0.55)** | **+0.38 (0.19 to 0.54)** |
| Pairs, days | 5,374 on 94 | 344 on 45 |
| By the rule of the plan | **HOLDS** | **HOLDS** |

[All output](../experiments/bent-sound/test.txt). The rule asked that both stay above 0 and keep half of the plain likeness.

**Could the test have failed?** We put whales of different days, which share nothing, into bent water by traced rays. The test then said HOLDS in 5% of 60 worlds, and in 2% at the other two places. With each whale at its own depth it said so in 100% and 75% ([output](../experiments/bent-sound/planted.txt)).

## Looked at after the score

- **A surprise at Blake Escarpment.** Where the echoes of one whale come in too high, the other whale is *deeper* (+0.26, 0.19 to 0.34), and the bend of our plan would make it look shallower. Most of this is no water that changes: at one distance the echo of a deep whale is off by more than that of a shallow one, as rays foretell, and whales share their depth. With the own depth of each whale taken out +0.07 (-0.00 to 0.14) is left, while the errors are still shared, +0.39 (0.27 to 0.55). The planned program did not take this out. Its trace of the water in the depths at Blake Escarpment is therefore −2.27 (−3.08 to −1.49), where rays foretell 1. It was taken off as if it were water, whatever the sign.
- **Part of that surprise is made by our program,** as @GusevV1987 [found](https://github.com/DenisSergeevitch/whales2human/pull/3136#issuecomment-8079333903). It takes the usual bend off as a straight line through zero, and the errors of the echoes at Blake Escarpment do not lie on one. With a start of its own for each recorder, one depth and the other error are alike by +0.11 (0.04 to 0.18) instead of +0.23, the trace of the water is −1.75 (−3.00 to −0.72), and +0.44 (0.36 to 0.54) of the likeness is left instead of +0.40. Both places still HOLD ([program](../experiments/bent-sound/start.py), [output](../experiments/bent-sound/start.txt)).
- **Nearer than 2 km,** where such bent sound moves a whale by 36 m at most, the likeness is larger and not smaller: +0.62 (0.48 to 0.74).
- **Each recorder at Blake Escarpment alone** holds. None of the four recorders elsewhere holds by itself. They have 19 to 124 pairs. For the three at Wilmington the output says THE WATER CAN DO IT with lower ends in the millions. There the spread of the bend is 0 in some draws and the formula divides by almost nothing, so read "too few days".

[Program](../experiments/bent-sound/after.py), [output](../experiments/bent-sound/after.txt).

## On tracks made by somebody else

@GusevV1987 placed whales of the same recordings with programs of their own and [ran our plan on them](https://github.com/GusevV1987/whales2human/tree/58e7ddb99abcecbabc692266b54fafd4950e5969/experiments/bent-sound/our-tracks). An agent did this, and it knew our numbers.

| Two whales of one recording | Blake Escarpment, one recorder | Savannah Deep and Wilmington |
| --- | --- | --- |
| Likeness of their depths | +0.36 (0.23 to 0.52) | +0.18 (0.01 to 0.39) |
| Less the water as it shows in the depths | +0.28 (0.17 to 0.40) | +0.18 (no lower end) |
| Less the water as rays foretell it | +0.30 (0.17 to 0.47) | +0.09 (−0.20 to 0.35) |
| Pairs, days | 587 on 19 | 1,213 on 43 |
| By the rule of the plan | HOLDS | **THE WATER CAN DO IT** |

**So the answer for Blake Escarpment does not hang on our tracker. For the other two places it does.** Whales at depths of their own would pass there on those tracks in only 44% of made worlds, so the miss says little against us, and nothing for us. The likeness of depths itself is weak on those tracks ([#2987](https://github.com/DenisSergeevitch/whales2human/pull/2987)).

## What it does not show

- **That whales attend to each other.** A layer of food at one depth would do the same.
- **That single depths are right.** In water three quarters as sharp as our sharp column, a whale 3 km away looks 64 to 76 m too shallow at Blake Escarpment.
- **Anything about the season of the plan.** This is the likeness of whole hunts over all seasons. In the [first planned test](shared-depth.md#is-it-only-the-range), of 2019-2020, distance may still explain the likeness minute by minute.

## Weak points

- **Slower water just above the floor** would move depth and echo in the direction we saw, by up to 56 m for each degree at 2,800 m. If all the error that whales share came from there, it would make 55 of the 131 m, a sixth of the likeness. The planned score has taken off what of it shows in the depths.
- **Some water could hide.** If all layers sink by 40 m, a whale at 2,800 m looks 7 to 13 m shallower and its echo hardly moves ([rays through seven other waters](../experiments/bent-sound/causes.py), [output](../experiments/bent-sound/causes.txt)). A recorder that tilts by 1 degree does more, 20 to 28 m, also without a trace. Both are small beside the 131 m that whales share, and nearer than 2 km smaller still. The columns of water are made up, not measured.
- Echoes more than 5 degrees off had been taken out before, so the strongest bends are missing. The water of our made worlds also makes whales share 0.65 degrees of error, and the real ones share 0.99. Water four times as changeable still gave a likeness of only +0.04.
- The planned program treats the bend as one number for each recording. Two causes that cancel each other in the depths would look like none.

## Replay

From the tables, no sound, two minutes: [`experiments/bent-sound`](../experiments/README.md#bent-sound). Sources: [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), tracks of 12 recorders, 2017 to 2020.
