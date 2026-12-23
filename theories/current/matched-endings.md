# Can an ending from a similar start replace a fitted model?

T-973 · [#973](https://github.com/DenisSergeevitch/whales2human/pull/973) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/6574d1b558cc3e7a17b1446faec7fc64259eb5cb) · [Replay](../../experiments/README.md#endings-from-similar-starts) · [Independent check](../../experiments/matched_endings_check.py)

**A model of unique matches beat donors with similar openings on
four Mediterranean and Galápagos comparisons. It lost twice in the
Caribbean.** The Caribbean failure persisted after giving each
training date exactly one vote, chosen by opening tempo and shape.
The two rare deletion questions still lack support. All recordings
were previously examined. This analysis tests a timing property,
without identifying a recipient, a missing click or copying.

## One forecast and a control

At click four, given at least seven marks, normalize the first
three gaps by their sum and do the same separately for the next
three. Does exactly one of the six assignments minimize the sum
of absolute differences? Increasing the smallest separation among
opening shares should increase this probability. The answer survives
a permutation of either half. Ties matter. We use exact input
decimals for the assignment.

In [#963](https://github.com/DenisSergeevitch/whales2human/pull/963) the comparison took endings regardless of opening.
Here select the closest opening in **each training date** by squared
distance in three log intervals (seconds), retaining the earliest file
row in a tie. Pair its ending with the test opening, recompute the
answer and average equally over dates. This comparison never uses
the test ending. It allows similar opening patterns to be followed
by similar kinds of continuation. The earlier all-ending loss for
Pacific to Galápagos was .215687, compared with .200949 for this
matched rule. We also report one donor per date chosen by log total
duration only and the unconditioned control in the replay.

History uses the logs of the three gaps and their sum, the three
shares in original and sorted order, three pairwise order signs,
squares of those 13 features and three absolute share distances.
The model adds the minimum of those distances. It is a nonlinear
transformation of information already available. Training-standardized
ridge with free intercept and penalty 10, clip predictions to [0,1].
Train separately on S01 Dominica and S02 Pacific. Rate means the
training fraction across calls. Each test date gets equal weight
for Brier loss. Smaller is better. NoGAL removes 123 Pacific dates
containing a GAL or blank location, leaving 2,214 training calls.

| Train | Test | History | Added | Rate | Matched | 95% gain vs matched | Winning dates |
|---|---|---:|---:|---:|---:|---:|---:|
| S01 | S782M | 0.225710 | 0.178868 | 0.245149 | 0.211300 | +0.009062 to +0.053615 | 29 |
| S01 | S03 | 0.214767 | 0.161872 | 0.242506 | 0.219858 | +0.005498 to +0.117430 | 14 |
| S01 | S28V | 0.238962 | 0.217090 | 0.247210 | 0.210787 | -0.023696 to +0.013272 | 16 |
| S02 | S782M | 0.199531 | 0.179231 | 0.235747 | 0.196248 | -0.005238 to +0.038548 | 22 |
| S02 | S03 | 0.180630 | 0.162507 | 0.222479 | 0.200949 | -0.010498 to +0.089638 | 13 |
| S02 | S28V | 0.235461 | 0.218960 | 0.246098 | 0.215785 | -0.020543 to +0.014155 | 31 |
| noGAL | S782M | 0.195007 | 0.183928 | 0.236836 | 0.186804 | -0.016587 to +0.022375 | 22 |
| noGAL | S03 | 0.184732 | 0.167876 | 0.226700 | 0.194363 | -0.034146 to +0.083325 | 12 |
| noGAL | S28V | 0.244441 | 0.225622 | 0.244744 | 0.230734 | -0.016095 to +0.024705 | 35 |

The first two comparisons cleared the individual point, omission
and interval requirements. Both full Pacific comparisons outside
the Caribbean have positive average gains over matched donors but
intervals include zero. For the Caribbean, S01 to S28V has negative
gain even after any single date omission (−.011467 to −.003503).
For S02 to S28V the corresponding range is −.006342 to +.000151.
On 7 June 1992, FULL line 1424 had a tie. The Pacific model predicted
.904484 for uniqueness against .567961 for matched endings.
Removing GAL dates from training flips the Caribbean margin to
+.005111 with an interval spanning zero. It also leaves only
+.002876 in the Mediterranean, negative after one omission.
Fixed-loss resamples over dates (9,999, seed 45963) do not reflect
uncertainty in training or repeated individuals.

## Two sparse checks

For three gaps a,b,c measure imbalance by absolute log ratio.
Compare the worse of (a+b,c) and (a,b+c) against the better
(**Both**) or worse (**Tolerance**) of the original pairs (a,b)
and (b,c). Require strictly smaller imbalance. Use the opening
flag to predict the same flag on the next three gaps. The
[#968](https://github.com/DenisSergeevitch/whales2human/pull/968) history keeps the first 13 features only. For a donor
the answer depends solely on that donor's ending. These are
hypothetical deletions. No click was corrected.

| Panel | Calls | Dates | Unique | Both, opening / outcome | Tolerance, opening / outcome |
|---|---:|---:|---:|---:|---:|
| S01 | 961 | 63 | 502 | 3 / 1 | 6 / 5 |
| S02 | 6,485 | 206 | 3,971 | 65 / 30 | 119 / 44 |
| S782M | 464 | 40 | 281 | 0 / 0 | 2 / 0 |
| S03 | 132 | 18 | 86 | 5 / 0 | 10 / 1 |
| S28V | 1,610 | 56 | 904 | 1 / 0 | 1 / 1 |

No external test panel has the eight nonmodal outcomes on at
least five varying dates needed for these claims. The absence of
Both on 2,206 external calls does not prove impossibility.
Do not interpret better numerical scores on sparse panels.

## Scope and checks

Keep the first six valid gaps of a marked call, requiring all
six positive. Counted tables require at least seven clicks. Drop
invalid dates and one-call days. Exclude every calendar date in
either training file from S782M and S03. For S28V also exclude
dates appearing anywhere in either external CSV. Dates can remove
unrelated cases, and separation by date cannot exclude shared
whales or multiple views within a date. Comparisons reuse calls.
The following exclusions are sequential, with header rows excluded.

- [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues), 8,719 rows, 7,747 short, 2 invalid trains, 9 singleton.
- [Hersh et al. S02](../../SOURCES.md#s02-pacific-codas), 24,237 rows, 36 invalid dates, 17,704 short, 12 singleton.
- [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects), 5,291 rows, 4,821 short, 6 singleton.
- [Beguš S03](../../SOURCES.md#s03-galapagos-codas), 687 rows, 554 missing or invalid six-gap openings, 1 singleton.
- [Vachon et al. S28V](../../SOURCES.md#s28v-caribbean-repertoires), 18,063 rows, 8,596 overlapping dates, 7,849 short, 1 invalid train, 7 singleton.

The second program re-reads positional columns, checks assignments
by strict overlap of adjacent sorted share intervals, checks
deletion flags by relative distance from the midpoint and fits
ridge by augmented QR. For donors, ranks preserve ties and the
strict overlaps used by the uniqueness test. Summing all six
assignment costs on those ranks agreed with the interval test.
We compared 21,309,960 opening/ending combinations and 19,854
predictions including repeated uses. These check the calculations
on the same material. No significance adjustment across questions.

Keep the geographic question open, retire the Caribbean extension
on both original training sets and leave Both and Tolerance open.
For a fresh test use new recording dates with sample-level timing,
compare matched donors before any rounding, and count the rare
outcomes before attempting to interpret model scores.
