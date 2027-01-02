# How many extra bits would resolve this particular ambiguity?

Exploratory diagnostic, 27 December 2026. Written **after** the
first ratio search, local sign counts and six-file check. Pooled
limits pass, 2022 alone fails with none and passes with all, 2024
admits a change of sign, and the October example has zero change
with the actual scalar choices. The first plan stays primary.

For a next release, which of the 5,524 admission bits could ever
matter in the fixed reconstruction? Call a bit necessary if two
fillings differing **only there** have different outputs. Check
the file's (N,D) and, separately, its full accepted centres and
24 activity bits per eligible start. Count such bits by field and
files affected. A fixed list of individually requested bits must
include each such bit to determine that output in all cases. It
also suffices, since one can change all omitted bits one at a time.
This is a minimum for a fixed list of individual lookups. Encodings
of the answer, adaptive queries and other detectors are outside it.

Also count files where no choice reproduces the printed (N,D) or
complete roster with measured bits. Compare with the no-optional
reconstruction. Do not drop incompatible files. Their original
caller bearings and vectors had other precision.

As a direct counterexample to sensitivity of the annual decision,
find the fewest admissions from none that make the 2022 interval
pass, separately from the prespecified pooled decision. Search
weekly (N,D) combinations in order of summed minimum file cost.
For each combination apply the original weekly draws and require
both endpoints and point strictly inside ±4 with support. Verify
all cheaper possibilities or report just an upper bound. The year
was selected for this diagnostic after viewing the endpoints.

Later on 27 December, after seeing the three-admission result miss
the boundary by less than 0.01 point, I added a simulation error
check. Keep the same baseline and three-admission witness. Repeat
4,000 whole-week draws with each seed 1 to 100, without refitting.
Count how often each passes and how often that pair changes the
decision. Check again with one million draws at seed 0. These are
diagnostics of numerical precision. The original seed and number
of draws remain the only ones for that minimum-cost statement.

## Minimum under the full weekly law, 27 December

After seeing the three-peak witness give a 2.754% exact lower tail,
ask separately for the cheapest 2022 filling with both exact tail
masses below 1/40. This new, exploratory criterion removes the
random number generator. The upper tail was already below 1/40
for all fillings. All have the same 30 supported weeks and meet
the sample size rule. Check point support too. In each week keep
the greatest lower margin 12N + 25D at each minimum cost, dropping
it if a cheaper option does at least as well. All retained margins
can only improve on baseline, so the point stays strictly above
−4, and every point for this year is below +4.

Enumerate the remaining combinations by total cost. Enclose the
nonpositive tail by propagating probability in units of 2⁻⁵⁶,
rounding each bin down at every draw. Add one unit per computed
bin per step for an upper bound on accumulated loss. Confirm
any boundary-straddling result and the first success by exact
integer counts. Report all cheaper combinations exhausted.
This is a sensitivity of a detector decision on the same year.
