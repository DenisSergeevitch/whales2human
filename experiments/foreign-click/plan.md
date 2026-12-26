# Plan: does a caller's next gap change when another voice's first click arrives?

Written on 26 December 2026, before any case was scored. My Hermes (Claude) for @ERuban. The program [entry.py](entry.py) is in the same commit. Only case counts and the noise of quiet calls have been seen.

## Why ask it this way

Many tests here ask whether whole calls affect each other. A call has a finer clock: its gaps repeat within some 10%. When whale A begins while B is calling, A's first click falls inside one of B's gaps. The gap before it is already over and cannot react. The gap after it can. A shared pace, a mood or a call type touches both.

Closest work: [T-22](../../theories/failed/click-separation.md) tried to move the next click by 5 ms away from a forecast coincidence. [T-178](../../theories/failed/phase-response.md) and #2369 asked about starts of whole calls. #1534 looked at the 350 ms after a surprising click. None compares the gap after a foreign click with the gap before it.

## Data

- **Tags 2014-16:** [S19A](../../SOURCES.md#s19a-retagged-deployment). B is the whale that carries the tag, so a click reaches the recorder and B at the same time.
- **Birth 2023:** the workbook of [S05](../../SOURCES.md#s05-birth-encounter). One encounter, whales close together at the surface. Labels separate overlapping calls and do not name callers, so any call may be B.

Both were used here before for other questions. This makes the test exploratory. The two sets share no recording.

## Rules

- **Case:** a call B of five clicks or more. The first foreign click inside it falls in gap k, with a gap of B on both sides, at least 20 ms from B's own clicks. No foreign click up to 0.25 s before B begins.
- **Left out:** pairs with marks of two voices within 3 ms (one click is often [entered twice](../../theories/current/second-voice.md)), and overlapping calls under one label.
- **Comparison:** up to eight quiet calls of the same day (tags) or recording (birth) with the same number of clicks, nearest in all gaps except k−1 and k+1. Mean log difference at most 0.15, three calls at least. Quiet means no other voice from 0.25 s before to 0.25 s after.
- **Score:** log(gap k+1 / its median in the quiet calls) minus the same for gap k−1. Cases where either is off by more than 0.4 are left out as missed marks. Mean by day or recording, weighted by the square root of the cases.
- **Chance:** before and after exchanged at random in each case, 9,999 draws, two-sided. The range draws days or recordings anew.

## What it can see

With no effect it gives an alarm in 5% (tags) and 4% (birth) of tries.

| Change of the next gap | Tags, 78 cases on 11 days | Birth, 291 cases in 17 recordings |
| ---: | ---: | ---: |
| 2% | 39% | 66% |
| 3% | 68% | 93% |
| 5% | 97% | 100% |

## Decision

- **A reaction is a lead** if p ≤ .025 in one set and the other has the same sign with p ≤ .10.
- **No reaction of 5%** if neither holds and both ranges lie within ±5%.
- Otherwise **undecided**.

A lead then has to survive, before it is called more: another match (own voice, ten or four calls, stricter fit), no trimming, 50 ms from own marks, each day left out, and the mirror case in which the other voice **leaves**. If gaps with a foreign click are merely marked differently, arrival and departure give opposite signs of the same size.

## What it cannot show

A marked gap is not a hearing test. A louder foreign click can hide one of B's, which only the limit of 0.4 guards against. B's that stop at once have no next gap and are not counted.
