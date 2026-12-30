# More repetitions would solve only part of the problem

T-4933 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc design check.** We already knew the [observed results](README.md)
and the [trial counts](power.txt). We wrote the [supplementary rules](power-plan.md)
locally before computing the expectations below. The original
decision is unchanged. There are no new data in this calculation.

## How much signal gets through?

Here a positive count favours a lull. Randomly pick one of the two
slots per date. Let A count active bins in the chosen slot across
all its directions, C count them in the other slot and L count the
bins erased from A. The new signed fall is X = C − A + L.
At each date the [original test](plan.md#quantity-timing-rivals-and-decision)
allows the more favourable sign to have probability p ≥ 1/2.
With the size of the difference fixed, the most adverse reference
mean is (2p−1)|X| in favour of a fall. This is an allowance in the
null distribution, not an estimate of how often callers choose
one time over another.

The table reports totals in active five-second bins across directions.
U is the expected fall before erasure, S the average number erased,
B the sum of expected reference means **after** erasure, and M the
remaining margin U+S−B. The last column is the square root of the
mean conditional variance of the reference sum, √Σ 4p(1−p) E(X²).
It measures scale. The test itself uses the discrete distribution.

| Timing | Erasure chance | U | S | B | M | Reference scale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Equal | 0% | 0.00 | 0.00 | 29.47 | −29.47 | 36.11 |
| Equal | 10% | 0.00 | 45.65 | 30.44 | +15.21 | 36.90 |
| Equal | 20% | 0.00 | 91.30 | 31.57 | +59.73 | 38.02 |
| Positive tilt | 0% | −3.74 | 0.00 | 29.47 | −33.21 | 36.11 |
| Positive tilt | 10% | −3.74 | 45.84 | 30.38 | +11.72 | 36.84 |
| Positive tilt | 20% | −3.74 | 91.67 | 31.45 | +56.49 | 37.91 |
| Negative tilt | 0% | +3.74 | 0.00 | 29.47 | −25.73 | 36.11 |
| Negative tilt | 10% | +3.74 | 45.46 | 30.50 | +18.70 | 36.96 |
| Negative tilt | 20% | +3.74 | 90.93 | 31.69 | +62.97 | 38.13 |

With fair timing and 10% erasure, only 15.21 of 45.65 expected
lost bins remain above the reference mean. The reference scale is
36.90 bins. In one panel nearly all failures already occur at the
tail test, with **94 of 2,000** trials passing that test and the
same 94 passing the full rule. A small positive mean margin can
therefore coexist with low detection.

## Why the earlier comparison matters

Ignore which slot really contained a slow series. In chronological
order the first slots have **426** active bins, the later ones
**487**. The full rule requires a fall even where the comparison
comes first. Under equal random assignment, this subset contributes
in expectation

$$
\tfrac12\{426-(1-r)487\}.
$$

At 10% erasure the expected contribution is **−6.15**. Erasure
must exceed 61/487, or 12.526% to three decimals, for its sign
to turn positive. At 20% it is +18.20. With unequal timing, weight
each date's difference by the chance that the later slot is assigned.
The two totals alone do not explain the imbalance. They can include
ordinary drift, a real effect and the way these files were selected.

## Repeating the numerical experiment

Give each copy of the 130 fixed backgrounds distinct date and week
labels. Draw new independent assignments and losses in every copy.
Under repetition, each signed margin divided by the number of copies
converges to its expectation. The reference variance grows at most
linearly, so a strictly positive M eventually clears the fixed .025
tail threshold with probability tending to one. A strictly negative
M gives the opposite limit. Omitting a single week has bounded cost.
The full rule also requires the right sign in each season, on earlier
comparisons and for the lead test. The [full calculation](limits.txt)
includes every one of these conditions.

| All three timing models | 0% erasure | 10% | 20% |
| --- | ---: | ---: | ---: |
| Limiting probability of passing the tail test | 0 | 1 | 1 |
| Limiting probability of passing the full rule | 0 | 0 | 1 |

The first erasure chances with strictly favourable expected signs
on a grid of 0.01 percentage points are

| Timing | Tail alone | Full rule |
| --- | ---: | ---: |
| Equal | 6.60% | 12.53% |
| Positive tilt | 7.39% | 13.00% |
| Negative tilt | 5.79% | 12.04% |

[limits.py](limits.py) counts subsets by size and number of active
bins erased, bounds assignment probabilities on a rational grid
of 10⁻¹² and checks both sides of each crossing. [audit.py](audit.py)
enumerates erased subsets directly, scans the tail threshold and
solves the earlier-comparison inequality separately.

These limits apply to the **fixed exported backgrounds** with
fresh random draws. They do not predict detection rates on new
encounters, estimate a biological threshold or add information
by copying observed data. A new design should measure the ordinary
change across time on cue-free recordings before relying on the
sign of an earlier-only comparison.
