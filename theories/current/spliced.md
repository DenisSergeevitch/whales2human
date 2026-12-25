# The third gap improved continuation matching by 2.1 and 16.0 points with uncertain gains

T-694 · [#694](https://github.com/DenisSergeevitch/whales2human/pull/694) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 8eb7b72](https://github.com/weals-theater/whales2human/commit/8eb7b729ed9e634b6eaebf3eb8c2d40b4511a2d5) · [Replay](../../experiments/README.md#assigning-two-masked-continuations) · [Independent code](../../experiments/spliced_check.py)

**Inconclusive.** Given the beginnings of two marked sequences and
two continuations, the third gap helped return each continuation to
its original sequence more often than the median of the first three
gaps. The main Pacific gain fell short of five percentage points.
Both 95% date intervals included zero.

## What we hid

Use [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas) and
[Beguš S03](../../SOURCES.md#s03-galapagos-codas) separately. These
records have been studied before.
[#654](https://github.com/DenisSergeevitch/whales2human/pull/654)
hid one click with the rest of the sequence given.
[#671](https://github.com/DenisSergeevitch/whales2human/pull/671)
forecast a ratio after a known pause. We hide the fourth interval
of each call and which opening belongs with each continuation.
No parameters were fitted.

Count positive intervals from the start within the declared length
where present. Require at least six. Check unique source keys.
Within each date and exact interval count, sort by opening median,
breaking ties by CSV line. Pair consecutive rows without reuse and
remove leftovers. Exact length uses information about later clicks,
so this is a retrospective matching test. The sizes of the hidden
intervals play no role once eligibility is determined.

| Source | Rows | Invalid date | Too short | Unpaired | Pairs | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 | 24,237 | 36 | 17,704 | 647 | 2,925 | 195 |
| S03 | 687 | 0 | 554 | 47 | 43 | 14 |

For each possible assignment sum the squared distances between
log opening pace and the mean log duration of gaps five and six.
Use the third gap, the first or the median of the first three.
Choose smaller total cost, ties within 1e−12 split credit equally.
A separate calculation factored the cost difference into two log
contrasts and checked every assignment.

## What the comparisons show

| Mean accuracy by date | Pairs | Median | Third | First |
| --- | ---: | ---: | ---: | ---: |
| S02 | 2,925 | .6404 | .6616 | .5991 |
| S03 | 43 | .4599 | .6196 | .4825 |
| S02 median ratio ≤1.25 | 2,609 | .6099 | .6301 | .5584 |
| S03 median ratio ≤1.25 | 30 | .3125 | .5375 | .5000 |
| S02 round to ms and re-pair | 2,925 | .6374 | .6575 | .5976 |
| S03 round to ms and re-pair | 43 | .4527 | .6374 | .4626 |

With pooling the third gap earned 1,844.5 vs 1,752 credits in S02
and 28 vs 23 in S03. The two rules gave equal credit on 1,848
and 28 pairs respectively. Third beat median on 598 S02 pairs and
lost on 479. It won on ten S03 pairs and lost on five. On S03 CSV
lines 302 and 301, the median chose correctly and the third gap
crossed the continuations. On lines 672 and 6 the reverse happened.
Line numbering includes the header.

The program prints every date. For S02, 78 dates improved, 63 tied
and 54 worsened. Gain +2.12 percentage points, 95% paired date
bootstrap limits −.82 to +5.13, date deletion range +1.61 to +2.47.
For S03, five improved, seven tied and two worsened. Gain +15.97
points with limits −3.57 to +38.11 and deletions +9.51 to +21.04.
We used 10,000 draws per archive. The positive lower limit on the
rounded S03 challenge cannot replace the original comparison.

Matching on the median deliberately makes the median contrast
small. The design asks what helps separate similar openings.
Repeated animals and annotation procedures may reduce independence.
No natural break, caller, recipient or echo is verified. The next
test requires independently traced continuations on new dates.
