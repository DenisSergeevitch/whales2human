# How many clicks separate a bend in pace from independent click errors?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory measurement study. On the same Pacific and Dominica catalogue dates
as [#3523](../gap-contrast/README.md), a covariance contrast that survives
an arbitrary straight-line change in each call **and** separate errors at
every click would distinguish a shared bend from that particular noise model.
[@abarsegov's follow-up](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md)
removed linear trends and unequal gap variances in log intervals.
[#3555](../gap-factorization/README.md) gives a counterexample with one
misplaced click. [#3207](../../theories/current/interior-gap-covariance.md)
motivates allowing two gaps to share a picking error. I know these reports,
[#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md),
the headers and the argument for testing eight clicks. I have not scored
the new contrasts. No fresh encounters, reserved split or progress claim.

## Proposed boundary

Use all gaps of a completed coda, in milliseconds, without rescaling by
duration. No forecast, caller or recipient assignment. For m gaps,
use positions i = 0,...,m−1. Model each call as a fixed cell template plus

    a + b i + c i(i−1)/2 + u_i + e_(i+1) − e_i.

The intercept and slope may depend on everything. Gap deviations u and
click errors e are mutually uncorrelated across all their coordinates and
uncorrelated with c, with arbitrary finite variances by position. The null
has Var(c) = 0. All assumptions apply **after** grouping and selection.
A random quadratic term makes every second difference change by c.

Test whether eight clicks are necessary and sufficient for a nonzero
linear contrast of gap covariances that removes a, b, u and e in expectation.
Let S be the sample covariance (denominator n−1) across calls in a cell.
Score the sum of w_ij S_ij over i < j. Require a symmetric weight matrix
with diagonal and first off-diagonals zero that kills 1 and i.
Prove necessity, count all free directions and check ranks by exact arithmetic
for 2–12 gaps. Test whether simply multiplying two second differences
on **disjoint click sets** spans these directions. A count of unknowns
suggests it may miss some. Seek two different Gaussian constructions
with identical observations below the boundary, and state explicitly the
scope of any impossibility. Examine positive-gap support separately.

With q_i = i(i−1)/2 project the vector (q_i q_j) on unordered allowed
pairs onto that null space in ordinary Euclidean distance. Divide by its
dot product with the original vector. Expect this minimum-norm contrast to
return Var(c) under the model. Failure includes an earlier nonzero contrast,
zero projection at eight clicks, or a nonzero null expectation. Compare
with the product of second differences on the first and last three gaps.
Check what a linear change, a single local error, selection on a measured
shape and a common scale on an uneven template can do. Report any failure.

## Catalogue illustration

Use the originals at these SHA-256 values, without bundling rows.

* [S02](../../SOURCES.md#s02-pacific-codas) Hersh et al. and Pacific teams,
  OSF 9hwmj v2, `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
* [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al., DSWP and
  Project CETI, DominicaCodas.csv at 7228c8e,
  `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
  [#3074](../../tools/coda-pairs.md), tools/coda-pairs.csv,
  `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Count each catalogue separately. Adapt [#3523's grouping](../gap-contrast/plan.md).
Use S02 date (year first), grpvar, coda_type, nclicks and S01 Date
(day first), Unit, CodaType, nClicks. Trim, normalize slash and hyphen.
Exclude in order, counting the header as line 1.

1. Incomplete or invalid calendar date or S02 line 19264 (conflicting year).
2. Missing group or type (empty, NA, #N/A, NAN, NONE, ignoring case).
3. Outside 8–10 clicks, the shared typed range above the proposed boundary.
   S01 truncates longer codas, and S02 lacks published types beyond 10.
4. Invalid intervals (ICI1 through ICIm in seconds, all finite and ≥0.001)
   or flagged S01 codaNUM2018 keys 5734, 6574, 6754.
5. Both lines of every DominicaCodas link in #3074 including partial links,
   and all S01 2015-03-02 to avoid relying on the day with
   [known missed clicks](../../theories/current/ending-sound.md).
6. Whole S02 dates in [#3399](../pacific-steps/README.md), in 1992
   June 24, September 11/12/14, October 2/3/4/22 and in 1993 January 11,
   February 4/26/27, March 28, April 13/15/16/23/24/26/27/28.

Group by date, group, type and click count. Require n ≥ 2 for a covariance.
Weight cells by n−1 within date. Average dates equally within unit, one unit
per day except 2015-03-31 and 2015-04-01 together in S01. Average units
equally. No catalogue order, fixed or learned time offset, dialogue role
or cross-file join. All dates already analysed, including views overlapping
S19, S19A, S28V and S82R. Do not count these as additional data.
Report counts and scores by unit and length, sign counts and extrema
omitting a unit, a calendar year, or a cell (remove empty dates).
Give a descriptive 95% interval resampling sorted units with replacement,
same sample size, 10,000 draws, random.Random(35233555).randrange reset
per panel, linear quantiles .025 and .975. No estimate when empty.
No omission range or interval with fewer than two corresponding groups.

Only describe a shared positive signal if both catalogues have ≥10 units
across ≥2 years, strictly positive lower endpoints and strictly positive
omission minima for the minimum-norm score. Otherwise report failure of
that criterion or insufficient support. The threshold is a reporting
guard against a handful of dates. It cannot supply independent encounters.
The following diagnostics cannot rescue the primary comparison. Repeat
separately with n ≥ 10, pooling types within date × group × length while
still requiring known type, restoring coarse dates, and replacing the gaps
by natural log seconds. In the latter the null requires local dependence
after transformation, not additive clock errors plus arbitrary raw trends.

Independently reconstruct the contrasts through second differences,
recount the two input files and compare each primary cell. Reproduce with
`python3 -I experiments/timing-curvature/score.py PACIFIC.csv DOMINICA.csv`.
The benchmark needs uncorrelated draws within cells for the covariance
expectation. Shared callers, period, recording conditions or decisions on
clicks, omitted sounds, echoes and mixtures of shapes can violate it.
A positive contrast alone establishes neither a production mechanism nor
a communicative unit. A decisive follow-up needs separately labelled
shapes and independent picks on located sources on new dates.
