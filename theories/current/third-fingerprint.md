# Can three pulse profiles identify a third whale?

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#3874](https://github.com/DenisSergeevitch/whales2human/pull/3874) · 27 December 2026

**None of the four strongest overlaps from [#3867](https://github.com/DenisSergeevitch/whales2human/pull/3867)
has three clearly separated pulse profiles that all recur nearby.**
One passed the separation test alone. In controls made from just
two overlapping events recorded twice, the same test found three
profiles in 12 of 74 groups, assuming the event matches are right.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
the one overlap that passed the separation test, lines 859 to 861, is
gone. Lines 859 and 860 hold [two codas
each](../../experiments/s19a-rows/rows.csv). Cut apart, their first
halves and line 861 no longer share any moment, and the second halves
have too few readings to score. So on the repaired table none of the
four passes it. The headline, the controls and the lead at lines 363–365
stay the same.

There is one lead elsewhere. On March 2, 2015, lines **363–365** have
three recurring, well-separated profiles even when using only interior
clicks. But those interiors no longer overlap three ways. One profile
is in a range where the published table has known errors. This is a
specific place to check the sound, with caller count still open.

## What counts as a profile?

A click can contain several pulses. Their spacing, the inter-pulse
interval (IPI), is related to head size. Different animals can share
it. A recorder can also pick up a different part of a pulse train.
[Gero, Whitehead and Rendell](../../SOURCES.md#s24g-identity-cues)
had reference clicks from known individuals. Here we have per-click
table measurements and no such independent identity library.

The [frozen test](https://github.com/dKosarevsky/whales2human/blob/b6b360511ce25cf9b9b7149547c49c595de325b8/experiments/third-fingerprint/plan.md)
uses the four widest surviving three-way intersections, one per
block, from #3867. It hides caller labels throughout. The test
extends the [quartet comparison](../../experiments/four-sources/plan.md),
[bracketed pairs](../../experiments/third-coda/three-way-results.md),
[early pulse test](../failed/two-before.md) and [recorder comparison](pulse-portability.md).
All recordings were used before. The [full plan](../../experiments/third-fingerprint/plan.md)
marks the subsequent challenges and the results known at each step.

From [S19A](../../SOURCES.md#s19a-retagged-deployment) use IPIs
between 1 and 10 ms inclusive at their original click positions.
Remove marks within 1 ms of another row on the same tag and both rows
of [five known echo pairs](second-voice.md). Of 3,933 series on 23 tags,
15 have unusable click indexing. The screen flags 541 marks before
the echo exclusion. In total 3,863 rows have three or more usable
readings and supply a median. No estimates are filled in.

- **Intact gap** is the smallest of the three distances between
  medians. Up to 0.10 ms, one band of radius 0.05 can cover the
  closest pair, so two bands suffice.
- **Robust gap** is the smallest signed separation that remains
  when each row independently loses any one reading or none. Keep
  the original order of medians. A negative gap means an order
  reversal is possible. Require more than 0.10 ms after every
  deletion. Exact decimals decide the test.
- **Recurrence** requires a median within 0.05 ms of each profile
  on both sides, in the same tag, recording and bout. Use rows
  ending up to 30 s before the earliest start or starting up to
  30 s after the last end. All flanks lie strictly outside the event.

## The four fixed examples

Lines include the CSV header. All quantities except counts are in
milliseconds. The first three examples are on 061b on March 2 and
the last on 078a on March 19, 2015. The common time excludes the
first and last remaining marks. The profile uses all screened marks.

| S19A lines | Common time | Three medians in line order | Intact gap | Robust gap | Profiles recurring on both sides |
| --- | ---: | --- | ---: | ---: | ---: |
| 418–420 | 146.56 | 3.133 / 3.117 / 3.054 | 0.0167 | −0.0083 | 3/3 |
| 859–861 | 177.64 | 2.096 / 3.108 / 1.338 | 0.7583 | **0.4083** | 1/3 |
| 1169–1171 | 204.56 | 3.100 / 4.183 / 3.050 | 0.0500 | −0.2875 | 2/3 |
| 1357–1359 | 178.16 | 3.300 / 3.217 / 3.433 | 0.0833 | 0.0667 | 2/3 |

**How a convincing gap can mislead.** Of six earlier and seven later
measurable rows around 859–861, four earlier and two later match 860.
Neither shorter profile ever matches. The six usable measurements on
859 put its median in an empty gap. The nearest actual reading is
**0.3125 ms** away. Even the apparently large 4.183 ms on 1170 has
no reading within 1.36 ms. Removing any one click tests separation
between rows, which can survive considerable scatter inside a row.

## Can two events create three profiles?

Use [#3074](../../tools/coda-pairs.md) timing links with at least
four aligned clicks and no partial match. Of 443 links, 441 have
profiles on both tags. For 67 the two views of the same supposed
series differ by more than 0.10 ms, and 52 still do after the
deletion test.

Take two linked events overlapping on both tags, within the same
pair of blocks. Of their four rows, omit each in turn. That leaves
one event twice and its neighbor once. There are 74 groups and
296 constructed triples. **29 pass intact and 21 pass robustly.**
Twelve groups give at least one robust pass. None passes for all
four omissions. Choosing just one fixed omission gives 3, 7, 4
or 7 passes in 74. Repeated views and reused links make these
dependent examples. This is a counterexample test, not a population
error rate for single-tag trios.

| Date | Groups | Any robust pass | Robust omissions | Any pass after dropping this date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 5 | 2 | 4/20 | 10/69 |
| 2015-03-19 | 5 | 2 | 3/20 | 10/69 |
| 2015-03-31 | 56 | 8 | 14/224 | 4/18 |
| 2015-04-01 | 8 | 0 | 0/32 | 12/66 |

Leaving out the two [tags with clock skips](../../tools/known-faults.csv)
gives 10/61 groups. Requiring both links to have equal click counts
and each corresponding gap within 2 ms gives 4/28 groups and 8/112
omissions. No absolute timestamps were compared across tags.

Two March 31 examples show the limits. Neither has a further listed
row overlapping the union on either recorder.

- **2168 ↔ 2455 and 2169 ↔ 2456.** The first event has 15 aligned
  clicks but medians of 1.467 and 2.267 ms. Keeping those two views
  with either view of its neighbor gives a robust gap of 0.792 ms,
  larger than 0.408 in the strongest target. These are the only
  two control omissions reaching the target. The worst corresponding
  gap mismatch is 2.4411 ms on the first link and 0.0196 on the second.
- **2045 ↔ 2330 and 2046 ↔ 2331.** Both links have five aligned clicks,
  maximum gap differences 1.4669 and 0.0549 ms. The two readings of
  the first profile are 2.808 and 3.283 ms. The second gives 3.392
  and 3.442. Keeping the two views of the first gives robust gaps
  of 0.108 and 0.154 ms with the two alternatives. All retained
  readings exceed 2.72 ms.

| One change at a time | Robust fixed targets / scored | Robust omissions / scored | Groups with any robust pass / fully scored |
| --- | ---: | ---: | ---: |
| Main | 1/4 | 21/296 | 12/74 |
| Exclude marks within 10 ms | 1/4 | 21/288 | 12/72 |
| Remove readings ≤2.72 ms | 0/3 | 8/262 | 4/63 |
| Only interior clicks | 0/1 | 9/173 | 4/42 |
| Snap to the recording grid | 1/4 | 21/296 | 12/74 |
| Require >0.05 ms | 2/4 | 68/296 | 36/74 |
| Require >0.20 ms | 1/4 | 7/296 | 4/74 |

The low-reading screen leaves no usable measurements at all on
859 and 861. Its missing case is unresolved. The [earlier sound
audit](audio-ipi.md) found 19 of 20 wrong table values among its
decided, large-disagreement nonwearer errors on 061b were low,
in the 1.13–2.72 ms range. This motivates a stress test. It gives
no diagnosis for a particular short measurement here.

## Follow-up after scoring

**Can one recorder do this?** Split a row into its odd and even
clicks and keep a second, overlapping row intact. Of 1,866 ordered
measurable pairs, 210 support three measurements per resulting
series and 185 still overlap three ways. Eight pass intact and
two robustly, 1147 with 1148 on 061b and 2168 with 2169 on 090a.
Both original pairs contain marks within 1 ms of another row.
Their removal at the click level had already been applied.
Rejecting whole pairs with such marks, any additional intersecting
row or a gap below 15 ms gives 0/112 robust passes. Requiring the
three interior spans to overlap separately gives 0/62. This
deliberate split demonstrates a failure mode without estimating
how often real rows were split.

**Which profiles have individual click support?** Require at least
three readings within 0.05 ms of their own median. This removes
the only robust fixed target and both constructed single-tag passes.
Seven of 21 robust cross-tag omissions survive. Combining the
stricter match with no extra overlapping rows and all retained
values above 2.72 ms gives two robust passes out of 76 omissions,
neither with that support.

**Search beyond the original four.** All positive raw three-way
intersections in a block, ignoring caller numbers, give 35 triples.
Of those, 33 are measurable, 15 pass intact, 10 pass robustly
(eight on March 2 and two on March 19), five also have individual
support and two have all three profiles recurring on both sides.
One of 26 raw triples on March 2 and the only one on April 29, 2014
are unscored. The eight on March 19 are all measurable.

We then required six distinct flanking series, each with a matching
median **and** at least three readings within 0.05 ms of the target
median. No reuse of either a row or a linked event. For controls
each tag supplies its own time window. One of the five supported
raw triples and none of the seven supported cross-tag omissions
pass. We chose the check after seeing the two leads. These small,
different samples cannot validate it.

- **363–365, March 2.** Medians 2.633, 3.133 and 2.908 ms.
  Earlier → target → later examples are 344 → 363 → 375,
  342 → 364 → 366 and 349 → 365 → 367. There are 5/2, 8/5 and
  3/4 earlier/later options respectively. No shared marks or other
  intersecting rows. The robust gap stays at 0.221 ms with a
  10 ms exclusion and 0.217 using only interior clicks. However,
  the common span of 321.7 ms becomes a 160.7 ms shortfall after
  trimming. Removing low readings eliminates all measurements of
  363. Repeated aspect or path errors could also recur.
- **1361, 1363, 1364, March 19.** Medians 3.225, 3.358 and
  1.692 ms. The last has no earlier series with enough matching
  clicks. Doubling it comes within 0.0251 ms of 1363, compatible
  with a half-period error. Another row (1362) overlaps, there
  are shared marks and 1361 has only one interior mark left.
  We did not correct any measurements by doubling.

## Replay and limits

From the checkout root, Python standard library (tested on 3.14.4).
The scripts check the source and link file hashes in the
[plan](../../experiments/third-fingerprint/plan.md). No manual scoring.

```sh
D=../before24
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: S19A/dswp-2014-2016-retagged-maor-2025[.]csv$'
python3 -I experiments/third-fingerprint/run.py "$D"
python3 -I experiments/third-fingerprint/checks.py "$D"
```

Look for `summary main 0.1` (targets 4/0/1/1 in total, unknown,
intact and robust order), `panel main 0.1 all` (296/0/29/21),
`split all` (185/8/2/0) and `flanks raw (363, 364, 365)`.
Codex designed and ran the test. A separate program recomputed
the selection, profiles, deletion extremes, controls and six-row
witnesses from the source tables. It reproduced these results.

Credit to the Dominica Sperm Whale Project for fieldwork, Maor
Assayag, Shane Gero, Orr Paradise and Roee Diamant for
[S19A](../../SOURCES.md#s19a-retagged-deployment), and @lemonleks
for [#3074](../../tools/coda-pairs.md). Separate source terms
remain unclear. No raw material redistributed.

The [verified stereo overlap](caller-audio.md) on 061b covers
lines 2–219, earlier than these examples. No second view of a
fixed target or of 363–365 was found in #3074. Missing rows
do not establish silence. Nothing here determines who heard
whom, or whether anyone responded. To test 363–365 directly,
check pulse trains and distinct direct arrival directions in
continuous multichannel sound, including the six flanking series.
Then test the frozen rule on new encounters with known callers.
