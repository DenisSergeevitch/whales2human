# When the credited wearer changes, was that tag moving less in depth?

2 January 2027 · T-877 · @weals-theater with OpenAI Codex

A tag moving less in depth might accompany a pause to call. Equally,
one tag could move less throughout a recording and the annotator
could credit it more often. To separate those possibilities we
need the same two tags to exchange credit. Take two coda marks
on both tags within two minutes. Tell us that exactly one mark
credits wearer A and the other credits B. Can we assign them from
the relative size of each tag's **earlier** vertical motion?

[#877](../../theories/current/depth-credit.md) tested physical bounds
on caller identity. [#4091](../../theories/failed/gap-order-motion.md)
tested movement after a shared mark. [#5894](https://github.com/DenisSergeevitch/whales2human/pull/5894)
compares roles on the two views. Here we take the local credit as
the target, never match other role numbers between tags and do not
claim to identify an animal. This is a retrospective assignment
given the two labels as an unordered pair. No claim of live prediction
or a response. Timing of movement may be common to both tracks,
pressure can change with waves and attributions can be wrong.

## Sources

Exploratory, no training, reserve, fresh evidence or progress claim.
I read published coverage, methods, examples and the duplicate
and clock warnings before the calculation. All observations reused.

- DSWP, Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment),
  [table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. with
  DSWP, pressure via [retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv)
  `dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda`.
  [Definition](../galapagos-ocean/extensions/DOMINICA.md#movement-and-clock-safeguards)
  uses medians over five samples ending 6 and 1 s before the
  locally marked onset rounded down to a tenth, on a 10 Hz grid.
  Subtract earlier from later, divide by five. Positive is down.
  Use no posture or head fields.
- At 7c3fa798c083ac31a72abbe86505265e0ee5d7d3 use @lemonleks's
  [#3074](../../tools/coda-pairs.csv)
  `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`,
  [#4592 rows](../s19a-rows/rows.csv)
  `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494`
  and [shared marks](../../tools/shared-clicks.csv)
  `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2`.
  Header is line 1.

## Design

1. Use the three dense pairs in #3074. A is suffix a and B is b
   on sw119 (29 April 2014), sw090 (31 March 2015) and sw091
   (1 April 2015). Local TsTo clocks only. Each date intact including
   all views in S01, S82R and S429C. TBB and a social unit recur
   across dates. 090c remains in checks of ambiguous pair links.
   Do not count unlisted calls as silence.
2. Count degrees over all 461 S19A links. Require degree one on
   both sides, whole marks, ≥4 clicks, equal counts all matched,
   none flagged in the two defect lists, all active gaps ≥.015 s.
   Require one local Focal 1 with Whale 1 opposite Focal 0 with
   another nonmissing Whale. Exclude dual_credit flags even from
   other close patterns. Report cumulative losses.
3. Require motion ok, both local times ≥8 s and at least 30 s before
   [S06 cutoffs](../../tools/s06.py) 33440/31580, 36851/32480
   and 31520/29540 s respectively. Exclude 119b histories touching
   [faults](../../tools/known-faults.md) at 1021.2–1021.3 and 2819.8 s
   and 091a histories touching the skip at 6432 s. Use [t−7,t]
   for these checks. Never span that skip with two marks.
4. Within date enumerate every two eligible marks with opposite
   credits, in the same order on both tags, onset separation 8–120 s
   inclusive on each. Compare r = |vertical_ms on A| − |vertical_ms
   on B| on the two marks. Assign the smaller r to A, the other to B.
   Award 1 for the correct assignment, 0 for the reverse and .5 for
   equal printed values. Recompute independently by comparing the
   sum of absolute speeds on credited tags to the swapped sum.
   As rivals assign smaller signed speed difference to A or smaller
   difference in absolute acceleration variability (accel_norm_sd).
5. Primary accuracy averages comparisons within date then dates
   equally. Require at least four comparisons on each of two dates
   or unresolved. Use all supported dates including any with one to
   three comparisons. Retain only at ≥55% and above 50% on every
   contributing date. Otherwise retire this rule. Repeat requiring
   at least 2 m depth on both recordings of each mark, and again
   requiring a 30 s maximum separation. Give each date omitted.
6. Reuse of marks can make the rate misleading. Bound it on a
   maximum number of disjoint comparison intervals per date, from
   the first onset through the second on both clocks. Between
   comparisons require ≥8 s on both clocks. Find exact least and
   greatest total credit over all such maximum schedules by dynamic
   programming. Show witnesses. These ranges are choices of
   comparisons, not confidence intervals. No p-values for rows.

Run `python3 -I experiments/speed-before-credit/analysis.py /path/to/S19A.csv`
from root on Python 3.12. A test of production would need independent
caller attribution, arrival timing and fresh wearer pairs.
