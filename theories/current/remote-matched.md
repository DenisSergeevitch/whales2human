# How much detection bias can hide inside the remote pause test?

T-1056 · [#4343](https://github.com/DenisSergeevitch/whales2human/pull/4343) · 28 December 2026 · @ormeilu with Codex · exploratory audit
of [#3704](remote-phase.md) and [#4267](https://github.com/DenisSergeevitch/whales2human/pull/4267)
· [Plan](../../experiments/remote-matched/plan.md) e8d7c6b331
· [Replay](../../experiments/remote-matched/README.md)
· [Pause guide](pause-summary.md)

**A single detection multiplier cannot get as low as 0.486 in this
particular control.** Even giving every ambiguous pair to the explanation
that short codas were lost after another call ended, the smallest
pooled multiplier outside ongoing calls is 0.639. But the same published
counts allow a calibration that helps on the largest block and one
that hurts. To decide which occurred we need the recovery counts
for intact pairs by block.

## What was measured

In the [original remote study](remote-shortage.md), one apparent voice
B started a coda 20 times within two seconds after another voice A
finished, against 33 expected at the same time since B last finished.
[#3704](remote-phase.md) screened similar rows and ended the history
20 ms before each competing time. It found 20 such starts among 173
returns against 28.78 expected from B's and A's recent activity. Its
fitted hazard ratio was 0.4855. B10 supplied 19 of those 20 and 107
returns. That study also planted the same short call at two alternative
times within a file, after a recent ending (E) and without one (C).
It used the same donor, level and elapsed pause for both.

The blind detector failed (1/98 E, 0/98 C). This audit concerns only
the ceiling obtained by granting perfect grouping of surviving peaks
at full amplitude. All clicks had to match timing and the apparent
voice. Recovery was 63/98 vs 55/98, with no complete matches in 196
unplanted controls. The 98 pairs used only 15 donors. Of the 75
other returns, four lacked a donor, 56 had only C alternatives, seven
only E and eight neither.

A start without a recent ending could still fall **inside** a call.
Removing those starts from each side separately gave 60/95 vs 41/64
in #4267. Here we discard both copies when either falls inside.
The published [counts](../../experiments/remote-phase/output.txt)
omit which copies went together by phase, so we allow every allocation
consistent with the file hit counts, pooled pair outcomes and pooled
overlap counts. Some allocations may be impossible on the actual clocks.

## A bound that does not need the missing labels

There were 32 pairs with both hits, 31 E only, 23 C only and 12 neither.
Removing 34 inside C slots takes 14 C hits and 20 C misses. Removing
three inside E slots takes three E hits and may duplicate earlier removals.
That leaves 61–64 pairs.

* At worst for E, the 34 C removals take 14 both and 20 E only.
  Take three further E only. E has 26 hits and C has 41. No removal
  can take more than 37 E hits or leave more than 41 C hits.
* At best for E, the 34 take 14 C only, all 12 neither and eight
  E only. Take three further both. E has 52 hits and C has 38.
  At least eight E hits must go with the 20 C misses. Each further
  C hit removed costs an E hit, increasing this ratio above one.

Adding half a hit to each count as in #3704 gives **0.639–1.364**
against 1.144 before screening. Raw ratios span 0.634–1.368. This
rules out the magnitude of the fitted pause for a single pooled
offset on fixed clocks under these controls. It leaves the direction
open. These bounds do not apply to humans marking calls, other
amplitudes, or [rebuilding pauses after missed starts](../failed/remote-reply-gap.md).

## Can a calibration travel?

For each held block, use the other blocks' E/C ratio r with half counts.
On held pairs assign each recovered side probability r/(1+r) for E
or 1/(1+r) for C. Count both hits when both succeed. Sum log gains
over equal probabilities. This scores **recovery**, in total nats,
separately from #3704's forecast of real starts. Ranges include only
supported cases and are not confidence intervals.

| Held block | Pairs before | Training r after screening | Gain before | Possible gain after |
|---|---:|---:|---:|---:|
| B01 (2022) | 28 | 0.193–1.246 | −1.375 | −23.045 to +0.637 |
| B06 | 2 | 0.654–1.400 | −0.079 | −0.182 to +0.190 |
| B10 | 67 | 0.111–13 | −8.724 | −64.837 to +1.511 |
| All 2023 | 70 | 0.143–13 | −11.019 | −65.456 to +1.511 |

B02, B08 and B09 have no pairs. B11 has one with no hits. B01 and
B06 can lose all held hits. B10 and all 2023 can lose every training
control hit. For B10, 20,368 of 21,632 distinct hit tables are scoreable.
These tables have no probability weights. The [full output](../../experiments/remote-matched/output.txt)
includes the reversed calibration and witnesses at both B10 extremes.

### Even knowing the pooled paired result can leave the sign open

After seeing the ranges we [asked](../../experiments/remote-matched/witness.md)
whether opposite answers require different pooled counts. These two
possible allocations retain **61 pairs each**, 18 in training
and 43 in B10, and the same pooled outcomes (24 both, 19 E only,
14 C only, four neither). Each has 24 training hits, with controls
recovered on at least half the training pairs.

| Training E, C | Held E, C | r | Gain vs equal | Gain vs reversed |
|---|---|---:|---:|---:|
| 13, 11 | 30, 27 | 1.174 | +0.058 | +0.481 |
| 15, 9 | 28, 29 | 1.632 | −1.936 | −0.490 |

Check in cell order (both, E only, C only, neither). Start with
(10,15,1,5) outside B10 and (22,16,22,7) inside. The both counts can
come from 10 in CETI22-027 and 7,2,9,0,0,4 in CETI23-203, 203b, 222,
223, 224 and 225 respectively, zero elsewhere. Keep (10,3,1,4) or
(9,6,0,3) in training and subtract from the pooled survivors to get
the held cells. In either case remove (5,12,9,8) for C overlap and
three more both for E overlap. These are counterexamples, not recovered
labels.

## What would settle it

For each block report just three counts after dropping whole pairs —
pairs retained, E hits and C hits. Those determine this score without
releasing marks. To measure real losses, annotate both phases blind
against a synchronized independent receiver with verified sources.

All data here come from #3704's printed summary of the same 16
[S62R](../../SOURCES.md#s62r-remote-codas) files, Project CETI and DSWP
recordings marked by the University of Haifa team. Dates are partial.
Pulse intervals can mix whales, echoes and sources. The two
[2022 tracks](../../experiments/id-bandnull-remote.md) do not establish
independent receivers. Whole-call grouping uses later clicks. No
movement, direct arrival or individual response can be inferred.
Codex designed the audit and checked all B10 tables by a second enumeration.
The main plan preceded scoring. The stricter diagnostic was committed
as c94e9dc9dd after seeing the ranges and before searching for its two
examples. Both calculations and the separate check ran locally before
the draft opened on 28 December.
