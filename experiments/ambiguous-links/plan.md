# Can any choice of disputed caller rows erase an opening-to-closing association?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory robustness test.** In
[#3181](https://github.com/DenisSergeevitch/whales2human/pull/3181)
@lebedevilya found a positive, less than proportional relation
between a coda's opening tempo and last gap. In
[#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027)
the author corrected duplicate handling. Among named calls, **every**
listed pair eligible on both sides disagrees about whose call it
was. The reported choices of which copy to keep and which pairs to
drop preserve both point estimates' signs. I know those results,
the data and the stated limitations. I have not run these bounds.

The new test asks whether **every** resolution of disputed rows
preserves the signs, even when selection can use the answers and
change which dates or calls receive predictions. Dropping all disputed
rows and keeping them all need not bracket either estimate. Codex will
derive a bound using inclusion of scatter matrices, propagate it through
held-date errors and check it by enumeration on small examples.
This tests two properties of the table. It will not certify a
bootstrap, a shuffle test, biological replication or a listener.

## Data and reference calculation

Use the [original plan](../opening-tempo-within-whale/plan.md) for
the two primary samples and the [time-based pair list](../../tools/coda-pairs.md)
by @lemonleks. Verify SHA256 before reading.

| Input | SHA256 |
| --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [tools/coda-pairs.csv](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

* Header is line 1. Require positive integer IDN, and Focal = 1 for
  S19A. Use Date with whitespace stripped, slashes changed to hyphens
  and Hebrew month names replaced by their month number as in #3181.
  Read day-month-year or ISO year-month-day. Drop invalid dates.
  Type is stripped CodaType in S01 or guy_coda_type in S19A.
  Exclude blank, noise, i, na, #n/a and anything ending in -noise,
  ignoring case for this filter. Keep 4–10 clicks, integer, and
  all m = nClicks−1 measured gaps finite and at least .015 seconds.
* Use x = ln(arithmetic mean of the first m−2 gaps) and y = ln(last
  gap). Omit the penultimate gap from both. Use Decimal precision
  60, half-even, then round each log half-even to 12 decimal places.
  Bounds refer to these fixed numbers. Use exact rational arithmetic
  for certificates. No audio, offsets, trigger, future behavior or
  response horizon. Type and length are known after completion.
* The cell is (IDN,type). Form a two-by-two matrix M by centering
  (x,y) in each cell, summing outer products over rows and adding
  cells. β = Mxy/Mxx if Mxx > 10^−12, otherwise zero. Hold each
  calendar date out in turn. Use **only** the remaining dates to
  estimate β and cell means. Score a held row only with ≥2 training
  rows in its cell. Compare prediction ȳ with ȳ + β(x−x̄). Gain
  is absolute error of the first minus that of the second, averaged
  over scored rows per date then equally over dates with scores.
  The full slope uses all dates. No row from either table trains
  a forecast in the other. The [encounters](../../tools/encounters.csv)
  overlap and the observations are reused.
* For each table alone, use the pair records with matching table
  name DominicaCodas or S19A. For the #4027 reference retain one
  copy when both endpoints qualify. Drop the line marked click_twice
  if supplied, else the larger line number. Ignore a link with an
  ineligible endpoint. Check 2,732 rows and +0.043422 gain for S01,
  1,294 and +0.073755 for S19A, tolerating 0.000001 in reported
  gains. Resolve any discrepancy before interpreting the bounds.

## Two claims, separately in each table

**Main uncertainty.** Every eligible endpoint of a listed link with
two eligible endpoints is optional. Every other eligible row is
fixed. Permit any subset of the optional rows, independently,
including retaining both (possible false match) or neither (uncertain
credit). Keep every retained row's own label and timings. These
are the only allowed changes. We cannot assign new identities or
bound unlisted errors.

1. I predict 0 < β < 1 on the full sample **for all choices**.
2. I predict strictly positive equal-date gain **for all choices**,
   refitting and recalculating score eligibility each time.

A concrete choice at or beyond an adverse boundary refutes that
claim. An empty score also defeats the second claim. A bound that
does not exclude the boundary without a witness is **unresolved**.
No combined decision. The nearest rival is that a few duplicated
calls stabilize small training cells, change the mixture of dates
or move the slope. A fixed sub-type mixture can also create a
positive slope without any individual-specific timing mechanism.

## Certificate

For each full or training set write M0 for the fixed rows and M1
for all rows. Show that 0 ≤ M−M0 ≤ D = M1−M0 in positive semidefinite
order. Find extrema of Mxy−b Mxx over this interval by adding to
the fixed value the negative or positive eigenvalue of
D^(1/2) B D^(1/2), where Bxx = −b, Bxy = Byx = 1/2, Byy = 0.
Use trace and determinant, with squared comparisons for exact signs.
For each side find the tightest valid outward bound on the grid
of multiples of .0001 by binary search. If the fixed denominator
is ≤10^−12 and the full one is larger, include zero and allow
|β| ≤ sqrt(M1yy/10^−12), rounding outward. If both are small use zero.

Bound each training mean coordinate independently, allowing all
possible numbers of optional rows with at least two training rows
overall. For each number, extremes use the smallest or largest
optional values. Bound a = y−ȳ and v = β(x−x̄) by interval arithmetic.
For |a|−|a−v| take the lower and upper extrema over the rectangle,
including its corners and intersections with a = 0 and a = v.

A test row is mandatory if fixed with ≥2 fixed training rows in
its cell. It is impossible if fewer than two training rows are
available even with all options. Otherwise it may be scored or
omitted. Bound each nonempty date mean by combining mandatory
bounds with every possible number of optional rows in sorted
order, smallest lowers or largest uppers first. Repeat for date
averages, with a date mandatory iff at least one test row is
mandatory. This may allow incompatible choices between folds,
so only separation from the boundary proves a guarantee.

## Checks and fallback

* Repeat descriptively with **all** eligible rows touching any
  listed link optional, even when the other endpoint is absent.
  Report full and training slope ranges, support ranges, date
  breakdowns and omission ranges of held-date gains, keeping the
  corresponding fits fixed for that last summary.
* If a claim remains unproved, search for adverse choices on
  that sample. Test fixed-only, all, #4027, and retaining the
  opposite endpoint. Then for each unresolved boundary try
  single-row changes from fixed-only in ascending line order and
  from all in descending order. Retain a toggle only if it moves
  toward the adverse boundary, one pass. A numerical search is
  permitted for candidate selection. Check any witness by exact
  arithmetic and publish sufficient line pointers for replay.
* Verify the enclosures by enumerating every subset on constructed
  examples with tied values, singletons and disappearing dates,
  and on each table with the first eight optional lines varied,
  all other lines present. Independently recount the #4027 gain
  and slope by direct residuals. Provide an example where the
  two endpoint policies fail to bracket the possible scores.
* #4027 also reported 2005–2012. Recompute that S01 sample and
  restrict it further to names absent from the entire **eligible**
  S19A sample before copy removal. Report gain, slope, names, dates
  and support. This exploratory restriction checks overlap of
  archive codes and dates. It cannot verify identities or detect
  earlier copies with no clock information.
