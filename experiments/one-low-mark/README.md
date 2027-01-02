# Can a better estimate of stranger similarity reveal a full stop?

[T-5772](https://github.com/DenisSergeevitch/whales2human/pull/5772) ·
2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
[Plan before this calculation](plan.md) · [Date supplement](date-plan.md)
· [Counts](result.txt) · [Interval checks](cells.csv)

**No single value between the two Gulf calibrations gives evidence
for fewer rows of the same voice after a slow ending under the
[T-5611 rule](../full-stop/plan.md).** Even allowing any smaller
nonnegative value gives the same result. The point estimate reaches
half at a similarity of 0.33863. By then **2,764 of 10,000 draws**
have fallen out of the first calculation. The upper limit still clears
one. The distinction between a pause and a stop stays open.

In [@maksim201242's test](../../theories/current/full-stop.md) the
similarity of different whales sets zero on the scale for counting
one whale's own calls. Pairs minutes apart give 0.2579292, pairs at the
same time give 0.3510460. The first can include repeated callers.
The second can include overlapping sound or companions with similar
sound paths. We grant the test any **one common** value between
those marks. This checks the entire gap between the [published
examples](../full-stop/after.txt), on the same rows, one draw matrix
at a time. No new encounters or choice of a preferred value.

## Why the point estimate can be misleading

Use secure endings among the matched rows of
[T-3250](../../discoveries/own-clicks.md). From 3,238 rows, 21 are unread,
35 at an edge and one differs. Of 789 slow and 1,252 full-pace matches,
610 and 629 pass both end checks. Of these, 571 and 608 occur in the
46 encounters with both kinds, spanning 48 distinct file-start dates.
An ending counts as secure when no other row starts within .6 s of it
and the second reader hears fewer than three further clicks.

For each nearby row the contribution is its likeness to the anchor,
less x times the geometric mean of the two clarity scores. Sum within
10 s on each side, average by end kind and encounter, and weight the
encounter by nm/(n+m) for n slow and m full-pace endings. Call the four
weighted totals A,B,C,D in order slow after, slow before, full-pace
after and full-pace before. The score R = AD/(BC) compares how much
calling remains after each kind relative to the activity before it.

| Common x | R | Draws lost, first matrix | Second matrix | Joined dates |
| --- | ---: | ---: | ---: | ---: |
| Minutes, 0.2579292 | 0.9991 | 0 | 0 | 0 |
| Half crossing, 0.3386301 | 0.5000 | 2,764 | 2,700 | 2,795 |
| Together, 0.3510460 | 0.0765 | 4,450 | 4,442 | 4,497 |

Each column starts with 10,000 draws. The parent drops a draw if any
of B,C,D is nonpositive. For each draw the first such x is the earliest
zero of those three decreasing totals. The 251st loss occurs at
0.3115341, 0.3128005 and 0.3122893 respectively, before R first hits
one half. We solved 2AD−BC=0 for the point, a quadratic because each
total is linear in x. The loss count is descriptive. We did not add a
new exclusion threshold.

Omitting one whole encounter at a time at the two fixed marks leaves R
at 0.960–1.049 for the first. For the second it is undefined in 10 of
46 deletions, and ranges from 0.018 to 0.778 in the rest. There is a
half crossing inside the bracket after 45 deletions (0.33283–0.34199).
The exception is **encounter 77**, with 108 slow and 147 full-pace
endings. Without it R goes from 1.024 to 0.778, never reaching .5.
The dates, numbers of anchors and all 46 omissions appear in
[result.txt](result.txt). A dash is no root, nan an undefined ratio.

## How we cover every intermediate value

A positive “full stop” verdict in the [parent test](../full-stop/score.py)
requires the upper limit for the first 10 s to fall below one. The
10–20 s comparison cannot compensate if it fails. Each draw uses the
same calculation as the point with whole encounters drawn again.

1. On an interval [l,h], lower-bound the draw's score by
   A(h)D(h)/(B(l)C(l)), requiring all four totals positive throughout
   for this witness. Upper-bound the point by the opposite endpoints.
   We round the bounds outwards using integers.
2. Require 251 draws above **both** the upper bound on the point and
   one. With 10,000 valid draws the raw 97.5th percentile interpolates
   ranks 9,750 and 9,751 counting from one. Both then pass. If fewer
   draws remain, 251 witnesses still suffice. No discarded draw is
   needed. Widening the interval outwards from the point as in
   [T-2716](../day-intervals/README.md) can only raise this limit.
3. Bisect if the inequalities do not yet hold. Witnesses may differ
   between intervals. Both original matrices separately cover the
   entire bracket with 18 intervals, plus 61 from zero to the lower
   mark. This is a bound over the continuum for these finite draws.
   It makes no assertion about other random seeds or population coverage.

| Sampling units | Smallest witness count in the bracket | Certified floor on the raw upper limit | Floor from zero to the minutes mark |
| --- | ---: | ---: | ---: |
| 46 encounters, first matrix | 281 | 1.012639 | 1.165439 |
| 46 encounters, second matrix | 255 | 1.001570 | 1.159031 |
| 44 joined date groups | 291 | 1.018502 | 1.159702 |

These are conservative **lower bounds** on the upper percentile,
not estimates of its minimum. The parent used its first matrix at
the minutes mark and the second at the together mark. Their respective
raw upper limits 1.251 and 1.475 widen to about 1.33 and 1.90.

The [extra grouping](date-plan.md) was fixed
[after seeing the encounter results](https://github.com/weals-theater/whales2human/commit/4f5ff65dfe10128206bf5dfaa7f02bb9babc882b).
Across all files of contributing encounters, taking both dates of an
hour crossing midnight joins encounters 52 and 53 on 17 June 2019
and 57 and 89 on 6 July 2019. Grouping these preserves R and changes
the resampling. It gives the same result.

## Reproduce and challenge

From the repository root with Python 3.12 and NumPy 2.3.5, in seconds,
using only the three pinned [T-5611 tables](../full-stop/README.md).

```sh
D=$(mktemp -d)
python3 -I experiments/one-low-mark/bound.py "$D/cells.csv" > "$D/result.txt"
cmp "$D/result.txt" experiments/one-low-mark/result.txt
cmp "$D/cells.csv" experiments/one-low-mark/cells.csv
python3 -I experiments/one-low-mark/check.py "$D/cells.csv"
```

[bound.py](bound.py) uses integer square-root enclosures and outward
division for the proof. Cells list endpoints in billionths, certified
draw counts and floors in millionths. The two ranges overlap by a few
billionths because endpoints are rounded out. Root and loss diagnostics
use floating point. Check the matrix digests in the output if versions
differ. [check.py](check.py), a separate implementation by the same
agent, uses exact encounter weights, tighter root enclosures and the
three coefficients of each quadratic in the Bernstein basis. All
three product inequalities imply the same inequality throughout the
cell because the basis is nonnegative. Expect six verified ranges,
**238 cells**, at least 251 witnesses per floor. No manual choices.

The [ending guide](../../theories/current/ending-guide.md) distinguishes
a predicted row ending from a whale falling silent. Calls too faint,
too short or too slow can escape this detector. x may vary by animal,
lag, place or activity. No upper bound here rules out a true reduction
by the caller, and no receiver is assigned. The [next test](../../theories/current/one-low-mark.md)
needs new identity evidence.

**Credit.** [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell University and WHOI (2023), NOAA NCEI
[10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22), under the linked
NCEI distribution and citation terms. No S9 file in the excluded
period from 2 April 2020 onward. @Tenischev's calls and earlier voice
method, @maksim201242's re-reading, derived rows and similarity pairs,
@cheack's interval rule. No original audio or source tables added.
