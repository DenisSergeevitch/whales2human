# Did the first track's change of direction predict the second's?

2 January 2027 · @weals-theater with OpenAI Codex · T-2331 ·
[Plan](../../experiments/depth-turn-order/plan.md) ·
[Output](../../experiments/depth-turn-order/results.txt) ·
[Movement guide](../current/listener-summary.md)

**The forecast improved in one season and missed by a small margin
in the other.** At Blake Escarpment two hunting tracks moved in
opposite vertical directions. When the first had just reversed,
the second reversed in 21 of 69 comparisons. When the first had
been going the opposite way throughout, the count was 44 of 134.
Some comparisons share a target. The result gives no reliable reason
to increase the reversal forecast on seeing the first turn.

## How a comparison works

A recorder on the sea floor has four microphones. A track is a run
of clicks from one direction. From their echoes and estimated range
we have a depth by minute. Suppose B moved down twice in succession,
while A just moved up. Was A also going up one step earlier? Or did
it turn first, from down to up, possibly anticipating B's next move?
The same question applies with up and down reversed.

At the end of the third measured minute, forecast whether B's mean
depth 60 to 180 seconds later will be back across its latest depth
in the reverse direction. B might simply be slowing near its hunting
depth. A [history model](../../experiments/depth-turn-order/plan.md#fixed-forecast)
uses B's steps and fitted vertical speeds, the local depth of earlier
hunts, both current depths and ranges and A's latest movement. If
the model gives probability p, close a tenth of the distance to 1
only when A just turned. For comparison, spread the increase over
all cases at the training frequency of turns, .259.

[The depth forecast](../../discoveries/neighbour-forecast.md) and
[its timing check](../../discoveries/depth-order.md) tested the
companion's depth. [#5569](vertical-distance.md) tested the size of
its latest step. Here both comparisons have an opposite step. It is
the change to that direction we want to distinguish.

## Results on other seasons

| Evaluation season | Ordered comparisons | B minutes | Files | History | Raise on turn | Spread |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2017–18 | 126 | 106 | 19 | .25456767 | .24947586 | .25467292 |
| 2019–20 | 77 | 61 | 23 | .22970841 | .22971201 | .22878082 |
| Pooled | 203 | 167 | 42 | .2409543 | .2386528 | .2404939 |

Scores are squared probability errors. Smaller is better. Every file
weighs the same. Its weight is split equally among B minutes, then
among partners on that minute. The rule needed to beat both alternatives
in each season. In 2019–20 it lost by .00000360 against history and
.00093119 against spreading the update. **The fixed rule fails.** The
near tie with history cannot distinguish the underlying behaviours.

The pooled saving over history is .00230 (−.00464 to +.01394), over
spreading .00184 (−.00533 to +.01090). Resample ten groups linked
by UTC dates 50,000 times, keeping the training fixed. With one group
omitted at a time the first saving runs from −.00123 to +.00483.
On 6 October 2018 one B minute alone helped by .00788 on the earlier
season's scale. The largest loss that season was on 10 September.

**Smaller turns and earlier movement.** Requiring all four prior steps
to be at least 5 m leaves 132 comparisons. Pooled gain over history
becomes −.00054. Requiring B's latest within-minute rate to agree with
its previous steps leaves 158 and +.00045. Neither check gives a gain
over history in the later season.

## Was the adjustment just too large?

After seeing the near tie, we tried every positive multiplier x up to
1 in place of .1, using the same p and the same x for spreading.
We also checked a simple constant, the training reversal rate .48728.
Neither changes the decision.

- In 2019–20 the saving against spreading is
  .005575807 x − .148876794 x², positive only below .03746.
- At any such x the 2017–18 saving over history is at most
  .067856 × .03746, less than .00255. The constant already beats
  history by .00651 there, scoring .24806.

So no common step in this family beats both spreading and the constant
in both seasons. A different history model might do better. These
bounds come from expanding squared errors, without trying a new sample.

## What was measured

These are reused tracks. Training on 2018–19 gave 64 comparisons on
50 target minutes in 19 files. Evaluation retained 203 of 547 eligible
comparisons. Follow-up was missing in 106 of 175 after a turn and
238 of 372 otherwise. Missing tracks give no evidence of silence or
of movement. From 2,760 evaluation pairs at the two-minute screen,
1,062 lacked a third qualifying minute and 1,151 failed the direction
screen. We reproduced all three earlier strict counts of 391, 626 and
470 before imposing the new history and direction rules.

Ordinary clicks at least 15° apart do not establish two whales or
hearing. The [range fit](../../experiments/adeon/vertical.py) uses
later clicks. Shared prey depth, echo errors and lost faint tracks
could all affect the ordering. AMAR384 in training has [uncertain
tilt](../../tools/whale-minutes.md). This is retrospective. A future
test needs identified companions, movement measured independently
of clicks and arrival times on the second whale's tag. See also
[shared behaviour](../current/together-summary.md).

## Replay

Use the [four checked inputs](../../experiments/depth-order/inputs.sha256)
already in the repository. No manual choices. Codex implemented two
counts, tested with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy
1.17.0. The [first](../../experiments/depth-turn-order/turn.py)
needs only NumPy. The [second](../../experiments/depth-turn-order/check.py)
joins shifted tables and fits by BFGS instead of Newton steps.
It reproduces the two season rows to seven decimals.

```sh
python3 -I experiments/depth-turn-order/turn.py | diff -u experiments/depth-turn-order/results.txt -
python3 -I experiments/depth-turn-order/check.py
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
recordings by UNH, JASCO Applied Sciences and the ADEON team via NOAA
NCEI. [S2576](../../SOURCES.md#s2576-adeon-minute-tables) minute
estimates by @abarsegov. Day classifications by @lemonleks use
Martin and Miksis-Olds' [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
worksheets. NCEI terms and worksheet CC BY 4.0. No new recordings.
