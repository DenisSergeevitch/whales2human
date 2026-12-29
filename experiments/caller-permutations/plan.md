# Can a deliberate reassignment of caller names defeat a relation that survives random shuffles?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory plan before the bounds and search. Prompted by
[@sergey-nechaev's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4041#issuecomment-8140400826).
I know the results reported there, including positive gains in
20 random reassignments per scenario, and the previous fits by
@lebedevilya in [#3181](https://github.com/DenisSergeevitch/whales2human/pull/3181)
and [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027).
[#4041](https://github.com/DenisSergeevitch/whales2human/pull/4041)
lets an adversary remove disputed entries but keeps all surviving names.
Here keep the calls and change which name goes with each. A few random
draws cannot settle the universal claim. This is a new test on the
same observations, with no external confirmation.

## Predictions and rivals

I expect the sign of the opening-to-closing slope to survive **every**
name permutation within date and type in both archives. I predict at
least one reassignment within date alone can erase **held-date gain**
in at least one archive. These are separate predictions. Test slope
and gain under both rules and report all four decisions in each archive.
A nonpositive slope or gain defeats its corresponding positive claim.
A strict positive lower bound defeats a proposed reversal. Absence of
either gives an unresolved result. Include the benchmark that pools
all names within each type. Random errors, a systematic assignment of
unusual calls to a different source, and the sound differences between
types are different explanations.

## Data and comparison

Reuse [the reference sample](https://github.com/weals-theater/whales2human/blob/d647b9126795088162bf34fee7b938d846d0aef0/experiments/ambiguous-links/plan.md)
with the following rules. No audio or external contact. SHA256 pins

* [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv,
  Sharma et al. with CETI and DSWP,
  `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
* [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV,
  Assayag, Gero, Paradise and Diamant with DSWP,
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
* [Pair list](../../tools/coda-pairs.md) by @lemonleks,
  `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`

Use each catalogue separately. They share recordings. Require positive
integer IDN and, for S19A, Focal equal to one. Strip Date and replace
slashes by hyphens and Hebrew month names by month number. Parse
day-month-year or ISO year-month-day. Drop invalid dates. Take stripped
CodaType or guy_coda_type respectively. Exclude empty, noise, i, na,
#n/a and values ending in -noise ignoring case for these exclusions.
Require integer 4 to 10 clicks and all m measured gaps finite and
at least .015 seconds, with m one less than clicks. For links in
DominicaCodas or S19A with both endpoints eligible drop click_twice
if specified, otherwise the larger line number, header counted as one.
Freeze this sample before changing names. Do not repair timing, clock,
boundary, attachment or duplicate errors.

Use x = natural log of the mean of the first m−2 gaps and y = natural
log of the final gap, omitting the penultimate gap from both. Decimal
precision 60, half even, rounding logs half even to 12 places. In each
(name,type) cell center x and y, then sum products and squared x
deviations across rows for Mxy and Mxx. Use β = Mxy/Mxx if Mxx > 10⁻¹²,
else zero. For each held date recalculate β and cell means from all other
dates. Require two training rows in the test cell. Gain is absolute error
of the cell mean ȳ less that of ȳ + β(x−x̄), averaged over scored calls
within date then equally over dates with scores. No scored date means
undefined, not a reversal. At the original names require 2732 and
1294 calls with gains +.043422 and +.073755 within .000001 respectively.
The names are labels local to the catalogues. Both type and length are
known only after completion. This is a within-call diagnostic, with
no identified listener, response horizon or real-time forecast.

## Bounds and attempted refutation

1. Allow all name permutations within each (date,type) stratum.
   Counts in every training and test cell stay fixed. For any direction
   z = ax+by bound the centered sum of squares in each cell by relaxing
   other cells' competing demands on rows. For its fixed quota in each
   date, minimize over a common center the sum of distances squared to
   the nearest allowed rows. At a fixed center these are consecutive
   after sorting. Check all changes of the nearest set at midpoints
   and their stationary means. For upper bounds use the total within
   type or sum farthest distances about a fixed center. Combine
   projections of x ± t(y−c x) to test β > c or β < c. Start with
   t = 2^j for j from −4 to 4, c = 0 and 1. Tighten proved intervals
   by bisection where useful. Check both full slope and training folds.
2. Bound the held gain under fixed quotas. Enclose training cell
   means by the extreme sums of each coordinate. Try the convex
   hull if necessary. At fixed means the gain is concave in β. At
   either slope endpoint split the mean region at ȳ = y, minimizing
   on vertices and edge intersections. Respect held quotas by a
   minimum-cost assignment or relax them for a conservative bound.
   A certificate must be rational or rounded outward with justification.
3. For both rules search adverse allocations, allowing dependence
   on the outcomes. Try original labels, sorting rows within each
   allowed stratum by x, y, x+y and x−y against increasing and
   decreasing original name codes, breaking score ties by input order.
   Try local exchanges of unequal names to reduce slope or gain.
   Recompute scored support when type quotas change. For numerical
   search give a dated implementation note before optimization.
   A single exact feasible witness suffices to rule out universality.
   Publish only code, deterministic replay rules and aggregates.
4. Check short synthetic cases by direct enumeration of all allowed
   assignments. Independently validate any claimed reversal by
   checking name multiplicities, direct centered fits, absolute losses,
   scores by date and contribution of the largest date. Compare the
   original and pooled-name estimates, with no biological or discovery
   claim. Review the [chance guide](../../theories/current/chance-summary.md).
   Any additional search or change after a result is exploratory and
   will be marked separately.
