# Can we detect a change of speaker without naming either whale?

[T-497](https://github.com/DenisSergeevitch/whales2human/pull/497) ·
@weals-theater with OpenAI Codex · 2026-12-21 · retrospective

**Two recorders flagged 14 of 18 annotated switches and 1 of 75
repeats.** All 18 switches came from one day. Requiring the two
recorders to agree missed more switches than using either alone on
that day. One repeat breaks perfect specificity against the labels.
The planned comparison across days is inconclusive. Independent
biological validation is still open.

[Review checks](#what-changes-after-the-review) ·
[First plan](../../experiments/switch-flag-plan.md) ·
[Later checks](../../experiments/switch-flag-checks.md) ·
[Reproduce](../../experiments/README.md#speaker-change-on-two-recorders)

## Why insist on consecutive calls?

[PR 479](https://github.com/DenisSergeevitch/whales2human/pull/479)
noticed that in three selected bouts a change in pulse spacing on
both tags marked 13 of 30 changes of credited side and 0 of 31 repeats.
Elsewhere it marked 2/2 and 1/58. That comparison first selected
calls credited to exactly one wearer and could skip other calls.

We keep all credit combinations and require neighboring calls on both
complete annotated timelines. As in [PR 21](../failed/role-one.md),
test only whether each tag's local role changed. A 4→3 on one and
a 3→4 on the other both say switch (SS). Two repeats give RR.
The numbers need not name the same animal across tags. Compare
the two calls when both have finished. A listener need not have
heard either one.

On each recorder take the median interval between pulses **inside**
the clicks of each call. Flag a switch if both medians rose by more
than 0.10 ms or both fell by more than 0.10 ms. Strict inequality
matters. For example, on lines 2182→2183 one change is exactly
−0.100 ms. No fitting, role input to the flag or relabeling.

## The selection trap

An old link is one of the 152 directed matches in PR 479. The primary
sample requires at least one endpoint outside that set. These are
additional comparisons on reused recordings. They are not new encounters.

| Old endpoints | Pairs | Flags on SS | Flags on RR |
| ---: | ---: | ---: | ---: |
| 0 | 79 | 4/4 | 1/75 |
| 1 | 14 | 10/14 | none eligible |
| 2 (outside primary) | 72 | 8/22 | 0/50 |

**The middle row cannot contain RR.** Going from exactly one wearer
credit to zero or two must change at least one local label. If the
two views agree, both must say switch. Thus 14 of 18 primary switches
came from a stratum that structurally excludes repeats. The flag never
uses that information, but the sampling rule does. With both calls
outside the old set, only four switches remain. Both single recorders
also detect all four. The full comparison below drops this selection.

## How much does the second recorder buy?

A and B follow alphabetical order within each matched tag pair.
A single tag flags an absolute change over 0.10 ms in either direction.
The count rule flags a change in the number of clicks. Each cell gives flags / opportunities.

| Primary sample | Both, same sign | A | B | Count |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 RR | 0/40 | 1/40 | 5/40 | 3/40 |
| 31 Mar 2015 SS | 14/18 | 17/18 | 15/18 | 5/18 |
| 31 Mar 2015 RR | 1/29 | 1/29 | 1/29 | 1/29 |
| 1 Apr 2015 RR | 0/6 | 0/6 | 0/6 | 0/6 |

On the only day with both classes, sensitivity minus false-positive
rate (J) was **0.743 vs 0.910, 0.799 and 0.243**, respectively.
Always repeating gives 0. The [plan](../../experiments/switch-flag-plan.md)
required ten cases of each kind and two mixed dates, beating every
comparison even after each date deletion. Dropping March 31 leaves
no switches. Removing double wearer credits gives 13/17 and 1/37.
Taking disjoint pairs greedily in time order gives 12/15 and 1/45.

| All eligible pairs | Flags on SS | Flags on RR |
| --- | ---: | ---: |
| 29 Apr 2014 | 1/1 | 0/50 |
| 19 Mar 2015 | — | 0/2 |
| 31 Mar 2015 | 15/19 | 1/54 |
| 1 Apr 2015 | 6/20 | 0/19 |
| Total | 22/40 | 1/125 |

Across all 165 pairs, A gives 34/40 and 5/125, B 36/40 and 7/125,
count 6/40 and 7/125. Equal-weight J across the three mixed dates
is 0.690 vs 0.845, 0.885 and 0.354. Omitting one mixed day at a time
gives 0.535–0.885 for the shared flag. Disjoint pairs give 16/25 and
1/76. Removing double credits gives 21/39 and 1/87. These are
sensitivity checks. Shared calls and dates preclude independent trials.

## A specific exception and a measurement check

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
2251/2539 → 2252/2540 (header = 1) contains two five-click calls
about 4.604 s apart. Both tags say 2→2. Median changes were −0.1500
and −0.1167 ms. Maximum cross-tag gap differences were 0.5651 and
0.4048 ms. This RR has neither old links nor double credits. Either
the pulse flag or the attribution may be wrong.

Omit the same numbered field on both tags, one call and one field
at a time. For this RR, removing field 1 or 5 of the second call
moves B to −0.09583 ms, enough to lose the flag. All 14 primary SS
flags survived. Across all 23 flags one SS also reversed (2709/2779
→ 2710/2780), and another lost coverage. The 231 individual
omissions include four reversals and three missing results.

After scoring, we checked the start-time offset B minus A. It changed
by −0.100 ms at that RR. Offsets across aligned clicks within these
two calls spanned 0.6115 and 0.4048 ms. Primary median absolute changes
between starts were 0.100 ms on RR and 0.300 ms on SS. These timing
differences do not isolate clock drift, motion, direct paths or echoes.

## Where the sign rule breaks (exploratory)

Both tags cleared the magnitude threshold in **opposite** directions
for nine SS and zero RR in the full sample. Eight of the nine enter or
leave four calls already flagged in PR 479 for unusually short intervals
on A. Removing all five of its suspect late calls without bridging gaps
leaves one opposite case (2170/2455 → 2171/2456), 22/30 SS flags and
1/125 RR. We retain the original test. Nine apparent rescues from
ignoring direction would mostly count the same four calls twice.

We also compared different fields of a single marked coda, assuming
it came from one source. First three vs last three gave **0/24**
flags, as did odd vs even among the first six. Of 301 codas, 274
were too short and three lacked usable matches. Only seven RR and
**no SS** had two such codas. The planned six-field comparison cannot
establish repeatability across a switch.

After that coverage failure, the first two vs last two fields gave
**0/281** flags within codas (two short, 18 incomplete). For neighboring
calls, compare the first two fields of each call, then the last two
of each. On 39 measurable SS, 17 of 21 opening flags recurred with
the same sign. On 123 RR, the one opening flag did not recur. In the
primary subset, 11/14 SS opening flags recurred and 0/1 RR. Restricting
instead to measurable full-call flags, the two parts supported 17/21
SS overall and 11/14 primary SS. The denominators happen to match,
but the sets differ. The sole full-call RR flag appeared at the end
only. The opening RR flag was on 3438/3533 → 3439/3534. Two-field
medians are noisier, and the fields share calls and recording paths.

## What changes after the review?

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/497#pullrequestreview-6437218924)
reproduced the result, disclosed prior work on [IPI rules in #71](https://github.com/DenisSergeevitch/whales2human/pull/71)
and asked whether short intervals favored one recorder.
We followed this [exploratory plan](../../experiments/switch-flag-review-plan.md)
on the same S01 and S19A records. The [separate replay](https://github.com/DenisSergeevitch/whales2human/pull/497#issuecomment-7906807602)
also agrees on the screen, threshold reversal and numerical edges.

### Short intervals

Drop a transition if any of its four medians is below 2 ms.
Keep the original neighbors and strict 0.10 ms rule. This removes
two switches and four repeats from the primary sample and ten switches
and four repeats from all pairs. The low medians are on S01 lines 2181,
2459, 2724, 2726, 2728, 2734, 3548, 3550 and 3554. A short median
could reflect the pulse chosen for measurement. It cannot establish
a recording error by itself.

Each triple gives **joint, A, B**. Pooled J uses every pair. The
planned J gives equal weight to dates with both switches and repeats.
Only March 31 qualifies in the primary sample, with 29 repeats before
and after screening. Three dates qualify in the full sample.

| Sample | Switch flags | Repeat flags | Pooled J | Planned J |
| --- | --- | --- | --- | --- |
| Primary | 14, 17, 15 of 18 | 1, 2, 6 of 75 | .764, .918, .753 | .743, .910, .799 |
| Primary ≥2 ms | 13, 15, 14 of 16 | 1, 2, 2 of 71 | .798, .909, .847 | .778, .903, .841 |
| All | 22, 34, 36 of 40 | 1, 5, 7 of 125 | .542, .810, .844 | .690, .845, .885 |
| All ≥2 ms | 21, 24, 27 of 30 | 1, 5, 3 of 121 | .692, .759, .875 | .768, .787, .913 |

On April 1, A loses eight switch hits and joint loses none. On April
29, B loses four false flags. Joint still trails both by planned J.
On the screened full sample, omitting March 31 puts joint ahead of
A (.750 vs .728) but behind B (.947). The primary sample still fails
the two-date requirement.

### Thresholds and precision

[All 31 cutoffs in each of four samples](../../experiments/switch-flag-grid.tsv)
show how the comparison changes. Here are selected unscreened primary
results. At 0.04 ms we reproduce the review. At 0.05 ms two fewer
repeats trigger the flag, giving the highest pooled joint J on this
grid. Joint beats both single tags by planned J through 0.05 ms and
trails both at 0.06 ms. We retain 0.10 ms. Choosing a new threshold
on this day would require a fresh test.

| Strict cutoff (ms) | Joint SS | Joint RR | Pooled joint J | Planned J, joint / A / B |
| ---: | ---: | ---: | ---: | --- |
| 0.04 | 17/18 | 5/75 | .878 | .841 / .759 / .655 |
| 0.05 | 17/18 | 3/75 | .904 | .910 / .862 / .793 |
| 0.06 | 15/18 | 3/75 | .793 | .799 / .897 / .820 |
| 0.10 | 14/18 | 1/75 | .764 | .743 / .910 / .799 |
| 0.12 | 14/18 | 0/75 | .778 | .778 / .910 / .833 |
| 0.24 | 0/18 | 0/75 | .000 | .000 / .389 / .222 |

Two separate choices affect the repeat count.

- **Arithmetic.** At RR 3493/3587 → 3494/3588, A changes by exactly
  +0.1000000 ms and B by +0.1083333 ms. Unrounded binary subtraction
  on A gives +0.10000000000000009, adding an A and a joint flag. At
  2153/2438 → 2154/2439, −0.100 on A also crosses the cutoff in
  binary arithmetic, affecting only A. The exact join with binary
  arithmetic yields 2/75 primary and 2/125 full joint repeat flags.
- **Joining.** One S01 gap on line 2544 is 0.1942329 s, compared
  with 0.1942328999999999 s in S19A. Allowing up to 0.000001 s per
  gap restores 2255/2543 → 2256/2544 → 2257/2545. Both added pairs
  are unflagged RR with two old endpoints. This gives 167 scored,
  1/127 full joint RR flags with decimals and 2/127 with binary
  arithmetic. Neither addition enters the primary sample.

### How much evidence rests on one day?

The original RR flag at 2251/2539 → 2252/2540 survives the 2 ms
screen. B clears the threshold by only **0.0166667 ms**. The change in
median B-minus-A arrival lag across clicks is −0.0969 ms, close to
the first-click change of −0.1000 ms. Keep SS with absolute median
lag change above 0.3 ms and RR at or below 0.2 ms. Joint flags 9/12
and 1/48 (pooled J .729, March 31 J .700). This subset uses the
labels to select cases, so it cannot validate the labels.

All 18 primary switches share tag pair 090a–090b and 35 distinct
codas. Split all retained links on that tag pair at gaps over 120 s
between A starts. Seven groups contribute primary pairs on March 31
and six contain switches. Dropping each contributing group in turn,
joint J minus A ranges from −.273 to −.067 and joint minus B from
−.091 to 0. After screening the ranges are −.222 to 0 and −.111 to 0.
Shared calls within groups and one shared date limit the comparison.

## Coverage and independence

- Reuse the [PR 297](pair-range.md) timing matcher on all 13 S01
  dates. Five anchored tag pairs supplied 368 candidates. Remove 33
  outside the clock window and 34 with competing clicks across all
  credits. None reused a row. The 301 links (1,581 clicks) include
  152 single, 48 double and 101 absent wearer credits.
- Join [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  at unique recording and decimal onset, matching count and every
  gap. Of 602 views, 586 matched, ten lacked a start, four differed
  in count and two in gaps. Use at least three positive finite IPI
  fields excluding 65535, as in [PR 176](alternating-voices.md).
- Require the same order, same REC within each tag, untied starts
  at most 8 s apart. Of 204 adjacent transitions, 25 overlap or
  touch. The labels disagree on 2162/2447 → 2163/2448 and
  2287/2575 → 2288/2576. Exclude both, then abstain on 11 RR and
  one SS without complete medians. Primary 93 transitions use 132
  codas (693 clicks) in 20 REC pairs. All 165 use 225 codas (1,177
  clicks) in 33 REC pairs. Recordings share encounters. The six
  [spent dates](../../experiments/README.md#which-recordings-count)
  remain spent. A separate integer-time implementation reproduced
  the links, scores, omissions and split checks.
- [S01 methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
  list IPI among the cues for focal attribution, alongside direction,
  channel delay and frequency. Even agreement across tags can recycle
  the cue. The CSVs lack a separate source track. In Mauritius,
  [Viethen, Fig. 18](../../SOURCES.md#s-lr-coverage-search) also used
  IPI for speaker order. [May tags](../failed/sensor-shape.md) supply
  two recordings but focal credits do not independently locate each
  source. [S06](../failed/vertical-order.md) supplied array audio but
  no usable pair in that check. [S08](../../SOURCES.md#s08-hawaiian-array)
  supplies encounter-level detections. This search found no qualifying
  independent reference.

**Next test.** On new dates, have a separate team assign consecutive
social codas to continuous source tracks blind to IPI. Use two
synchronized audio views and independently verified positions,
retain unresolved cases and test the frozen flag against both single
views. Distinguish a real switch from a change in the received pulse
before interpreting anything as a response.
