# T-215 · Changes between clicks did not reliably identify a caller

**Retire this identification rule.** On later dates the classifier
using spectral changes gave 20 names. Only one was correct. It
also recognized that call with the clicks reversed or with the
spectra withheld. A separate two-tag test improved on mean spectrum
for matching events, but all four main pairs had a possible
clipping problem.

[T02](../current/shared-rhythm.md) · [PR #215](https://github.com/DenisSergeevitch/whales2human/pull/215)
· @ildarshidullin-png · [Plan before fitting](https://github.com/ildarshidullin-png/whales2human/blob/4f9b59f4395df559ca0179650e4fd01f2dda8719/experiments/spectral-change-plan.md)
· [Frozen scorer](https://github.com/ildarshidullin-png/whales2human/commit/30a446cde5a6c2ca2f037a52b4e9d33dc9cfcb83)
· [Replay](../../experiments/README.md#spectral-changes-between-clicks)

## What should cancel?

A coda is a series of clicks. A receiver that adds the same offset
at each frequency to all three log spectra would disappear from
their differences. Beam angle, body coupling, echoes, clipping
and background noise may vary between clicks. Differencing can
also remove stable characteristics of the animal.

Following [#182](https://github.com/DenisSergeevitch/whales2human/pull/182),
at the end of one annotated coda compare two ways to summarize
the first three clicks. Take log power from 1 to below 10 kHz
and remove the frequency mean separately per click. Call the
resulting profiles a, b and c. **S** is their mean. **D** keeps
the signed changes b−a and c−b side by side. Averaging the changes
would discard the middle click. The direction control reverses
the three spectral profiles only for the query.

This is exploratory work on previously studied recordings. The
question matters for following partners across days. No listener,
response, intent or named individual is established by the test.

## Naming a caller across dates

Use the [Assayag et al. retagging](../../SOURCES.md#s19a-retagged-deployment)
for a focal tag wearer and click intervals. Require a matching
nonempty name and series duration within 1 ms in the
[Beguš et al. catalog](../../SOURCES.md#s58b-spectral-labels).
Match the [38-bin subset of published spectra](../../SOURCES.md#s182c-click-spectra)
by series and click number. These annotations share recordings
and may use acoustic information. The names are proxies. No
remote recording supplies an identity here.

| Sequential accounting | Development | Historical replay |
| --- | ---: | ---: |
| Input series / clicks across views | 2,992 / 17,095 | 941 / 5,270 |
| Outside focal selection | 1,876 | 634 |
| Length outside 4–41 or incomplete gaps | 8 | 7 |
| Competing focal on another tag, all gaps within 2 ms | 90 | 19 |
| Missing valid matched credit | 63 | 57 |
| Invalid internal pulse interval | 1 | 0 |
| Count differs from spectral indices | 8 | 2 |
| Eligible series / clicks | **946 / 4,990** | **222 / 1,146** |

No further loss on duration or first-three spectra. We used the
stricter index check from #182 for every model, including its
mean-spectrum baseline. The 12 and 24 April 2016 recordings
contributed no eligible series.

Hold out each entire [development date](../../experiments/README.md#which-recordings-count)
once. Then use only those seven dates for training on the later
replay. The previous studies already used these dates. We froze
the scorer before replay and did not tune any settings on it.
Only FORK returned in development. TBB and JOCASTA returned later.

Enroll a name with at least five eligible series on a training
date. An outsider is absent from that library. Standardize features
on enrolled training rows and learn one center per name, averaging
its eligible daily means equally. Give equal weight to the mean
squared distance in each block. P is the median interval between
pulses **inside** the first three clicks. T uses the first two
**between-click** gaps, duration and count on a log scale.

Take the nearest unique name only within a cutoff learned from
training calls compared with other names. The fifth percentile
is a heuristic. Errors on strangers may exceed 5%. Measure
correct / known and named / outsider separately, weighting dates
equally within each rate. The score averages recall and correct
rejection. Abstaining on every call gives .5000.

| Model | Dev right / 295 | Wrong known | False / 651 | Abstain | Score | Later right / 87 | Wrong known | False / 135 | Abstain | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P + T + D** | **19** | 13 | **43** | 871 | .5072 | **1** | 0 | **19** | 202 | .4243 |
| P + T + S | 26 | 40 | 22 | 858 | .5253 | 0 | 1 | 24 | 197 | .3789 |
| P + T | 10 | 7 | 62 | 867 | .4990 | 13 | 0 | 32 | 177 | .4411 |
| D | 0 | 4 | 61 | 881 | .4814 | 2 | 0 | 11 | 209 | .4849 |
| S | 2 | 30 | 22 | 892 | .4922 | 4 | 0 | 8 | 210 | .4887 |
| P + T + reversed D | 14 | 11 | 37 | 884 | .5060 | 1 | 0 | 18 | 203 | .4418 |
| Force P + T + D | 95 | 200 | 651 | 0 | .1497 | 24 | 63 | 135 | 0 | .1120 |
| Force P + T + S | 101 | 194 | 651 | 0 | .1751 | 21 | 66 | 135 | 0 | .1037 |

**Decision.** Both samples exceed ten cases on two dates per rate.
The full change model lost to the full mean model in development
(−.0181), then improved on it (+.0455) on replay. The planned
consistent improvement failed. Date-weighted recall was 6.87%
then 0.81% against a 50% floor. False naming rose from 5.43% to
15.94% against a 10% ceiling. Even accepting all nearest names
gives only 29.95% and 22.40% date-weighted recall for PTD.
Loosening the cutoff alone cannot meet the floor.

### Where the errors occurred

| Date | PTD right / known | Other name on known | PTD named / outsider | PTS right | PTS named / outsider |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | — | — | 0/81 | — | 1/81 |
| 2014-04-24 | — | — | 0/28 | — | 0/28 |
| 2014-04-29 | — | — | 0/17 | — | 0/17 |
| 2015-03-02 | — | — | 1/369 | — | 6/369 |
| 2015-03-19 | 6/69 | 2 | 0/26 | 4/69 | 0/26 |
| 2015-03-26 | 11/194 | 10 | — | 20/194 | — |
| 2015-03-31 | 2/32 | 1 | 42/130 | 2/32 | 15/130 |
| 2015-04-01 | 1/41 | 0 | 0/42 | 0/41 | 0/42 |
| 2015-04-07 | 0/15 | 0 | — | 0/15 | — |
| 2015-04-10 | — | — | 14/76 | — | 15/76 |
| 2016-05-12 | 0/31 | 0 | — | 0/31 | — |
| 2016-05-13 | — | — | 5/17 | — | 9/17 |

Keeping fits fixed and dropping one scoring date gives PTD scores
.4972–.5356 and .3804–.4580. The sign of its difference from PTS
persists within each panel. Deleting a true name gives .5018–.5341
where defined and .3845–.4484. Removing FORK leaves no development
recall. Removing LAIUS reverses the later gain to −.0155. These
are influence ranges. Calls on a day are correlated.

The sole replay hit was TBB, S19A row 2584 including the header,
coda 7523. PT and reversed PTD also got it right. All thirteen
SOPH mistakes went to FORK, including row 2942, coda 7878. Six
LAIUS calls went to ATWOOD or FRUIT. In development, PTD called
FORK's coda 6273 ATWOOD where PTS was correct.

## Can two tags match the same event?

Test the proposed cancellation separately on [S04](../../SOURCES.md#s04-may-recordings),
20 May 2018. Rebuild the [#202 links](https://github.com/DenisSergeevitch/whales2human/pull/202)
from timing alone. Seven worksheets contain 177 series and 987
click marks across views. Match equal lengths ≥4 with every gap
within 2 ms and the onset offset within 15 ms of the other links'
median. All 22 unique links pass, nine in files a15/b19 and
thirteen in a16/b21. Shifting the offset by ±1 s leaves zero.

Nine links credit both wearers and two neither. Of eleven
single-credit links, pair opposite assignments within each window
by nearest starting times on tag a without reuse. This leaves
four pairs and three unpaired links. Ignoring roles gives ten
pairs **including the same four**. Every pair had all three
initial clicks on both receivers with adequate peak support and
no competing mark within 5 ms. Multipath is still possible.

Compare the two true links across receivers (R) with the two
exchanged links (X), averaging root mean square distances within
each pairing. R/X below one favors the timing match. Compare also
with switching events at a fixed receiver (C). S here averages
the three spectral profiles **before** taking a distance. In
#202 distances were averaged after individual comparisons.
The reversal changes only tag b's click order.

| Files | Worksheet rows a/b, first and second series | Mean R/X | Change R/X | Reversed R/X |
| --- | --- | ---: | ---: | ---: |
| 15/19 | 7/7 and 10/8 | 1.3364 | .9984 | 1.2104 |
| 15/19 | 13/10 and 18/14 | 1.5411 | .9730 | .9786 |
| 16/21 | 21/17 and 22/18 | 1.4589 | 1.0210 | 1.1267 |
| 16/21 | 19/15 and 20/16 | 1.7084 | .9048 | .9450 |

D clears the planned **event** screen with 3/4 wins against
0/4 for S and 2/4 for reversal. Median R/X is .9857 and R/C
.9626 for D. But the first win is just 1.307784 against 1.309875.
Omitting one pair leaves median R/X .9730–.9984. Keeping just
one window gives .9629 or .9857. All are from one date.

Three challenges limit this signal.

- Without roles D wins 6/10, S 1/10 and reversal **also 6/10**.
  Median R/X for D is .9953, ranging .9858–1.0130 by window.
  D beats C only 4/10 times (median R/C 1.0446).
- With 2 ms windows instead of 3.5 ms, D retains 3/4 wins, yet
  the blind comparison falls to 5/10 (median R/X 1.0064).
- Every opposite-role pair has at least one sample near full
  scale in a required view. Excluding such pairs leaves **zero**
  for the main test and two blind pairs with one win. A change
  uses both endpoints. Dropping only the distorted click would
  change the feature being tested.

Correct links switch from a wearer's tag to the other tag.
Swapping preserves focal status. A benefit on that comparison
could reflect reduced sensitivity to viewing conditions. It
does not show that a signature persists in a different coda.

## Reproducibility and next test

Codex planned and ran the study. An independent implementation
rebuilt all 1,168 naming cases and matched all 9,344 nonconstant
decisions. A separate direct Fourier calculation matched the
recorded distances and ratios to six decimals across both tag
window widths. These checks reuse the same data. The code and
cutoffs were frozen before the historical replay.

Next, record several independently identified callers on
synchronized, unclipped tags and an array across dates. Require
the same-event match first, then test a **different** coda from
the same caller against a rhythm-matched stranger. Reserve
whole days and devices and keep an unknown option.
