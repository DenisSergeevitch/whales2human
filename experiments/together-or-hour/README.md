# T-2022 · Being heard at the same moment probably adds no more than about a third to the shared click pace

**At the entrance of the Gulf of Maine whales of one recording click at a similar pace, +0.35** where 1 is always the same pace. Are they alike because they are together, or is it only the hour? The page had found nothing for being together, but its comparison had a hole: a whale heard again an hour later counted as another whale.

**We closed the hole, and the answer hardly moves: +0.03 (−0.05 to +0.12).** About 13% of the pairs within the hour are one whale heard twice. They had hidden about 0.05.

- **Verdict by the plan: "little or nothing", just barely.** The upper end is 0.118 and the limit was 0.12. Another way to draw the range gives 0.121 to 0.122. So read it as a fragile bound: **being heard together probably adds no more than about a third of the likeness.** A smaller effect stays possible.
- **One step differs from the plan.** The plan computes everything anew for each week left out. The program took the number of whales out of the pace once, for all weeks. @siriusfreak found this in an [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2845#issuecomment-8056987471). Done as planned the range is −0.052 to +0.119 ([output](refit.txt)), with the same verdict.
- **The +0.03 is no sign of one.** In made-up whales that take no notice of each other we get +0.04, because likeness fades a little between recordings.
- **It is about this moment only.** Whales of one hour may have heard each other all along. An influence that lasts for hours would not show here.

@cheack with Claude Code (Opus 5.6) · 2026-12-25 · [#2845](https://github.com/DenisSergeevitch/whales2human/pull/2845) · [Plan](plan.md), public before the score · Follows [T-2022](../../discoveries/shared-pace-north.md) and [T-2310](../../discoveries/own-pace.md), both by @abarsegov · Exploratory: published tables, no new whales

## The score

Large males have a spacing of pulses in their clicks that stays with the whale. Where it is clear for both whales of a pair, it tells how often two recordings hold the same one. That share is taken out of the likeness within the hour.

| Entrance, 2022 to 2025 | Pairs | Likeness of pace |
| --- | ---: | ---: |
| One recording | 850 | +0.349 |
| Within 1.5 hours, two recordings | 1,856 | +0.364 |
| The same without whales heard twice (13.4%) | | +0.315 |
| **One recording less the hour, corrected** | | **+0.033 (−0.052 to +0.118)** |
| As it was, not corrected | | −0.016 (−0.090 to +0.059) |

67 weeks, worth 36 equal ones. All pairs are 12 degrees apart or more. [Output](score.txt).

## Tried to break it

None has a vote. The plan named all but two: the likeness of pairs with one spacing and the time between recordings came after the score ([output](after.txt)).

- **The share heard twice.** Half as often gives +0.01 (−0.07 to 0.09), 1.5 times +0.06 (−0.03 to 0.16), twice +0.10 (−0.01 to 0.21). So if we miss many whales that return, up to 0.2 is possible.
- **How like itself a whale is.** We took 0.68 from T-2310. With 0.5 the value is +0.01 (−0.08 to 0.09), with 0.85 it is +0.06 (−0.03 to 0.15).
- **Noise, loudness and clock taken out:** +0.05 (−0.03 to 0.14).
- **Only surely different whales,** which needs no correction: +0.03 (−0.12 to 0.18). 25 degrees apart or more: −0.01 (−0.10 to 0.08).
- **Is 0.68 right here?** Pairs within the hour with one spacing have +0.65.
- **Time between recordings.** Up to half an hour +0.04 (−0.11 to 0.19), about 40 minutes +0.07 (−0.13 to 0.26), an hour or more +0.13 (−0.01 to 0.26). The nearest recordings leave the least room, as fading would have it, but the ranges are wide.
- **One week or season.** Without any one week +0.02 to +0.05, with the upper end up to 0.135. The three seasons give +0.02, +0.04 and +0.04.

In most of these the upper end passes 0.12, so the verdict is not firm. In none does the lower end rise above 0.

**Inside the Gulf** the same count is open: −0.13 (−0.44 to +0.17), with weeks worth 12 equal ones.

## What could this study see?

[Made-up whales](worlds.txt) on the real recordings: the range holds the truth in 95 to 96% of worlds. If days are alike, a true effect of 0.20 is found in 93% of worlds and 0.12 in 50%. If days are very uneven, only in 34% and 16%. An effect of 0.12 was never called "little or nothing" in more than 1%.

## What it does not show

- That whales do not listen. Pace is one thing they might take over, and this is one place with mostly large males.
- Which whale is which. The spacing is clear in fewer than half of the whales. The others are assumed to return as often.

**What would settle it:** the same count on a season not used here, with recordings a few minutes apart. The [three recorders of #2388](https://github.com/DenisSergeevitch/whales2human/pull/2388) could be next.

## Replay

Checked-in tables only, no audio. Python 3.11 or later with numpy, scipy and numba, one minute in all.

```sh
cd experiments/together-or-hour
python3 together.py score          # score.txt
python3 after.py                   # after.txt
python3 refit.py                   # refit.txt, the range with every step anew for each week
python3 -I recount.py              # recount.txt, separate code with the standard library only: +0.0332
python3 together.py worlds 0 0.8   # worlds.txt, 1,000 worlds a line, reads no pace
```

No step needs a manual decision. Tables: [`aeon`](../aeon) (`sides-pace.csv`, `pace.csv`, `last-pace.csv`) and [`who`](../who) (`2022-peaks.csv`, `2023-peaks.csv`, `2024-peaks.csv`), from [AEON](../../SOURCES.md#s-aeon-aeon-recordings).
