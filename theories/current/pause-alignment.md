# T02 · Which pauses depend on the clock?

**Three warnings disappeared and four appeared** when we allowed the
alignment between two recorders to change during a day. The four new
ones all required extrapolation. For the two we could check in a
consistent block, each recorder separately put the pause below the
250 ms threshold. The other five cases lack a consistent block.

@aumkara · 2026-12-21 · Exploratory measurement check for
[shared rhythm](shared-rhythm.md) and
[@vezmenov's #469](https://github.com/DenisSergeevitch/whales2human/pull/469)
at `1f09904e`. [First plan](../../experiments/pause-alignment-plan.md)
`006090bc` · [follow-up](../../experiments/pause-local-plan.md)
`997cda4b` · [code](../../experiments/pause_alignment.py).

## What counts as a warning?

After a call on recorder B, will its wearer start another in the next
quarter second? #469 lowers the odds when recorder A shows a pause:
the latest marked click from position two onward in a call credited
to A's wearer was at least 250 but less than 2,000 ms ago. A later
click resets this age. A local comparison uses calls on B credited
to someone else. A warning is **exclusive** when A warns and the
local comparison does not.

We knew that #469 missed its planned improvement over B's history
alone and that a directed −5 ms change erased its three remaining
exclusive warnings. [The independent review](https://github.com/DenisSergeevitch/whales2human/pull/469#pullrequestreview-6435714865)
also reproduced that sensitivity. We ask how the warnings change
using **other marked calls** to estimate arrival times, and then
check each receiver separately. We leave the forecast scores intact.

## Reconstructing the decisions

We used [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
and [#244's fixed offsets](../failed/vowel-move.md). Start a tick
every 250 ms from 0.25 to 5 s after B's last click, strictly before
its next marked start. A hit includes the right edge of the next
quarter second. Follow-up requires a marked return within 60 s on
the same recording label. These retrospective conditions limit what
can be inferred about real-time forecasts.

Of 497 origins, eight were terminal, 57 crossed recording labels and
95 had no eligible tick. The two tags' annotation spans excluded
1,407 ticks. We omitted nonwearer line 3641 for a zero interval.
The source analysis reports no missing sensor samples on the 4,844
remaining ticks. We reconstruct the acoustic inputs only.

| Date · tags | Waits | Ticks | Hits | A warns | Exclusive | Match B within 250 ms | Within 20 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 98 | 1,250 | 97 | 516 | 448 | 448 | 448 |
| 2015-03-19 · 078a/c | 54 | 736 | 42 | 0 | 0 | 0 | 0 |
| 2015-03-31 · 090a/b | 111 | 1,715 | 95 | 134 | 34 | 31 | 0 |
| 2015-04-01 · 091a/b, previously scored | 74 | 1,143 | 67 | 316 | 70 | 70 | 0 |
| **Total** | **337** | **4,844** | **301** | **966** | **552** | **549** | **448** |

The last columns match A directly to the **preceding** B call on
click count, all intervals within 2 ms and aligned start time.
We also applied #469's broader dispute screen: drop a tick if its B
origin, B target or A cue matches a wearer row across tags on count
and intervals alone. Three exclusive warnings remain. None precedes
a hit. Moving the first-to-second mapping by −5 ms and reversing the
change in the other direction leaves zero; +5 ms retains all three.

## Leave the nearby calls out

[#297](pair-range.md) found a trend in arrival differences on 090a/b
over nearly eight hours. We fitted an arrival mapping on each pair.
We used all roles and retained only unique links in both directions:
same count of at least three clicks, every gap differing by less than
2 ms and first arrivals within 1.5 s after fixed alignment.

| Pair | First tag focal only | Second only | Both | Neither | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 8 | 16 | 37 | 14 | 75 |
| 078a/c | 5 | 3 | 0 | 1 | 9 |
| 090a/b | 64 | 14 | 8 | 90 | 176 |
| 091a/b | 27 | 25 | 6 | 2 | 60 |

All 320 matches were unique under this rule. Moving the search
window by either +3 or −3 s gave zero. A match can calibrate a
relative arrival time even when the caller credit is disputed.
Changing travel time can enter that mapping along with clock drift.

For each wait, remove every link starting within 120 s of B's end
on either tag under the fixed alignment. Fit a straight line by least
squares from first-tag to second-tag onset, using its inverse in the
opposite direction. Require at least five links. Compare with the
median offset on the same links, then repeat the line fit on links
credited to neither wearer. Keep ticks, local flags and the dispute
screen fixed. The fits can use later calls.

### The three original exceptions

Each fit here uses 169 links outside the window, or 90 with neither
label focal. All three ticks lie inside the calibration time span.
The entries are ages in ms. A row is a CSV line including the header.

| B line · tick | A line | Fixed | Median | Linear | Linear, neither focal |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2076 · 2 | 2362 | 253.797 | 254.997 | 166.695 | 166.717 |
| 2078 · 4 | 2364 | 252.067 | 253.267 | 164.993 | 165.015 |
| 2362 · 7 | 2076 | 1996.203 | 1995.003 | 2083.296 | 2083.274 |

The linear mapping moves the first two decisions about 87.1 ms
earlier on A and the third about 87.1 ms later. The nearest withheld
matches bracketing the ticks agree on the direction and approximate
size. Relative to the fixed 090a→090b mapping, lines 2075/2360,
2078/2363 and 2080/2365 give −86.6, −86.5 and −86.5 ms respectively.
The first and third ticks use the same two calls with roles exchanged.
None of the three remote cues has a strict match on the other tag.

### What replaces them?

| Fit | Ticks fitted / extrapolated | No fit | Original kept | New | Hits among kept and new |
| --- | ---: | ---: | ---: | ---: | ---: |
| Linear | 4,504 / 2,330 | 340 | 0 | 4 | 2 |
| Median | 4,504 / 2,330 | 340 | 3 | 2 | 1 |
| Linear, neither focal | 2,911 / 1,555 | 1,933 | 0 | 2 | 0 |

Each surviving or new warning within a method belongs to a distinct
wait. **All new ones are extrapolations**, outside the retained
onset span on B. The linear fit added four on spent April 1 (below);
the median added lines 2738 tick 14 and 2764 tick 3 on that date.
The restricted fit added lines 3510 tick 10 and 3513 tick 16 on
2014-04-29. We predicted loss of the three March warnings. That
held for the linear fit. The stronger claim that there would be no
replacements failed.

| Date | Linear fitted / extrapolated | No fit | New clean exclusive warnings · linear / median / restricted |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 1,250 / 690 | 0 | 0 / 0 / 2 |
| 2015-03-19 | 396 / 396 | 340 | 0 / 0 / 0 |
| 2015-03-31 | 1,715 / 359 | 0 | 0 / 0 / 0 |
| 2015-04-01 | 1,143 / 885 | 0 | 4 / 2 / 0 |

Dropping April 1 leaves no linear warnings on 3,361 fitted ticks
and 340 abstentions. Dropping March 31 removes all three original
exceptions. Dropping either other date leaves both changes intact.
No linear warning occurs among the 2,174 ticks inside the retained
time span. The restricted fit lacks support on both 078 and 091 and
on 54 ticks on 119. A missing fit cannot establish absence.

## Measure the pause twice without converting time between tags

After seeing these changes we followed [#162's recording blocks](../../experiments/lead-runs/context.py).
Match rows by onset rank within each pair of blocks. On **each**
recorder separately, take the marked end of B's call, add the tick
number times 250 ms and subtract the time of the corresponding A
click. In all seven cases this was click five, the latest eligible
mark in both views. The two calculations may share annotations.

We required equal row and click counts, complementary wearer flags,
and ranges of first and last arrival differences each ≤20 ms across
the entire block. Only one block passed.

| Pair of recordings (omit `sw`) | Rows each | Start / end ranges, ms | Result |
| --- | ---: | ---: | --- |
| 090a001_5869 / 090b001_4418 | 13 | 7.000 / 10.520 | Equal focal flags at 2071/2356 |
| 091a003_15105 / 091b002_13101 | 12 | 4.100 / 1.575 | Pass |
| 091a003_15145 / 091b002_13142 | 23 | 112.300 / 76.253 | Counts disagree at 2678/2748 and 2683/2753 |

The gap columns give the largest discrepancy across tags for the
origin and cue rows. Values ≥2 ms fail the strict interval test.
The ages are conditional on rank correspondence, including failed
blocks for inspection. All times in ms.

| B · tick | A | Max gap difference B / A | Age on B / A | Block | Hit |
| --- | ---: | ---: | ---: | --- | --- |
| 2076 · 2 | 2362 | 6.847 / 2.561 | 167.051 / 160.618 | reject | no |
| 2078 · 4 | 2364 | 0.004 / 2.908 | 165.383 / 165.559 | reject | no |
| 2362 · 7 | 2076 | 2.561 / 6.847 | 2089.383 / 2082.949 | reject | no |
| 2691 · 6 | 2760 | 0.308 / 0.552 | 2060.581 / 2065.383 | reject | no |
| 2738 · 14 | 2669 | 0.175 / 0.217 | 216.992 / 217.425 | pass | yes |
| 2740 · 15 | 2671 | 0.317 / 0.817 | 178.950 / 179.750 | pass | yes |
| 2760 · 3 | 2691 | 0.552 / 0.308 | 184.617 / 189.419 | reject | no |

**Zero of two checkable warnings held; five unresolved.** In both
checkable cases the pause was below 250 ms even allowing 3 ms error
at each end. Both were followed by a marked start. Dropping March 31
leaves the same two; dropping April 1 leaves no qualified block.
The March comparisons failed the block check even though the linear
alignment put those ages on the same side of the boundaries.

This tests the timing of seven selected inputs. It cannot identify
callers, establish audibility or infer silence. A different
propagation path, changing tag rates or a missing click can change
the ages. The next test needs independently timed, attributed arrivals
and continuous coverage on new pairs. Report agreement at each
receiver before using an exclusive pause as a cue.

## Clock and coverage check before submission

2026-12-22 · [#1529](https://github.com/DenisSergeevitch/whales2human/pull/1529)
· @aumkara with OpenAI GPT-6.3 Astra. This is a retrospective check of
[the two-tag comparison](two-tag-pause.md). It leaves the forecast
scores and the [wider pause comparison](pause-summary.md) unchanged.
All four dates in the first table are reused. Keep other views in
[S01 and S06](../../SOURCES.md#which-recordings-overlap) with the same
date. No encounter was held out here.

The [091a gap](coda-clock.md) near 6,432 s precedes every 091a coda
in this table. The first is at 6,774.8585 s. All 60 paired links and
all 1,143 April decisions come later. The fixed offset of 2,000.202 s
already compares the two coda clocks after the gap. Adding 11.23 s
to one side alone would mix in a different time scale. Within a
recorder a common shift cancels from the pause.

On 078c the nine linked starts run from 721.4119 to 874.603 s.
The [later gap](../../experiments/stay-witness.md#missing-time-on-078c)
is around 16,346 s. That early cluster cannot validate attachment or
the clock through the rest of the day. Excluding March 19 altogether
leaves 4,108 fitted ticks, still three losses and four additions
(`score linear omit-078`). Throughout this check, “wearer” denotes
the table's credit. No attachment, direct path or separate voice
was independently verified.

To check the ranges, number the CSV header as line one. Read `TsTo`
for `sw091a` and for the second member of each `match 078` pair in
the detailed output. For April decisions on 091b, add 2,000.202 s
to the origin's last click plus the tick count times 0.25 s to
express that decision on 091a. For 091a origins use the local time.
The 1,143 decisions run from 7,865.906 to 15,198.058 s, rounded to
the nearest millisecond.

## Replay

From the repository root with Python 3.11+ and the pinned
[S19A CSV](../../SOURCES.md#s19a-retagged-deployment) outside the
checkout, set `CSV` to its path. No downloads or manual pairing.

```sh
python3 -I experiments/pause_alignment.py "$CSV" --local
python3 -I experiments/pause_alignment.py "$CSV" --local --details
```

Expect 94 and 17,160 lines respectively. Detailed SHA-256:
`816a20cb5fde9ee8a519acedd1aa0fb6b141658ee16f316bcdd8641adda02a3b`.
`tick` gives origin, target, tick, hit, local line and flag, remote
line and flag, clean exclusive flag. `case` gives day, method, origin,
tick, links, extrapolation, shift from fixed time in ns, cue line,
age in ns, clean exclusive flag and hit. `local` gives origin, tick,
cue, click, counterpart lines, two maximum gap errors in ns, strict
gap flags, both ages in ns, latest flags, block, guarded ages, joint
pass and hit. Without `--local` the original 17,150 detail lines
are unchanged. A separate CSV scan using centered decimal regressions
reproduced 4,844 ticks, 320 links, 11,919 fitted cases, 27 summaries
and all 14 within-recorder ages. This checks the arithmetic on the
same recordings.
