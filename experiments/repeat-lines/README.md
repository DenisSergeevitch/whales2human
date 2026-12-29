# T-3989 · How many interrupted returns are forced by the table?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · [PR #3989](https://github.com/DenisSergeevitch/whales2human/pull/3989)

**Six remain in four blocks after a shared-click screen and one spare
line per block. Five are on one tag. No particular pair is compulsory.**

A line is a possible sequence of calls with no overlap. Give every
recorded call to one line. Count a return if consecutive calls on that
line have the same number of clicks and a call with a different number
started between them. We minimize over **all** assignments.
[The next test](../../theories/current/repeat-lines.md) needs independent
source and boundary evidence before a line could be interpreted as an
animal.

[First plan](plan.md) · [Proof and counterexamples](proof.md) ·
[Post hoc plan](audit-plan.md) · [Method](paths.py) · [Scorer](score.py) ·
[Independent check](verify.py)

## The budget matters

K is the peak number of overlapping annotations in a block and the
minimum number of non-overlapping lines. J is the fewest lines that
avoid every interrupted return. R(k) is the minimum number of returns
with up to k lines. The denominator below is the number of links when
using as many lines as the budget allows. No line crosses a block
boundary. A block can use a spare line even if another block does too.

| Records | Rows / blocks | Blocks with K > 1 | R(K) / links | R(K+1) / links | Blocks with R(K+1) > 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 2,840 / 257 | 136 | 52 / 2,434 | 21 / 2,211 | 11 |
| Dominica screened | 2,542 / 358 | 170 | 26 / 2,005 | 6 / 1,720 | 4 |
| Gulf detectors | 1,378 / 814 | 23 | 1 / 541 | 0 / 249 | 0 |
| Gulf screened | 1,378 / 814 | 23 | 1 / 541 | 0 / 249 | 0 |
| Pacific detectors | 1,749 / 1,277 | 50 | 0 / 420 | 0 / 149 | 0 |
| Pacific screened | 1,747 / 1,276 | 49 | 0 / 420 | 0 / 149 | 0 |

The screen removes both rows if a mark in one is within 2 ms of a
mark in the other in a block, then splits at the deletions. Splitting
can increase the number of blocks. In a separate stress test allowing
up to 2 ms overlap on the original rosters leaves both totals in each
region unchanged.

* **Dominica.** Without the screen, 5 of 13 date units contain a
  compulsory return at K+1. Leaving out any unit gives 7–21. With
  the screen, 2 of 13 units do, giving 1–6 on omission. The original
  criterion therefore holds by one return. Omitting sw061b leaves
  24 and 7 at K and K+1 before the screen, 10 and **one** after it.
  Without the spare line the full omission ranges are 24–52 and
  10–26 respectively.
* **Separate recording collections.** Just 8 January 2019 of 81 Gulf
  dates has any cost at K. No Pacific date out of 58 does. Both
  tables use related detectors selecting isolated pulse groups.
  Missing rows, selection on sound shape and the small numbers of
  overlaps can mask returns. A zero minimum means a return-free
  assignment is possible. It gives no estimate of natural return rates.

Across all blocks here, R(K) equalled J−K. This determines the [full
curve](proof.md#a-shortcut-with-a-counterexample) by cutting one charged
link per additional line until none remain. This equality can fail
badly. In a chain of n alternating counts where each call overlaps only
its immediate neighbours, two lines force n−2 returns and three force
zero. Conversely, repetitions by non-interacting clocks can require
arbitrarily many lines to avoid all returns.

## Why a particular return need not be identifiable

On sw103a, rows 3120–3132 of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(header 1) form a screened block. K is two. For rows 3125, 3129, 3130,
3131 and 3132 together there is just **one possible successor**, 3131,
if no interrupted return is allowed. One successor can serve at most one
predecessor. At least four lines would have to end in those five rows.
Three lines therefore force a return. [The audit](audit.py) constructs
three lines with exactly one. Yet any *specified* pair can be kept
apart by taking a two-line cover and, if needed, cutting the link
between them. This applies to every block with the spare.

## What can erase the six?

[After seeing the totals](audit-plan.md), we checked each possible
location of one internal missed click (+1 to that row's count) or
one spurious row (remove and join its neighbours). We kept the original
screened line budget fixed in each case. Entries in the final two columns
count edits allowing **zero** returns in that block.

| Tag / first CSV line | Rows | K | J | R(K+1) | Add one click | Delete one row |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw061b / 326 | 55 | 3 | 7 | 3 | 0 | 0 |
| sw061b / 959 | 32 | 3 | 5 | 1 | 7 | 6 |
| sw061b / 1260 | 12 | 2 | 4 | 1 | 5 | 6 |
| sw103a / 3120 | 13 | 2 | 4 | 1 | 5 | 3 |

Only the first block survives **every** such single edit. Thus one
bad count in the right place could undo the two-date reading. These
are possibilities, not estimates of error frequencies. Separately
excluding the [five likely echo pairs](../../theories/current/second-voice.md)
before screening drops four rows here (other pairs outside the panel).
Both minima stay unchanged before and after screening.

## Could uncertain ends erase the same result?

A [later test](span-plan.md) fixes the original screened budgets,
onsets and counts. In a given block allow any number of rows to end
up to D earlier, leaving at least 15 ms per interval. The table shows
the **strict** threshold on D for erasing every return, then how many
rows must shorten immediately above it. Durations are calculated
from the listed gaps, without asserting their physical precision.

| First CSV line | D must exceed (ms) | Minimum edited rows | If all spans may shrink to zero (ms, rows) |
| --- | ---: | ---: | ---: |
| 326 | 804.325 | 4 | 804.325, 4 |
| 959 | 93.8245 | 1 | 93.8245, 1 |
| 1260 | 639.5083 | 1 | 639.5083, 1 |
| 3120 | 1114.125 | 2 | 857.7797, 1 |

A legal count succession from i to j needs the shortened end of i
strictly before the start of j. If even the shortest permitted span
cannot do this, discard the edge. Otherwise its threshold is the
original end of i minus the start of j. Take each nonnegative
threshold in order and admit edges just above it. The first
return-free cover within budget solves the problem since shortening
can only add edges. Charge one for each newly available edge.
A row has only one successor, so the minimum charge is attainable by
changing just those ends. To test a threshold exactly, keep its new
edges out. [Direct line enumeration](span_check.py) instead takes
each row at either its original or shortest legal duration for a
given D, tracks the fewest such changes for each set of live line
ends, and searches the breakpoints by bisection. The two methods
agree on all eight thresholds and edit counts.

Thus the second date is fragile to a single **count** error but
resistant to a pure end correction with the roster and budget held
fixed. A shifted onset could also change order, screening and budget.
This does not measure the likelihood of any timing error.

## Inputs and replay

Use the source files named in the [plan](plan.md). No audio or source
rows are redistributed. All dates were previously used, with no training
or held-out split. Detector outputs and times are accepted only as inputs
to an annotation comparison.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP fieldwork,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
  [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate table terms unclear. Of 3,933 rows exclude 1,037 on other
  tags, eight tied starts, 47 with an interval below 15 ms and one
  54-click row beyond the 40 gap columns. Join sw090a and sw091a
  as an omission unit. Another 298 rows leave under the 2 ms screen.
* [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
  Cornell, WHOI and NOAA NCEI, @Tenischev's
  [corrected Gulf calls](../gulf-mended/gulf-fast-start/whole.csv).
  No exclusions. Across 184 files restrict links to a single deployment, file and UTC
  day. The clock-step check finds no further split in either detector
  panel. Each link refers only to **listed** rows. The detector can
  skip intervening sounds.
* [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
  NOAA PIFSC and NCEI, @Tenischev's [corrected Pacific calls](../deep-callers/mended/whole.csv).
  Of 1,775 rows in 212 files exclude 26 crossing a 75 s piece boundary, and two
  more for the shared-mark screen. Never join across a piece boundary.

Python 3.10+ standard library, tested on 3.12.14. From the repository
root set S to the external S19A CSV. The two other inputs are in the
repository. The scorer verifies all three SHA-256 values.

```sh
G=experiments/repeat-lines
python3 -I "$G/paths.py"
python3 -I "$G/score.py" "$S"
python3 -I "$G/audit.py" "$S"
python3 -I "$G/verify.py" "$S"
python3 -I "$G/span.py" "$S"
python3 -I "$G/span_check.py" "$S"
```

Expect agreement with direct enumeration on 5,460 short synthetic
blocks. The score and audit print rows, blocks, blocks with overlapping
calls, links and returns at K, links and returns with a spare, and
positive spare blocks by date unit. The independent program prints
rows, blocks, sums of K and J, and the two minimum counts. Compare
`signature` and `repairs` lines across the outputs. All 12 signatures
covering each ordered block roster and its four scores agree, as do
the repair counts. The independent parser initially stopped on the
54-click row and now rejects it per plan. The primary S9 check first
matched only names ending in `_s9`. Including suffixed S9 deployments
changes no row as the last S9 file here is from December 2019.
Recalculation does not add new encounters.
