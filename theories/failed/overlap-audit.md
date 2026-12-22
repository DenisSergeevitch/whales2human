# Did shared clicks hide an interruption?

[T-11](overlap.md) · @Waland2 · [#183](https://github.com/DenisSergeevitch/whales2human/pull/183)
· [Plan](../../experiments/overlap-audit-plan.md) · [Replay](../../experiments/README.md#shared-click-audit)

**No excess of rhythm breaks appeared.** I suspected that assigning a
click to several calls had masked a response. I found repeated annotations
in the July 2023 birth data, including one ending counted twice in
[F03](one-click-left.md) and [W01](../../discoveries/closing.md).
None of the complete interruption pairs used those disputed rows.
The original results were known. This is an exploratory audit.

## Two answers after the same six clicks

In [Aluma et al., S05](../../SOURCES.md#s05-birth-encounter), look at
`CETI23-283`, CSV rows **2005 and 2006**, counting the header as 1.
They carry different track numbers. All 22 times of the shorter row
occur in the longer one. The first six coincide, then row 2005
includes an intervening mark. The last two gaps before that choice
are 42.31 and 43.11 ms, averaging 42.71 ms.

| Annotation | Next gap | Change from pace | Break over 20%? |
| --- | ---: | ---: | --- |
| 2005 | 23.77 ms | 44.3% shorter | Yes |
| 2006 | 44.91 ms | 5.2% longer | No |

Of 15 row pairs with at least three identical initial marks followed by
two different next times, five had regular prefixes. Only this pair
gave opposite break labels. It illustrates an ambiguous outcome. T-11
already rejected such competing prefixes.

- The 5,731 rows have 31,367 slots. Removing three internal repeats
  within rows gives 31,364 marks, the count in the
  [paper](https://doi.org/10.1038/s41598-025-27438-3). There are
  **30,686 distinct segment–time combinations**. Across 16 of 17
  segments, 629 times occur on multiple rows, involving 312 rows.
  There are 56 groups of identical full time sequences, 61 surplus
  rows if one per group is kept. In `CETI23-293` rows 5241–5246
  have exactly the same five times under numbers 1–6.
- In 193 row pairs at least one time coincides. **140 share at least
  three distinct times**. Shifting one row relative to the other by
  ±1 through ±10 ms gives zero such pairs at every offset. Allowing
  2 ms error and matching ordered clicks one to one gives **238**
  pairs versus 0–4 at each of 20 wider offsets. These comparisons
  preserve gaps. They are diagnostics, not independent trials.
- Times are summed within a recording and compared at integer
  nanoseconds. This is a numerical convention. The study used one
  hydrophone. Coincidence, unresolved paths and alternative grouping
  can all matter. Neither an exact time nor a track number establishes
  a whale's identity. [#159](https://github.com/DenisSergeevitch/whales2human/pull/159)
  separately reconstructed these numbers from timing and row order.

## What happened to the next gap?

At B's click k (at least the third), did A start inside B's latest
gap? Both recent gaps must be 30–300 ms, the larger at most 1.2 times
the smaller. Predict that B's next gap will differ by over 20% from
their mean. On tags B is the marked wearer and A any marked
non-wearer. At the birth they are local tracks only.
[#11](https://github.com/DenisSergeevitch/whales2human/pull/11)
matches another call with no such entry by recording, B label, k
and both prior gaps. That controls for natural changes at that point
in the rhythm. Reference calls can come later. An entry is measured
at the recorder. We cannot tell when B heard it or exclude a change
already underway. Missing annotations cannot establish silence.

Keep the original matches. Reject an entry if any other row has a mark
within 2 ms of A's first click through the decision. Across **420**
matches there was one such entry, no exact tie. In `CETI23-279`,
1190 has a mark 0.69 ms before 1192 starts. Both B (1191) and its
control (1156) were already missing a next click. Retrospectively
screening all of A, B and the control for shared times drops four more
incomplete pairs. The wider screen flags 124 additional birth rows
and removes no further pair.

**Tagged recordings.** [S01](../../SOURCES.md#s01-dominica-dialogues)
and [S04](../../SOURCES.md#s04-may-recordings) reuse the original
[selection and exclusions](overlap.md#how-many-comparisons-disappeared).
No fitting or spent dates. In 2,852 calls with 16,134 marks only two
times coincided across rows, both starts on March 2 (885/886, 967/968).
The result stays **12/24 vs 12/24** from 38 matches on nine candidate
dates. All five [scored dates](overlap.md#what-survived-the-checks)
tie, including the 14 pairs on March 2. Weighting dates equally
gives zero excess even after any one omission. All 32 sign flips tie.
The earlier check gives 1/12 each, ≥50 ms lead 9/12 each and shifting
entries a second earlier 4/5 each. The cross-tag wearer screen removes
no complete pair. This misses both the +10 percentage point target
and the 30-pair floor. The missing-outcome bounds remain −50.57 to
+41.41 points.

**Birth recording.** One encounter. Of 382 original matches, 381 pass
the entry screen. Only 181 have two usable continuations. Breaks
occurred in **120 vs 125**, with 13 entry-only and 18 control-only.
With ≥50 ms lead, 97 vs 101 of 138 broke. One interval earlier
the counts were 29 vs 33 of 44 where that check was possible.
In `CETI23-277` row 17 entered during row 16, which kept pace at
234.23 ms while control 180 broke at 160.90 ms. Removing that segment
alone changes the difference from −2.76 to +0.63 points. The range
over all segment omissions is −6.04 to +0.63 points. Assigning every
unknown against or for the prediction gives −50.13 to +48.29 points.
These are sensitivity bounds. There is no between-encounter uncertainty
estimate from this day.

## Could duplication change who got matched?

[After scoring](../../experiments/overlap-audit-plan.md#after-the-fixed-pair-screen-before-rematching),
rebuild birth matches before looking at continuations. Each line starts
from the original rows. Keep the remaining labels unless explicitly ignored.

| Input | Matched | Complete | Breaks with entry | Controls | Complete pairs lost / added |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 382 | 181 | 120 | 125 | 0 / 0 |
| First of each identical sequence | 384 | 182 | 121 | 124 | 1 / 2 |
| Last instead | 385 | 182 | 121 | 126 | 0 / 1 |
| Withhold all 312 sharing a time | 381 | 183 | 121 | 126 | 0 / 2 |
| Ignore labels | 398 | 190 | 126 | 127 | 73 / 82 |
| Shift starts a second earlier | 232 | 101 | 60 | 64 | 181 / 101 |
| Ignore labels and shift | 478 | 200 | 112 | 111 | 181 / 200 |

For example, rows 629 and 630 have identical timings in `CETI23-278`.
Keeping 629 alone changes B 684's control from 838 (break) to 629
(no break). Arbitrarily choosing one credit can change a score.
The shifted starts use future information as a placebo only.

## Where the same ending counted twice

Both 2005 and 2006 trigger on the **same 169.77 ms interval** at
clicks 22 and 21 respectively. Both end one click later at the same
time. The [ending replay](../../discoveries/closing.md) counts two
successful rows. Treating these as independent endings would be an
error. This is the only repeated trigger–end time pair among 84
birth forecasts.

Withhold every row sharing even one time before matching peers. This
deliberately excludes possibly valid rows. Six eligible rows go,
including one abstention (2111) and five hits (1243, 2005, 2006,
4792, 4793). The last two share only their start exactly, but 18
marks align within 2 ms. The wider screen removes no additional
eligible row.

| Birth sample | Eligible / abstain | Exactly one left | Within two | Matched exact vs expected | Matched within two vs expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 96 / 12 | 42/84 | 79/84 | 37/76 vs 12.83 | 72/76 vs 42.17 |
| Withhold shared rows | 90 / 11 | 38/79 | 74/79 | 35/73 vs 13.67 | 69/73 vs 38.83 |

This qualifies the birth denominator. W01 still beats matched peers
here. The Pacific failure of the exact-count rule is unchanged.

**Verification.** Codex designed and ran the audit. A separate local
calculation used the journal workbook, decimal sums, SQL joins,
dynamic programming for the 2 ms check and direct matching with
fractional distances. It reproduced every original and rematched
pair and outcome, the coincidence counts and both ending comparisons.
The [public replay](../../experiments/README.md#shared-click-audit)
includes a CSV–workbook check. These are the same annotations.
A clean clone on Python 3.11.18 gave the same output as 3.14.6.
A decisive test needs new dates with independently located sources,
direct arrivals and continuations marked blind to the proposed cue.
