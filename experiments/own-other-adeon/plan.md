# Plan: a whale's own earlier pace against another whale's, on the ADEON recorders

28 December 2026 · @cheack with Claude Code. Written before any pace here was set against any other pace. **Exploratory: the recordings have been used before.**

## Why

[T-2310](../../discoveries/own-pace.md) (@abarsegov) found that the own earlier pace of a large male at the entrance of the Gulf of Maine foretells its pace far better than the pace of another whale, +0.67 against +0.25, and that the other adds nothing seen beside the own, -0.05 (-0.21 to +0.15). Does that hold for other whales, at other places? The [tables of @lemonleks](../../tools/whale-minutes.md) say for thousands of whales on the ADEON recorders from which direction and at what pace they clicked, and often the spacing of the pulses in their clicks.

**Question:** does another whale's earlier pace tell something about a whale's pace beyond the whale's own earlier pace? The strongest rival: what looks like "own" is only the same direction or the same hour.

## Rows

From `experiments/whale-minutes`, only committed tables, no sound.

- **Recorders:** those whose name begins with BLE, CHB, HAT, JAX, SAV, VAC, WIL2017, WIL2018 or WIL2019. Not WIL2020-371 and not the recorders of the Gulf of Maine.
- **A whale** is a row of `whales`. Kept if the day of its recording (UTC, from the name) is not marked `other` in `days.csv`, its recording has `fit` of 70 or more, `uneven` is at least 0.5 and below 10, `steady` is 60 or more and it has an `interval`. An empty `fit` leaves it out.
- **Time** of a whale: the start of its recording, from the name.
- **Pace:** natural logarithm of `interval`, less the mean of that over all kept whales of the same recorder whose time is less than 180 hours away, itself among them.
- **Week:** hours since 2017-01-01 00:00 UTC divided by 168, rounded down, apart for each recorder.

## Own and other

For a kept whale with `pulses` (the **target**), look at kept whales with `pulses` of the same recorder whose time is more than 12 and less than 90 minutes earlier.

- **Own:** spacings less than 0.1 ms apart **and** `bearing` at most 10 degrees apart, round the circle.
- **Other:** spacings more than 0.3 ms apart, any bearing.
- **Neighbour in direction:** spacings more than 0.3 ms apart **and** bearing at most 10 degrees apart.

The pace of each kind is the mean of the paces of the earlier whales of that kind. T-2310 also asked that neither whale show a trace of the other's spacing. The tables hold no list of peaks, so that screen is left out.

## Rules

Least squares without a constant, every target once. Whole recorder-weeks are drawn with replacement, 4,000 times, seed 0, 95% intervals from the percentiles. A coefficient of 1 is a perfect forecast, 0 none.

No verdict on a rule with fewer than 80 targets or fewer than 10 recorder-weeks.

| | Asked of | Holds if |
| --- | --- | --- |
| **1. Another whale alone** | targets with an other | its coefficient lies above 0 |
| **2. The own tells more** | targets with own and other, both fitted | own less other lies above 0 |
| **3. What another whale adds** (the question) | the same fit | lower end above 0: **it adds**. Upper end below 0.2: **little or nothing**. Otherwise open. If rule 2 fails: **no verdict**, the whales are not known well enough |
| **4. The whale, not the direction** | targets with own and neighbour in direction, both fitted | own less neighbour lies above 0 |

Rule 1 is context and does not gate the others. **Expected:** 2 and 4 hold, 3 includes 0.

**What would make the claim fail:** rule 3 "it adds" says the finding of T-2310 does not carry over. Rule 4 not holding says that "own" may be nothing but the direction, and then no yes from rules 2 and 3 is read as being about the whale.

## Without a vote

Lags of 12 to 30 and 30 to 90 minutes apart; own without the bearing; spacing for own within 0.05 ms; without the Blake recorders (names beginning with BLE); every recorder-day with the same weight; other whales only from 25 degrees away or more; loudness (`loud`) and the recording's `noise` taken out of the paces within each recorder by least squares; the mean of each clock hour of the day, per recorder, taken out as well.

## Power, before the score

`python3 own.py power`: the paces are shuffled among the kept whales within each recorder-week, which breaks every tie between them. On the real times, spacings and bearings, the outcome of a target is then made as `a` × own + `c` × other + its shuffled pace, for (a, c) = (0, 0), (0, 0.25), (0.5, 0), (0.5, 0.1), (0.5, 0.25). 500 worlds each, 1,000 draws, seed 1. Printed: how often each verdict comes. `a` and `c` are shares of the measured means, with the errors of recognition in them.

## What we have seen already

- Counts, no pace compared: 8,339 paced whales, 3,396 of them with a spacing. By spacing alone 1,134 targets have both an own and an other, 850 of them at BLE2018-384 and BLE2019-705.
- How well a whale is known again: one spacing within 0.1 ms in 19% of pairs of one recording (surely two whales), in 27% of pairs 12 to 90 minutes apart; on bearings within 10 degrees in 43% at 12 to 30 minutes, 32% at 30 to 90 and 13% at 1 to 3 days. So of the "own" whales perhaps a third to a half are not the same whale. This makes the own past look weaker and leaves others more room.
- Earlier work on these recordings: whales heard within hours click at a similar pace at some sites and [not clearly at Blake Escarpment](../../discoveries/shared-pace.md), and [what is shared lasts an hour or two](../../discoveries/shared-hour.md). Pace differs [between day and night](../../discoveries/pace-by-day.md). So the side of "another whale" is partly known.

## What it cannot say

No whale is known for sure. A forecast is no influence: a shared situation can make another whale's pace tell something, and a whale may answer faster than 12 minutes. Confirmation would need recorders not used here.

## Note of 28 December, after the power, before the score

[count.txt](count.txt), [power.txt](power.txt). 507 targets have an own and an other in 61 recorder-weeks, 180 an own and a neighbour in direction in 38.

- **The shuffle does not break every tie,** as written above: it keeps what whales of one week share. So rule 1 "holds" in 30% of worlds where no whale's pace is tied to another's beyond the week. **A yes of rule 1 cannot tell one whale from another apart from a level of the week.** Rules 2 and 4 hold falsely in 1 to 3%.
- **Rule 3** with an own share of 0.5 and nothing from others says "little or nothing" in 53% of worlds and is open in 39%; "adds" comes falsely in 7%. With 0.1 from others it says "adds" in 44% and wrongly "little or nothing" in 12%; with 0.25, "adds" in 63%, never "little or nothing". If the own past is weaker than 0.5 of the measured mean, "no verdict" becomes likely.
- The rules stay as they are. One more row without a vote: the mean of the recorder-week taken out of the paces, in place of the 180 hours. It leans below zero in small weeks.
