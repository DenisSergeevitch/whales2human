# Can a fixed personal timing plus an unrestricted day shift be checked?

27 December 2026 · exploratory audit on spent Dominica recordings.
Performed by: @weals-theater (with OpenAI Codex)

[SeiOkami's #1734](../../theories/current/ipi-reference-date.md) ranked
a returning name correctly in 11/11 comparisons. On those same tags, can
any contrast of deployment medians contradict a stable personal pulse
interval (IPI) plus a common offset for each date? A second comparison
uses the historical codas of [@alitsvin's #1195](../individual-repeat.md).
We know both papers, the catalogue headers, published coverage and the
repeat list in [the ledger](../../SOURCES.md#which-recordings-overlap).
We have not computed the contrasts. This tests the layout of observations
and recorded cell values. It neither regrades those forecasts nor tests
a listener, call order or unobserved population means. No new encounters
or translation checks. No claim of verified emitters.

## Tables and exclusions

Use the full pinned CSVs, UTF-8 with optional BOM. Read numerical values
as exact decimals. Keep dated tag views together. No other releases.
Print all included dates, exclusions, tag/cell and row counts.

1. **Primary.** [S19A](../../SOURCES.md#s19a-retagged-deployment)
   `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
   Use one edge for every distinct (wearer, date) with any named focal
   role-1 row. Require literal `Focal=1.0`, `Whale=1`, nonempty `Name`
   other than `UNID`. Abort on conflicting named wearers of a tag. Use
   tag characters 3–5 (one based) for dates as in the
   [#1734 plan](../ipi-reference-date/plan.md), avoiding mixed month
   strings. In order, 106 114 119 are 2014-04-16, 04-24, 04-29,
   061 078 085 090 091 097 100 are 2015-03-02, 03-19, 03-26, 03-31,
   04-01, 04-07, 04-10, and 103 115 133 134 are 2016-04-12, 04-24,
   05-12, 05-13. Exclude unknown codes by stopping. No timing statistic
   in this widest design. For every unordered pair of names, add both
   on one fresh hypothetical date and count how many pairs increase
   contrast dimension, including the subset that already shared a day.
2. **Anchor to #1734.** Among all focal role-1 rows with integer
   `nClicks` 3–41 and the first `nClicks−1` ICIs positive and finite,
   remove both sides of any cross-tag same-date pair of equal length with
   every corresponding gap within 0.002 s inclusive (no onset condition).
   Then require a nonempty `codaNUM2018` unique across the input, named
   wearer as above and IPI1–3 finite in [1,7] ms. Require ≥5 retained
   rows and exactly one name per tag. Take the median of the three IPIs,
   then the median of those medians per tag, then median across eligible
   tags of one name/date. Average middle two for even counts. Count
   all ordered query/positive/alternative tag triples with the first two
   sharing a name on different dates and the last two having different
   names on the same date. Count strict nearer-positive wins, ties and
   losses, not the calibrated cutoff. Recompute after additionally
   excluding every S19A line in either column (`line`, `other_line`,
   header 1, including parts) of [#3074](../../tools/coda-pairs.md)
   `tools/coda-pairs.csv` where `table=S19A`, SHA-256
   `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`,
   just before requiring five rows. This severe check loses valid views.
   The first screen can miss duplicates. Focal can track loudness.
   [Known faults](../../tools/known-faults.md) include blank labels on
   133b, shared clicks and missed codas. Do not impute any of them.
3. **Different design, different measurement.** Use historical
   [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
   `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
   Reuse [#1195's selection](../individual-repeat-plan.md), without its
   target/template split. Parse complete day/month/year or day-month-year
   in 2005–2010 inclusive. Require exactly five clicks, CodaType
   `1+1+3` or `5R1`, positive finite ICI1–4. Drop all copies of repeated
   (date, ordered four gaps) before requiring stripped IDN in the indicated
   Unit. F 5703 5727 5722 5560 5561 5130 5563, U 6035 6058 5151 5562,
   J 5978 5987 5979 5981, A 5586 5720 5712. Within each type separately
   use each (IDN, date) mean summed gap duration in ms. Also restrict to
   cells of ≥5 calls. Ignore row order. Date is an observation group,
   not necessarily shared surroundings. Types and identities are labels.
   This tests duration, not #1195's normalized gap shares.

## Decision and checks

One edge per distinct cell. For each panel count vertices V (names
and dates separate), edges E and nonempty connected components C.
The number of linearly independent contrasts eliminating name and day
is E − V + C. Count cells whose endpoints stay connected without that
cell. Predict zero contrasts even on the wide S19A panel. One or more
refutes the design prediction. Expect at least one in each unrestricted
historical type. No contrast means untestable even at infinite precision
on those cells. One contrast means a possible check, not replication.

For each measured panel minimize the maximum absolute cell error over
all real name and day offsets added together. Compute exactly as the
largest absolute alternating sum around a simple cycle divided by its
edge count, zero if no cycles. Contrast with name alone and day alone
(half the largest within-group range). Report a maximizing cycle if
positive. On historical duration test if the minimum exceeds 8 ms,
the most any mean could move from perturbing each of four gaps by up
to 2 ms with rows fixed. This imports #1734's matching scale as a stress
test, not a bound on sensor error or sampling noise. For IPI report raw
ms, with no error cutoff. Drop each day and each name in turn from every
finished panel. Give ranges of dimension and, when measured, error.
Call a historical excess deletion-robust only if every deletion retains
a contrast and stays strictly over 8 ms. No p-values or causal reading.

Check a synthetic tree and a two-name, two-day square (all cells 10 ms
except one at 50, so a 10 ms minimum). Verify dimensions by independent
matrix rank and errors by linear programming to 0.000001 ms. Investigate
any discrepancy before claiming a result.

Replay from root with `python3 -I experiments/wearer-cycles/score.py S19A.csv DominicaCodas.csv`.
