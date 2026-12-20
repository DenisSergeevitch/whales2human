# T-202 · When the same click looks less alike across tags

**Retire the general rule.** In all four comparisons on two Dominica
tags the spectrum changed more on switching receivers than on
switching apparent callers. In all four, swapping which calls went
together across tags actually gave a closer spectral match. The
direction reversed in a different setting. On a fixed Norwegian
array, 42 of 47 pairs favored the same event across receivers.

That difference matters for [T02](../current/shared-rhythm.md).
[#182](https://github.com/DenisSergeevitch/whales2human/pull/182)
struggled to recognize callers across days. Here we give a spectral
cue a simpler job. Can it link two recordings of **the same event**?
We cannot say that devices caused the earlier failure. No individual
identity, hearing or response is confirmed here.

[Plan before scoring](https://github.com/ildarshidullin-png/whales2human/blob/363b2c191bb94c21ef208135e1423715eea4728c/experiments/sensor-shape-plan.md)
· [Scorer frozen before Norway](https://github.com/ildarshidullin-png/whales2human/commit/db105f40b936c956a862c22cb076dc7e3fdc40c7)
· [Replay](../../experiments/README.md#spectra-across-receivers)
· [PR #202](https://github.com/DenisSergeevitch/whales2human/pull/202) · @ildarshidullin-png

## Two clicks and two receivers

At the end of the matched series, use timing to decide which
recordings go together. Then measure three distances. For two
events A, B and receivers 1, 2, average the two comparisons in
each row.

| Change | First comparison | Second comparison |
| --- | --- | --- |
| R, switch receiver within an event | A1 with A2 | B1 with B2 |
| C, switch event on one receiver | A1 with B1 | A2 with B2 |
| X, swap the links across receivers | A1 with B2 | B1 with A2 |

Use the root mean square difference of log power over 36 bins
from 1 to below 10 kHz, removing mean log power separately for
each view. This compares spectral shape after removing overall
level. Find the strongest absolute peak within 2 ms of the mark,
require three times the local background and taper a 3.5 ms
window around it. [Full specification](../../experiments/sensor-shape-plan.md).

Average distances across receiver pairs and eligible click indices
before dividing. R/C below one favors the same click across sensors.
R/X below one favors the correct links over swapping. Count one
vote per disjoint pair, including all its receivers. Report median
ratios. The two settings differ in signal type, selection, scale
and hardware. Do not pool them.

## Dominica · two tags, one day

Use [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
20 May 2018. The [launch inventory](../../experiments/README.md#other-recordings)
omits three sw140b recordings as overlapping views. We specifically
need those views. Reuse four sw140a files and compare with those
three. The exploratory timing search preceded the plan. No spectral
distances selected the files or pairs.

- Seven sheets give 177 series with 987 marked clicks across
  views. One series is too short. Match equal lengths ≥4 across
  tags with all gaps agreeing to 2 ms and unique in both directions.
  Require the onset offset within 15 ms of the median of the
  *other* links in the window. All 22 candidate links pass
  (111 matched click positions). Moving the offset by ±1 s gives
  zero either way. No series in b26 qualified here.
- Of nine links in a15/b19 and thirteen in a16/b21, nine credit
  **both** wearers and two neither. Keep only the eleven with
  exactly one focal mark. Four favor wearer a and seven favor b.
  Greedily pair opposite credits by smallest start separation
  within each window. Eight series form four pairs. Three have
  no unused counterpart. These are local assignment proxies.
- Check the first three indices on all four views per comparison.
  All 12 pass signal and separation checks. Moving every mark
  30 ms later gives 0/12 with signal support. This checks local
  energy only. A louder multipath arrival might still be selected.

Worksheet rows include the header. Each entry a/b links two
recordings of one series. The same row numbers in different
files are unrelated.

| Files a/b | First link | Second link | R | C | X | R/C | R/X |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 7/7 | 10/8 | 1.824 | 1.659 | 1.527 | 1.099 | 1.194 |
| 15/19 | 13/10 | 18/14 | 2.150 | 2.128 | 1.460 | 1.010 | 1.473 |
| 16/21 | 21/17 | 22/18 | 1.909 | 1.804 | 1.356 | 1.058 | 1.408 |
| 16/21 | 19/15 | 20/16 | 2.120 | 1.997 | 1.330 | 1.061 | 1.594 |

Median R/C **1.060**, R/X **1.440**, zero wins on either
comparison. This fails the planned R/C <1 ordering with at least
three pairs spanning both windows. Delete one pair and R/C ranges
from 1.058 to 1.061. Leave either window out and it is 1.055
or 1.060. The date itself cannot be deleted.

**Why would swapping help?** The true link compares a proposed
wearer's own tag with a remote tag. Swapping puts two focal views
together and two remote views together. Orientation, body coupling,
propagation or how focal marks were assigned could produce the
pattern. A fixed microphone response alone is not isolated.

- Six of 12 indices have at least one near-full-scale sample.
  Reject those, require five times background and tighten gap
  agreement to 1 ms. The two surviving pairs still lose both
  comparisons (median R/C 1.054, R/X 1.427), below the primary
  coverage floor. Changing the analysis window alone to 2 ms
  gives 1.060 and 1.432 on all four pairs.
- Ignoring roles gives ten pairs **including** the four above.
  Only 2/10 favor R over C and 1/10 favor R over X (medians
  1.080 and 1.103). The exception winning both, a15/b19 rows
  4/5 versus 6/6, has double credit for one and no focal credit
  for the other. This cannot identify their callers.

## Norway · three bottom hydrophones

[WhaleSonic, S09](../../SOURCES.md#s09-whalesonic), 19 and 21
December 2023. We chose the two 22:00 UTC files for high opportunity
counts in [#70](../current/bottom-pressure.md). Its unchanged
[detector](../../experiments/bottom_pressure.py) links peaks
by repeated delays on A1, A2 and A3. Each pair requires two
regular four-click histories separated in delay, with shared
peaks and fixed-shift echo patterns screened out. The 4–20 kHz
detection band overlaps the scoring band. No spectral similarity
threshold chooses the links.

Compare the latest two pulses in **every issued opportunity**,
irrespective of the next return. Reject reuse in time order and
within-receiver separations of 5 ms or less. Read the corresponding
raw 200 kHz windows. The following counts are pairs, not whales.

| Date | A1 peaks | Issued | Reused | Too close | Weak | Scored | R < C | R < X | R/C | R/X |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dec 19, last 5 min | 2,019 | 32 | 14 | 0 | 0 | 18 | 14 | 16 | .735 | .721 |
| Dec 21, 10 min | 1,914 | 53 | 23 | 0 | 1 | 29 | 28 | 29 | .778 | .770 |

The equally weighted mean of the date medians for R/C is **.757**.
Both dates clear the ten-pair floor, R/C ≤.8 and majority correct
link test. This is a **candidate for matching events on the array**.
Moving the marks 30 ms later leaves 0/48 supported. No scored
window reached the clipping flag.

- The individual receiver comparisons 1–2, 1–3, 2–3 give median
  R/C .798, .766, .682 on the 19th and .813, .733, .791 on the
  21st. All six favor the same event. Deleting a single pair
  leaves the equal-date statistic at .735–.778, deleting a date
  at .735–.778 (rounded). Within-date deletion ranges are
  .692–.779 and .769–.792. These measure sensitivity to omission.
- Fivefold background leaves 16 and 7 pairs (.735 and .838,
  equal-date .787). The second date would be underpowered alone
  by the primary rule. The 2 ms window gives .735 and .810,
  equal-date .773. Both checks retain the planned direction.
- The four R/C losses on December 19 all came from path IDs
  2454/2578. At reference ticks 28958088 and 28982026 the ratio
  was 1.141 and swapping also won. On December 21 the only R/C
  loss was 556/604 at 16961672 and 16972745 (1.054). Repeated
  paths and histories correlate the comparisons. Ticks are at
  50 kHz from file start. All cases are available with `--details`.

A repeated arrival path can be an echo. The recording log does
not verify species per pulse, and the extra December 21 date
lacks species confirmation. A matching emission can share details
that never recur in another click from that animal. This neither
replicates the tag study nor establishes a voice signature.

## Checks and next observation

Codex implemented the plan. A separate implementation rejoined the
Dominica worksheets and remeasured both settings from the FLACs,
using the same #70 detector for Norwegian opportunities. The four
tag comparisons and their controls agreed. All 117 accepted Norwegian
primary and sensitivity rows agreed to six decimals in R, C and X.
This checks computation. After scoring, we added click totals and
link diagnostics and verified unchanged predictions.

The next discriminating test needs **the same tagged callers
simultaneously recorded on a separate array**. Compare two remote
views with the wearer-to-remote comparison on those very calls.
Use locations independent of spectral shape, screen clipping and
reserve new dates. If remote views agree but wearer-to-remote
comparisons fail, that would narrow the problem to recording
geometry before attempting to name either participant.
