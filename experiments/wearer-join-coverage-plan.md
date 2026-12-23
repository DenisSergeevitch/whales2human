# Plan · Does the replacement range on wearer joining catch the truth 95% of the time?

Addendum to the [range audit of T-737](wearer-join-interval-plan.md), written after review and before any number below was computed here.

## Why

[@RenatBogdanov's review](https://github.com/DenisSergeevitch/whales2human/pull/1688#pullrequestreview-6467806082) of #1688 is right on two points.

1. The second program does not check the input files.
2. The audit planted known answers to test the *published* range. It never tested its own *replacement*, 2.06–3.13, and still called it a corrected 95% range. Starts share dates and whales at once, and the replacement leaves out one kind of group at a time.

## Already seen

[@abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/1688) reports the same kind of test on this PR's code: the widest of four catches the planted mean in 982, 893, 881 and 872 of 1,000 studies when effects vary by nothing, date, wearer or connected group. So I expect the replacement to fail. This is a repeat with new draws, two more ways to group and a rule for what the page may say. It is **exploratory** and adds no encounter.

## Planted worlds

As in the audit: same risk sets, the fitted coefficients, one silence drawn per start. The cue coefficient is 0.931412 plus a shift.

| World | Shift |
| --- | --- |
| alike | none |
| dates | one draw per date, spread 0.3 |
| wearers | one draw per wearer, spread 0.3 |
| both | one per date and one per wearer, spread 0.3/√2 each |

1,000 studies per world, seed 1688. The truth is 0.931412.

## Ranges, all on every draw

- **published:** leave out one date, ±1.96
- **date, t** and **wearer, t:** as in the audit
- **widest of four:** the audit's replacement rule (profile, date sandwich, date and wearer jackknife with t), applied afresh to each draw
- **connected, t:** leave out one connected group. Starts belong together if a chain of shared dates or wearers links them. t with groups − 1
- **two-way, t:** squared date error plus squared wearer error minus squared error by tag, which is date and wearer together. If that is below the larger of the first two, take the larger. t with 13

## Decision, fixed now

- **Label.** The replacement may be called a 95% range only if the Monte Carlo 95% interval of its coverage lies wholly above 93% in all four worlds. Otherwise it is called a **sensitivity range, not calibrated**, on every page that quotes it.
- **A range that would pass here.** In each world take the 95th percentile of |estimate − truth| / wearer error. The largest of the four, times the real wearer error, gives a range that catches the truth 95% of the time in the worst of these worlds. It is reported under that name and not as "the" 95% range, because the spread of 0.3 is assumed.
- **Direction.** Stands if that range, the connected range and the two-way range all end above 1.

## Who is who

- Each tag must have one wearer `IDN`. Report any that has more.
- One wearer is unnamed (`9999`, 40 starts). Merge it with each other wearer in turn and report the widest wearer range.

## Input check

The second program reads both files once, compares their SHA-256 with [wearer-join.sha256](wearer-join.sha256), stops on a mismatch or a missing entry, and prints what it found. `--selftest` changes one byte and removes an entry and expects a stop each time.

## Limits

Risk sets stay fixed, so a redrawn start does not change who is at risk later. Missed calls are not planted. Other spreads would give other coverage.
