# One replacement day changes training as well as testing

T-4279 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Original study](README.md) · [Refit and comparison](after.py) ·
[Resampling check](resample.py) · [Output](after.txt)

**The planned prediction still fails.** On S19A, a separate
first-position check goes from losing to beating the forecast
that ignores older order. The sign changes when we choose the
largest recording again after a cutoff. Moving just the affected
test day or updating just the other test days would each leave
a loss. The Pacific example in the [original comparison](README.md#position-checks-after-seeing-the-main-scores)
is unaffected.

## A change in the selection rule

[@egbred's update to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
withdraws the recommendation to keep the second role in the
disputed tail. In the pinned S19A version, one recording has 50
ones in the Focal field, with 25 ones and 34 zeros from 30,625 s
inclusive. Remove that entire tail on this recording. Selecting
the most populated view of each calendar day before the cut
leaves 46 rows from an initial 105 on this day. Rerunning the
choice after the cut selects another recording with 68 rows.
The altered view supplies **no independent replication**. It is
a selection among old records, conditional on their coverage.
Focal identifies the sensitivity cut. The scored signal uses
click counts.

Keep the [original window and test rules](plan.md). Predict the
ninth count band with the eighth held fixed. The reference B
uses the histogram of the first seven bands. The ordered
forecast also uses matches by position. Gain G averages
log₂(ordered probability / B probability) for the observed
target, first within each held-out day and then across days.
The shuffle comparison instead subtracts the mean log score
under all reorderings of positions 1–7. The one-position
variants use matches only at the indicated position.

| S19A | Original | End record, keep choice | End record, choose again |
|---|---:|---:|---:|
| Rows | 3,185 | 3,126 | 3,148 |
| Eligible / scored windows | 1,352 / 443 | 1,331 / 416 | 1,335 / 442 |
| Test days / with ≥5 scores | 14 / 12 | 14 / 11 | 14 / 12 |
| G, seven positions, bits | +.006717 | +.008582 | +.010416 |
| Against shuffles, seven positions | +.007779 | +.009590 | +.011567 |
| G, first position | −.003609 | −.004647 | **+.001194** |
| Against shuffles, first position | +.005801 | +.004987 | +.014722 |
| G, seventh position | +.040707 | +.047449 | +.041867 |

## Why the first-position sign changes

Compare the last two columns. For the altered test day the
training data are identical. Its scored windows change from
three to five. For the other 13 days the candidate test windows
are identical, but the training set includes the altered day.
Support depends on training dates and variation in training
orders. Across these days, 406 windows qualify in both analyses,
seven lose support and 31 gain it. Of the 406, 32 change their
first-position G by more than 10⁻¹² bits.

On each of these 13 days, let x and y be the old and new means
on their respective supports. Restrict both to the common
windows of that day to obtain x₀ and y₀. Every intersection is
nonempty. Split y−x into y₀−x₀ for refitting on common windows
and (y−y₀)−(x−x₀) for the change in support. Give **each of the
14 days** its original weight 1/14 throughout.

| Contribution to the change in G, bits | First position | Seven positions |
|---|---:|---:|
| Different windows on the altered test day | +.002562796 | +.000296314 |
| Refitting on common test windows of other days | +.000715887 | +.000588395 |
| Change of support on other days | +.002563056 | +.000949736 |
| Total change | +.005841738 | +.001834445 |

Starting from −.004647259 in the first-position comparison,
changing only the altered day leaves −.002084463. Updating only
the other days leaves −.001368317. Together they give +.001194479.
These are contributions to a difference of scores. They do
not estimate causal effects of the recording device or caller.

## A near-zero lower endpoint

The primary seven-position test requires support, at least
.005 bits, positive means after each single test-day omission and
a strictly positive lower endpoint. Under reselection the
original 20,000 simulated bootstrap draws gave −.00001193 bits
at the 2.5th percentile. We therefore also checked the **exact
empirical resampling law** on the 14 fixed test-day scores.
Use the smallest value with cumulative probability at least
the requested quantile level.

| View choice | Exact 2.5% and 97.5% endpoints, rounded in bits | Fraction with mean ≤ 0 |
|---|---:|---:|
| Original | −.0024786510 to +.0178045683 | 9.086332% |
| End, keep | −.0027648546 to +.0234539907 | 9.079159% |
| End, choose again | **−.0001325845** to +.0250165294 | **2.721578%** |

After reselection, exactly 302,421,950,203,258 of the
11,112,006,825,558,016 equally weighted ordered draws have a
nonpositive mean. The lower endpoint remains negative. S02
already missed the gain requirement. The joint prediction still
fails. Exact enumeration removes simulation error for this
resampling exercise. It does not account for overlapping windows,
shared training sets, reused groups or selection of the day.

### How to check the arithmetic

Recompute probabilities with rational training weights. For
outcome y, training target mass A and D training days, the
ordered-to-reference ratio is one plus the mean over the
scored positions j (all seven or just one) of

    sum over training rows i matching the query at position j of
    w_i (1[target_i = y] − A/D) / (A + 1/2).

Check the floating forecasts against this expression on every
supported window. To bound log₂ of a ratio, scale by a power
of two to u in [1,2). For z=(u−1)/(u+1), the first 24 terms of
2(z + z³/3 + …) miss ln u by at most
2z⁴⁹/(49(1−z²)). Bound ln 2 the same way. Day means are bracketed
by integers in units of 10⁻¹⁴ bits.

For each of the lower and upper score lists, group seven draws
by their multiplicities. A group has weight 7! divided by the
product of the multiplicity factorials. Sort the sums, combine
two lists using cumulative weights and search for the smallest
sum reaching each target probability. This counts all 14¹⁴
ordered draws. A second calculation accumulates distributions
of six and eight ordered draws by adding one day at a time.
All four calculations give the same number of nonpositive
means. No refit occurs within bootstrap draws.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5,
substitute the local path of the [pinned S19A table](README.md#replay).
Credit the Dominica Sperm Whale Project via Assayag, Gero,
Paradise and Diamant, and the linked-view register by @lemonleks.
The program verifies the input checksums. No field rows are included.

```sh
python3 -IB experiments/last-fixed/after.py S19A.csv
```

Exploratory follow-up. The original paper results and change
in roster size were known. A local plan preceded scoring the
view comparison. The near-zero endpoint prompted a second plan
before exact enumeration. A third plan after seeing those
results preceded the decomposition. No new data were held out.
