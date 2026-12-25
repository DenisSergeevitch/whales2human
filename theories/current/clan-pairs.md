# T-659 · Does a timing difference follow a clan label across years?

**Keeping the labels beat swapping them in all six qualifying pairs
of years.** All six come from the Galápagos. Giving both clans one
shared reference was much harder to beat. It lost in only three of
those six pairs and did better overall when we moved to another area.

[Plan](../../experiments/clan-pairs-plan.md) ·
[Checks after scoring](../../experiments/clan-pairs-checks.md) ·
[Replay](../../experiments/README.md#paired-clan-labels) ·
[Hersh et al. and Pacific archive teams, S02](../../SOURCES.md#s02-pacific-codas)

## What information does the label add?

Take two clans recorded in the same area in two different years.
Require both to have the **same annotated coda type and click count**
in both years. Divide each gap by the sum of gaps in that series, so
simply speeding up all the clicks together leaves the pattern unchanged.
Average these vectors by date and then across dates for each clan and
year. Which earlier pattern is closer to each later one?

The planned test compares the two possible assignments. Take the mean
of the two squared Euclidean distances for each assignment. If the
earlier patterns are x and y and the later patterns are p and q in
the same clan order, the loss from swapping minus the loss from keeping
is the dot product of x − y with p − q. A shift common to both clans
in either year cancels. Differences specific to a clan or its recording
conditions can remain.

| Years at the Galápagos | Comparisons | Clan pairs | Keep | Swap | Shared reference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1985 → 1987 | 16 | 3 | .001831 | .006671 | .002746 |
| 1985 → 1995 | 2 | 1 | .022305 | .023305 | .021358 |
| 1985 → 2013 | 2 | 1 | .012938 | .015204 | .011190 |
| 1987 → 1989 | 1 | 1 | .001732 | .002215 | .001291 |
| 1987 → 1995 | 1 | 1 | .000259 | .007561 | .001552 |
| 2013 → 2014 | 21 | 3 | .015918 | .037531 | .019625 |
| Equal year pairs | 43 | 7 distinct | **.009164** | **.015414** | **.009627** |

Within each pair of years, average first over shared types and then
over clan pairs. Lower is better. Keeping labels wins 38 of the 43
comparisons, no ties. The other five are FP/SH type 49 and PALI/SH
72 in 2013–14, PO/REG 515 in 1985–87, REG/RI 414 in 1985–95 and
RI/SH 414 in 1985–2013. For the largest reversal, 1985–95 type 414,
swapping gives .038977 against .044158. The other shared type, 42,
favors keeping labels .000452 to .007632.

Loss fell **40.55%** relative to swapping. That clears the planned
5%, majority and year omission checks. Dropping any year from both
sides leaves a 28.92–62.14% gain, dropping a clan 31.79–64.94%.
The six pairs share years, calls and possibly animals. At most three
can have disjoint years (1985–95, 1987–89, 2013–14). The 43 comparisons
are not independent replications.

## Would one shared pattern do as well?

After scoring, we gave both later clans the midpoint of x and y.
It uses the same earlier recordings without betting on the full
difference. Keeping labels beats it by **4.81%** at the islands.
Without 2014 the result reverses, with 2.43% higher loss.

The [planned](../../experiments/clan-pairs-plan.md) change of area
requires both clans at the first site in the earlier year and both
at another site in the later year. The comparison with the midpoint
was added later.

| Different areas | Tests | Site and year pairs | Keep | Swap | Shared |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 89 | 26 | .016355 | .020578 | **.013025** |
| Neither site at Galápagos | 27 | 8 | .015725 | .021360 | **.013746** |
| Two dates per clan, site, type and year | 9 | 3 | .012220 | .014197 | **.011505** |

Across areas, keeping labels beat swapping in 19 of 26 pairs but beat
the midpoint in only eight. Its loss was 20.52% lower than swapping
and **25.56% higher than the midpoint**. Both directions persist after
removing each year. The 89 tests use 2,290 distinct input rows on 101
dates, with overlap with the island test. A recurring difference can
still be too small or too variable to justify the older full contrast.

## Selection and scope

Of 24,237 rows in S02 v2, exclude 37 with incomplete or conflicting
dates as in [T-84](../failed/syntax.md), 1,407 without a clan or type,
3,840 under four clicks and 100 exact repeats of an earlier complete
gap vector on the same date. All required gaps here are positive.
Rounding can create matches. Keeping repeats yields 40.55% again.

The 18,853 remaining series span 23 area codes. Of 1,664 combinations
of area, year, clan, type and count, 1,120 have at least two calls.
Only 152 enter the same-area test, with 3,231 calls, 19,265 clicks,
77 dates, 77 repertoire IDs and 31 types. No repertoire ID crosses
years. Requiring two dates in each combination leaves 16 comparisons
favoring the labels but only two year pairs and two clan pairs,
below the planned support floor of 12 tests, three year pairs and
three clan pairs.

One further sensitivity replaces the supplied type by the position of
the longest gap, with fixed count. This admits untyped calls and removes
483 ties before deduplication. Keeping labels won 77/93 comparisons
and all nine blocks against swapping. Such broad classes may mix
different coda types in different proportions.

These are associations **within an already classified archive**.
The available labels may reflect the same recordings and timing
features being scored. Matching type cannot undo that dependence.
Neither timing order, group membership nor a listener's response was
predicted in real time. No translation or progress change follows.

**Next test.** Assign clans from independent repertoire samples before
annotating new codas. Collect comparable types for both groups in
multiple areas and years. Test the same assignments against the shared
reference with type boundaries and timing procedures fixed beforehand.
