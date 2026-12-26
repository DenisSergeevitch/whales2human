# Plan: does a hunting whale shift its next click when another whale's click reaches it?

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · stage `LISTENER` · follows [T-1171](../../theories/current/side-by-side.md),
[T-1255](../../theories/failed/neighbour-clicks.md) and [T-1545](../adeon-coupling.md) · Written before we compared two whales of one recording in time.

## The question

A hunting sperm whale clicks about twice a second, and its neighbours can probably hear it. If they listen, one trace would be in their own beat:
**another whale's click arrives, and the next click comes a little earlier or later than it would have.** Fireflies, crickets and frogs do this.

- T-1171 by @lemonleks followed three large groups off Hawaii and saw a push of 2.2 ms (p = .010). More than a third of it came from one minute. Its page calls it a lead.
- [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624) by @svetamorag did not see it off Norway (−0.8 ± 2.0 ms²).
- T-1545 by @yesetsissenov found why such a test is hard at one recorder: nobody knows **when** A's click reaches B. Its first test finds a push of 2.2 ms made at the whale in 20 to 37% of cases.
  A second one, which searches the delay, finds it in 72% within 3 km and in 30% within 10 km. It was never run on real pairs.
- T-1255 by @abarsegov had the distances and saw nothing, but looked at the time since the click arrived, in steps of 50 ms. A reaction of 15 ms could hide there, and one of 2 ms was out of reach.
- [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) by @yesetsissenov has the same question frozen for another place, the Northeast Channel, with a search over the delay. It is not scored yet. We use none of its recordings.

**Here the two are put together:** T-1171's measure, which is fine enough, and the distances. The tables of [T-2986](../../tools/whale-minutes.md) by @lemonleks give the bearing, range and depth of
whales minute by minute, from the echo of their clicks off the surface. From two such places we know when A's click reaches B, to a few tenths of a second.

## Recordings

Four recorders that stood one after another at one place, the Blake Escarpment off Florida, on the sea floor at 868 m. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire
and JASCO). We use the click tables of T-2986, SHA-256 in [`inputs.csv`](inputs.csv): `recording`, `second`, `bearing`, `whale` and `echo` of a click, `range` and `depth` of a whale's minute, `fit` of a recording, `kind` of a day. No sound is read.

| | Recordings | Whales followed | Minutes of a whale | Pairs × minutes, each pair both ways | Days with pairs | Single clicks of two whales compared before |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `BLE2017-501` | 132 | 188 | 731 | 415 | 9 | by nobody we know of |
| `BLE2018-508` | 271 | 985 | 5,386 | 6,995 | 11 | by nobody we know of |
| `BLE2018-384` | 360 | 823 | 3,978 | 4,227 | 21 | T-1255, T-1545 |
| `BLE2019-705` | 385 | 975 | 4,962 | 7,251 | 21 | T-1255, T-1545 |

These are the counts before echoes and close clicks are taken out. Days with pairs that lie two days apart or less are one **encounter**. There are 41. The one of 9 to 12 September 2018 holds 6,639 of the 18,888 pair-minutes, the one of 28 October to 6 November 2019 holds 4,696.

**Left out:** recordings with a `fit` below 70 or without one, days that `days.csv` marks `other`, and

- **T-1545's 549 reserved files** ([list](../adeon-coupling-files.csv), split `held`). They stay closed. *Added on 26 December 2026, after the score:* we left out the files and not the days around them. 10 recordings that we scored lie within two days of 108 of these files ([`reserve.py`](reserve.py), [output](results/reserve.txt)).
- **50 recordings with a coda-like run** of [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) ([list](left-out.csv)). What hunting whales do around codas there is to stay unseen for [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099).
- **`BLE2018-384` from 28 October 2019, 14:39:56 UTC on.** From then a second recorder stood beside it and heard the same whales.

**What was seen before.** On `BLE2018-384` and `BLE2019-705` T-1255 found the next interval within ±0.6% whatever the time since A's click came. T-1545 found −0.32 against −0.61 ± 0.67 ms² (p = .33) in its development files, without the distances. We know both results.
On `BLE2017-501` and `BLE2018-508` others compared the course, depth and pace of two whales over minutes ([T-1978](../../discoveries/shared-pace.md), [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), [#2410](https://github.com/DenisSergeevitch/whales2human/pull/2410)), not their single clicks. So these two are also scored alone.
**We compared no two whales of one recording.** All choices below were made on single whales and on whales of different days put side by side. We used the same recordings for another question, whether whales turn
([#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112)). Whales of different years at one place can be the same animals.

## Rules

Clicks marked as an echo and clicks without a whale number are dropped. Minutes count from the beginning of the recording. A **whale** is a number in the table with 30 clicks or more
and at least one place.

**A place** in a minute needs 30 clicks of the whale in it. Its bearing is their circular mean. Range and depth come from the nearest minute of the whale in `minutes` that has both, the earlier one of two
equally near, at most 5 minutes away.

**The beat.** We walk along a whale's clicks. A run starts at a click whose next three intervals are alike: their median M is above 0.2 and below 2.5 s, the shortest is above 0.75 M and the longest below 1.25 M.
Then we look for the next click where the beat expects it: nearest to one beat after the last one and less than a quarter of a beat off. If there is none we look after two beats, then after three. The click
found is kept, any others in between are not used. The beat is M at first and later the median of the last seven intervals, M included (the upper middle one if their number is even); after a gap the interval counts divided by its beats.
If nothing is found the run ends, and the next may start at its last click. Beats that were bridged are filled in evenly.

**A change** is ln(interval after a click / interval before it). Both must be single beats of one run. Changes of 1.5 times or more, up or down, are dropped as mistakes of the table.
In each minute with a place and 10 changes or more we subtract their median, divide by v = 1.4826 × the median distance from it, cut at ±1.5 and subtract the mean. v is not taken below 15 ms over the median interval (of those after the clicks). V is the mean square of what
is left, at least 0.5. The unit u is v × the median interval in ms, over the share of changes that were not cut. A small push of u ms moves the change by 1.

**Two whales.** Every ordered pair A, B of a recording in every minute in which both have a place and B has 10 changes, if their bearings differ by 15° or more.

- **An echo** is left out: within the minute the lags of one whale's clicks behind the last click of the other are taken, a drift of −6 to +6 ms/s (in steps of 0.5) is removed, and a third or more of them lie within 10 ms. Either whale may be the first. 10 lags are needed to look. A's clicks are taken with its bridged beats, B's without.
- **Clicks close to each other.** A change of B is not used if one of its three clicks comes within 15 ms of a click of A at the recorder, a bridged one included. 10 changes must be left.

**When A's click counts for B.** With |AB|, |BR| and |AR| the distances in space between the two whales and the recorder R, a click of A heard here at time a counts for B at a + L in the time of the recorder, L = (|AB| + |BR| − |AR|) / 1,500 m/s.

**The phase** f at a click of B at time t is where t − L falls between two beats of A of one run, from 0 to 2π.

**The push.** If A's click makes B's next interval longer or shorter by its phase and the one after is as planned, the change at click k follows Z = (cos f(k) − cos f(k−1), sin f(k) − sin f(k−1)). Both phases must be known. Z and the changes c are centred on what is left in the minute.
With S = Z′Z, the score of a pair-minute is (|Z′c|² / V − Σ ρ(d) Z(i)·Z(j)) / (V u²), summed over all i and j of a run, d beats apart. Its weight is (S₁₁² + S₂₂² + 2 S₁₂²) / (2 V² u⁴). It counts if 10 changes are left and the smaller eigenvalue of S is 0.1 per change or more.
ρ(0) = 1, and ρ(1) to ρ(6) say how the changes of one whale hang together: for each recorder the mean product of two changes of a run and minute d beats apart over the mean square, from all its whale-minutes with changes. Each minute has the weight 1 / (V u²)², and its products are divided by V. Beyond 6 beats ρ is 0.
**The squared push is the sum of the scores over the sum of the weights,** in ms². This is T-1171's formula with three differences: the travel time is known, the change follows the difference of two phases and not one phase, and outliers count less.

**By chance.** A's clicks are moved against B's within the recording by ±5, ±7.5 … ±60 s, 46 slides. Clicks close to a moved click of A are left out too, on top of those close to a real one. Only pair-minutes that count at the real moment are used. In a set by chance every recording gets one of 47 slides at random, the real moment among them, the same for all its pairs.
20,000 sets. **The estimate** is the squared push at the real moment less the mean of the sets. p is the share of sets at least as high, with 1 added to both counts.

## Two questions, corrected together (Holm)

1. **Every whale pushes.** All pairs.
2. **The nearest pushes.** For each B and minute only the nearest A that can be scored.

Beats are **alike** if the median beats of the two in that minute, bridged ones included, differ by less than a factor of 1.1.

| The first that applies | Reading |
| --- | --- |
| Corrected p ≤ .05 for one of the two. And for all pairs p ≤ .05, also without the encounter that carries most weight and also without pairs with like beats, and an estimate above 0 both on `BLE2017-501` with `BLE2018-508` and on the other two | **a push** |
| Corrected p ≤ .05, but not the rest | a lead, not shown |
| The estimate for all pairs is not below −2 SD by chance, and their limit is below 2.2 ms | **not found, and a push of every whale as in T-1171 is excluded here.** We give both limits |
| Anything else | cannot tell |

**The limit.** Planted pushes of a ms, made at the whale, give an estimate of g a² (table below). The limit is √((estimate + 1.645 SD by chance) / g), nothing below 0 under the root, with g = 0.50 if every whale pushes and 0.38 for the nearest.

We also give, without a vote: the estimate for each recorder, for each encounter and without it, and every pair-minute.

**We expect no push.** It would be the first response of a sperm whale to another's sound that this project has shown, and even T-1171 calls its own a lead.

## What could this study detect?

The smallest change we want to see is T-1171's, 2.2 ms. [`heard.py gate`](heard.py) puts whales of other days at the same recorder beside B, until they give as many pair-minutes as B's own neighbours do. They never met. Then every click of A that reaches B moves
B's next click by a × cos(phase − an angle drawn for each pair), before any rule is applied. The whales are not where we think they are: ranges are off by 15% (1 SD), and they swim at 1 m/s since the minute of their place and within the minute. The sound keeps 0.88 of a squared push (T-1545), so 2.2 ms is planted as 2.06 ms.
All 416 sets ([every one](results/gate.csv)) go through the whole rule above:

| Push at the whale | From | Sets | Estimate, all pairs | Estimate, nearest | p ≤ .05, all pairs | p ≤ .05, nearest | Reads "a push" | "a lead" | "excluded" |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none |  | 192 | +0.01 | +0.01 | 7 | 5 | 1 | 3 | 188 |
| 0.73 ms, a third of T-1171's | every whale | 32 | +0.39 | +0.40 | 17 | 4 | 5 | 3 | 24 |
| 1.1 ms, half of it | every whale | 32 | +0.79 | +0.80 | 29 | 23 | 24 | 4 | 4 |
| 1.5 ms | every whale | 32 | +1.33 | +1.26 | 32 | 30 | 32 | 0 | 0 |
| 2.2 ms | every whale | 32 | +2.89 | +2.83 | 32 | 32 | 32 | 0 | 0 |
| 2.2 ms | the nearest clicking one | 24 | +1.36 | +2.33 | 24 | 24 | 23 | 1 | 0 |
| 3 ms | the nearest clicking one | 24 | +2.42 | +4.31 | 24 | 24 | 24 | 0 | 0 |
| 4 ms | the nearest clicking one | 24 | +4.54 | +8.02 | 24 | 24 | 24 | 0 | 0 |
| 2.2 ms | every whale, and the interval stays changed | 24 | +0.96 | +0.95 | 24 | 19 | 21 | 2 | 1 |

- **False alarms.** Without a push p ≤ .05 comes up in 7 of 192 sets for all pairs and in 5 for the nearest. The whole rule says "a push" once and "a lead" three times.
- **On `BLE2017-501` and `BLE2018-508` alone** 2.2 ms from every whale gives p ≤ .05 in 32 of 32 sets, 1.5 ms in 21 and 1.1 ms in 13.
- **The SD by chance** is 0.21 to 0.28 ms² without a push and up to 0.39 with one. All sets use the same B, so they vary less than new whales would.
- **The limits hold.** g is a little below the mean of the planted sets, so that the limit covers the planted push in every one of them. Without a push it comes out at 0.55 to 1.19 ms in the middle 80% of sets, for the nearest at 0.83 to 1.63 ms. It is a limit for pushes of one click: if the interval stays changed, a push gives only a third of this estimate and 2.2 ms can pass as 1.5 to 1.8.

**We tried to fool it** ([`attack.py`](attack.py), [output](results/attack.txt)).

- **An echo that poses as a whale.** We gave one to every fourth whale. About a fifth of the pair-minutes with such a ghost get through, but they weigh little: 2 to 7 in all, where the others weigh 56 to 66. They move the estimate by 0.1 at most.
- **Distances off by 30%** and not 15%: 2.2 ms still gives +2.2 to +3.4.
- **Like beats give too much.** Pairs with like beats come out 1.2 ms² too high even if they never met (p ≤ .05 in 5 of 16 sets). It is no lock: with slides the excess fades slowly over a minute, as their beats drift apart. A whale's own slow changes of pace look like a push from a whale that clicks almost in step.
  They carry 4% of the weight, which makes 0.05 ms². If real neighbours were alike twice as often, it would be 0.1. So a push must also show without them.
- **The SD by chance is right.** With every recording at one and the same slide the estimates scatter by 0.82 to 1.15 of it, and 5.6% of them lie above 1.645 SD.

## If there is a push

We then look, in this order ([`heard.py after`](heard.py)): where it peaks if the delay is 3 s shorter to 3 s longer than L, by distance, with 30 ms in place of 15 ms, and at pairs 30° or more apart. It should peak near L. If it is as high at any delay, clicks that the table lost or gave to the wrong whale are the likelier cause.
None of this can turn a "not found" into a "found". T-1545's reserved files would be the place for a second test, if its owner agrees.

## What it cannot tell

- A push that depends on the exact moment of a click and not on the phase is diluted: we see its first harmonic.
- **41 encounters count for fewer.** The weight sits in a few, and the whales of one of them may be one group. The heaviest is left out once, but one place stays one place.
- Whether B hears A at all is not known. Clicks are beamed, and we hear them from below.
- No push would not mean that whales do not listen to each other. It would mean that they do not answer in the timing of the next click.

[`second.py`](second.py) was written from this text alone and shares no code with `heard.py`. On whales of different days both give the same 9,363 pair-minutes, and no score differs by more than 0.00001. It will be run on the real pairs too.

## Commands

Python 3 with numpy and duckdb. FOLDER is a folder of yours, the download is 224 MB.

```sh
E=experiments/heard-click
python3 $E/heard.py fetch FOLDER --keep
python3 $E/heard.py count FOLDER
python3 $E/heard.py gate FOLDER --worlds 8 --seed 300
python3 $E/second.py FOLDER --strangers 40
python3 $E/heard.py score FOLDER
python3 $E/second.py FOLDER
```
