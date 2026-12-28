# T-3850 verification note, 27 December 2026

The [first plan](plan.md) stands. At this point I know the file
menus. In particular only twelve files can change their pair count.
I have seen the unnormalized D ranges (−199 to −72 pooled, −148
to −78 in 2022 and −51 to +6 in 2024), uniform D and N, and that
a week in 2024 can appear or disappear. I have not scored the new
weekly intervals or local reversals.

This small number of variable denominators makes a second exact
calculation possible. Group the attainable weekly totals by N. For
a given vector of weekly N, pick each week's lowest D. This **one**
filling minimizes every draw at these denominators because all
week weights are nonnegative. Repeat with each highest D. Enumerate
all vectors of weekly N and omit exactly the zero weeks before
drawing. Check the sharp point limits and draw envelope in the
original plan. Also report the smallest lower and largest upper
percentiles among fixed fillings. The two limits need not come
from the same filling. This additional calculation sharpens the
bound without changing the planned decision.

For context report the minimum cost to make D strictly positive in
each season as well as pooled, explicitly exploratory given the
ranges above. For each baseline reversal distinguish identical
new centres from a shift within the matching radius. Count those
where none and all give the same nonzero sign separately. These
are diagnostics of the same search, with no new biological test.

## The exact resampling law, later on 27 December

Added after scoring the 4,000-draw analyses and testing the fragile
2022 example with other seeds. The primary procedure stays fixed.
This extra check asks whether the *underlying distribution* of the
weekly bootstrap puts less than 2.5% at or beyond each four-point
boundary for every admissible filling. It eliminates simulation
error for that question, leaving all sampling assumptions intact.

Within each attainable set of k supported weeks, all k^k ordered
samples of k weeks with replacement are equally likely. A draw
reaches −4 or lower exactly when the sum of 12N + 25D is nonpositive.
For +4 or higher use 12N − 25D. For each tail minimize its margin
in every week separately. A single such filling minimizes that
sum simultaneously for every possible draw. Thus its tail mass
is the largest possible. Maximize each weekly margin for the
smallest possible mass. Check both supported sets when applicable.

Count the nonpositive sums exactly, by k repeated convolutions of
the integer margin frequencies. Compare 40 times the count with
k^k. Report equality separately. Tabulate the pooled and seasonal
worst tails, the dominant-week omission and the two fixed 2022
examples (none and the three-admission witness). Check against
small exhaustive products and a separate computation. A tail
probability here concerns resampling this finite table of weeks.
It is neither a probability that an admission is right nor the
probability that a whale responded.
