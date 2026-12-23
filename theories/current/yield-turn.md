# T02 · Does one voice wait for the other's last click?

**No evidence of waiting under this rule. The test lacked informative
endings.** When two rhythms predicted nearly simultaneous starts,
75 of 80 marked pairs overlapped. Five began in succession. All
five would still have been separate with *any* of the first role's
recent durations. The recordings leave open whether an animal
sometimes forgoes a turn altogether.

@artkruglov with OpenAI Codex · [#1413](https://github.com/DenisSergeevitch/whales2human/pull/1413)
· [Shared rhythm](shared-rhythm.md) · [Plan before scoring](https://github.com/artkruglov/whales2human/blob/395f82f1c9a364aaea59dd4f9a7e6ca1136fab69/experiments/yield-turn-plan.md)
· [Later checks](../../experiments/yield-turn-checks.md) · [Reproduce](../../experiments/README.md#waiting-for-the-last-click)

## What would show that one waited?

A coda is a series of clicks. [#1390](https://github.com/DenisSergeevitch/whales2human/pull/1390)
used each role's own rhythm to forecast the next two starts.
Here we flag a potential clash **before either series starts**.
This differs from testing [interruptions](../failed/interrupted-yields.md)
or [a clash inferred several clicks in](https://github.com/DenisSergeevitch/whales2human/pull/245).
We use the first and last marked clicks at one recorder. Two
series can overlap without a single click coinciding.

Each whole second, look back 15 s within one excerpt. Require just
two known roles with at least two starts each and no tied times.
For each, add the median of its last one to three onset intervals
to its latest start. Flag projections **within 250 ms** of each
other when the earlier one falls 0.25 to under 1.25 s ahead.
Keep the earliest flag for each latest start.

Take the first two marks in the next 3.5 s, including the issue
instant. If both expected roles appear, call the actual first A
and the second B. An apparent handoff requires all three conditions.

- A begins at least 50 ms before B is due and finishes at or after B is due.
- B begins at least 100 ms later than predicted.
- B starts 50 to 1,000 ms after A's last click, inclusive.

Ordinary lengths and two independent timing errors could also
produce a pause. Keep both projections and both starts fixed.
Try each earlier duration of A in that same 15 s, averaging within
opportunity. Count windows without a pair as zero for both scores.
This estimates how much the *particular ending* matters. It cannot
test every way the two starts could have influenced one another.

## What happened on the recordings?

We used all 3,933 [Assayag et al. and DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
marks in 235 sections. Of 16,851 whole seconds, 4,261 had usable
histories. The earlier projection was in range on 784. After the
closeness cut and removal of one repeated tick, 127 forecasts
remained. Eight lacked follow-up to 3.5 s and one failed quality.
There were no ongoing prior series left to exclude. These screens
use later information **only for scoring**. Coverage here means
the last marked click reaches the cutoff. Annotation can be partial.

Of **118 scored** in 46 sections on 17 tags, 80 had the expected
pair, 28 had only one of the two, seven had no mark and three
involved another role. No repeats were skipped. Among those 28
single starts, eight covered the other role's due time with the
required lead and left over a second to observe marks after the
ending. Missing marks cannot distinguish silence, a skipped turn,
masking or incomplete annotation.

In **38 of 80 pairs**, A spanned B's due time with the required
lead. All 38 overlapped. In 22, B had already started by its due
time. Of the 16 still to start, 11 were late by at least 100 ms.
Even those 11 started before A's last click.

| Recording date | Scored | Both roles | Overlap | A spans due time |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 3 | 3 | 0 |
| 2014-04-24 | 2 | 2 | 2 | 2 |
| 2014-04-29 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 30 | 17 | 17 | 10 |
| 2015-03-19 | 3 | 3 | 3 | 1 |
| 2015-03-26 | 18 | 12 | 12 | 10 |
| 2015-03-31 | 28 | 21 | 19 | 8 |
| 2015-04-01 | 5 | 3 | 1 | 0 |
| 2015-04-07 | 4 | 4 | 4 | 2 |
| 2015-04-10 | 11 | 6 | 6 | 3 |
| 2016-04-12 | 1 | 1 | 1 | 0 |
| 2016-04-24 | 1 | 0 | 0 | 0 |
| 2016-05-12 | 10 | 7 | 6 | 2 |
| 2016-05-13 | 2 | 1 | 1 | 0 |

**Zero handoffs in 118, zero expected from earlier durations.**
Neither a shorter nor a longer substitution changed a single
verdict. The plan required ten such opportunities on at least four
dates before judging the effect. No date contributed any. The
equal-date difference is zero for the first seven dates (84 scored)
and the last seven (34), and under every single-date deletion.
Every sign flip ties. The specified five-point gain cannot be
demonstrated. This is inconclusive about biological yielding.

## How can a late start still overlap?

On 2 March 2015 at 16,092 s in sw061b00-003, roles 1 and 2 were
due 623.5 and 575.8 ms ahead. Role 1 started at +445.6 ms and
ended at +1,515.5 ms. Role 2 started at +731.1 ms, **155.3 ms
late and 784.4 ms before the ending** (S19A lines 725–726,
counting the header). This pair survives the strict screen.

Here are all five exceptions to overlap. A negative value in the
middle column means A was already finished when B was due.

| S19A lines | A ends relative to B's due time (ms) | B starts after A ends (ms) |
| --- | ---: | ---: |
| 2078–2079 | −52.7 | 353.9 |
| 2363–2364 | −56.2 | 350.4 |
| 2673–2674 | −130.1 | 297.7 |
| 2743–2744 | −129.2 | 297.2 |
| 3876–3877 | +838.8 | 176.7 |

In the last pair, A itself began 100.2 ms **after** B was due.
No target row was used twice. We found three possible links between
pairs on different tags of the same date, including the two 297 ms
gaps. Both trains had to match in order, click counts equal and
each inter-click interval within 2 ms. Other copies may be missed
and chance matches are possible. Keep tags of each date together.


## Could the starts have spread apart?

Within each excerpt and ordered pair of prior labels, keep the
most recent role's observed return and both predictions. Rotate
the other role's timing error and length across matched windows.
Recompute order. Average all cyclic offsets, including identity.
Only 49 pairs can move. The others have no local comparison.

| Within the 80 observed pairs | Overlap | Starts within 250 ms | Outside window |
| --- | ---: | ---: | ---: |
| Recorded | 75 | 48 | 0 |
| Rotate timing errors | 72.50 | 41.07 | 2.03 |
| Rotate times from issue | 72.23 | 38.48 | 0 |

Overlap was at least as common as in these controls. Across 12 dates
with pairs, giving each date equal weight, observed overlap exceeded
the error rotation by 2.28 percentage points (1.73 to 2.49 dropping
a date). The strict subset tied, 28 vs 28. For starts within 250 ms
the pooled difference even changes sign under date weighting,
−0.77 points (−3.44 to +1.43). There is no reliable evidence here
for either deliberate spacing or synchronization.

These are descriptive checks conditional on marked pairs. The
error rotation includes synthetic returns outside the window.
The second control keeps all returns inside but breaks the error's
link to the projection. Neither models missing calls or preserves
every change in local activity. The near-start count, second control,
inspection of single starts and simple non-overlap check followed
the first score. Even dropping all handoff criteria except a
nonnegative gap yielded 5 observed vs 5 expected (strict, 2 vs 2).
The median signed gap over 80 pairs was −657 ms.

## How sensitive is the result?

| Check | Scored | Pairs | Overlap | Handoffs vs substitution | Can change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict labels and separated clicks | 51 | 30 | 28 | 0 vs 0 | 0 |
| First eligible tag name per date | 85 | 56 | 54 | 0 vs 0 | 0 |
| Move Y's observed start −50 ms | 118 | 80 | 73 | 0 vs 0 | 0 |
| Move it +50 ms | 118 | 80 | 75 | 0 vs 1.67 | 2 |
| Projections within 100 ms | 54 | 32 | 31 | 0 vs 0 | 0 |
| Within 500 ms | 200 | 138 | 126 | 2 vs 2 | 0 |
| Shift grid by half a second | 119 | 84 | 76 | 0 vs 0 | 0 |
| Last interval alone | 118 | 69 | 65 | 1 vs 1 | 0 |
| Projected 0.50 to 1 s apart | 138 | 99 | 82 | 8 vs 6 | 3 |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | 117 | 78 | 73 | 0 vs 0 | 0 |
| [S81A](../../SOURCES.md#s81a-april-annotations) | 118 | 80 | 75 | 0 vs 0 | 0 |
| [S04](../../SOURCES.md#s04-may-recordings) | 12 | 6 | 4 | 0 vs 0 | 0 |
| S04 without two disputed clips | 11 | 6 | 4 | 0 vs 0 | 0 |

Y is the less recent prior role. The ±50 ms shift changes only its
return, leaving eligibility and forecast fixed. With +50 ms, five
longer substitutions changed two cases on one date. Wider separation
gave six shorter substitutions that changed three cases across two
dates. Its equal-date gain was 0.80 points (one of four effective
sign flips at least as large). Neither meets the information floor.

The strict check drops missing focal fields, possible competing
role-1 credits at another tag (same click count and all intervals
within 2 ms), and any two series with clicks within 2 ms in the
window. It leaves 17 pairs spanning the due time. All overlapped.
The numbered roles, including those with missing focal fields
on sw133b, are local annotations. They may reflect later information.
We did not identify animals by rhythm, localize direct paths,
resolve echoes or measure propagation to a listener. A shift check
cannot reconstruct hearing. A shared context could set both rhythms.

## Which recordings could answer this?

All dates had been examined before. No model was trained. The first
seven dates follow the [project split](../../experiments/README.md#which-recordings-count).
The later group includes 12 April 2016. Individuals can recur.
[Sharma et al., CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
(3,840 dialogue rows) and [Gero and DSWP](../../SOURCES.md#s81a-april-annotations)
(3,948 rows) provide overlapping views. Never add their counts.
In [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) we checked
all 30 May 2018 sheets and matching file lengths, 847 marks. Remove
sw140b 19, 21 and 26 as repeated views (89 rows). May 20 supplied
10 forecasts and all six pairs, May 23 two forecasts and no pair.
The nonfocal category can pool several animals. Also omitting
140b 27 and 143a 8 left all six pairs.

[Remote S62R](../../SOURCES.md#s62r-remote-codas) gives 1,184
anonymous rows in 33 clips. [WhAM S07](../../SOURCES.md#s07-wham-clips)
gives 1,501 clips up to 5.481 s without the required two-role
histories. The [Pacific](../../SOURCES.md#s02-pacific-codas),
[Galápagos](../../SOURCES.md#s03-galapagos-codas) and DominicaCodas
launch tables lack the required dialogue onset clock. We also
excluded [birth segment numbers](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test),
[Mauritius transcripts without individual assignments](../../SOURCES.md#s506m-mauritius-transcripts)
and [provisional labels read off plots](../failed/long-partner.md).
No raw inputs redistributed.

Codex implemented the plan and an independent calculation on the
same CSVs. Replaying only starts available by each tick recovered
the forecasts. The separate calculation confirmed all 118 scored
windows, their next marks and the duration comparison. Clean replay
matched the local log and output byte for byte.

**Next test.** On new, continuously monitored and independently
localized pairs, select clashes before either starts. Match cases
on both recent rhythms, movement, activity and the first opening.
Use unexpectedly short and long endings that move the last direct
arrival across the second role's projected time. Test whether the
second start shifts with that arrival, keeping skipped turns and
uncertain detections separate.
