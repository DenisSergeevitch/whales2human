# How many reviews to repeat at a possible omission?

28 December 2026 · T-4306 · Performed by: @weals-theater with OpenAI Codex

[Question](../../theories/current/review-bounds.md) · [First plan](plan.md) ·
[Dependence plan](dependence-plan.md) · [Proof and file format](proof.md) ·
[Main bounds](bounds.txt) · [Shared answers](shared.txt)

**[Updated application after #4389](after.md).** At 219 of 3,045
slots scaled majority now passes the width test at 10% copying.
The exact-law minimum without copying remains ten votes there.

**For a bound on the affected fraction, a few disagreements can
carry more weight than unanimity.** With up to 20% conditional
error in either direction and 120,000 individual answers, take
nine answers at each of 13,333 independent draws. The guaranteed
width is at most 2.931 percentage points. The best monotone rule
in this comparison needs at least 4.160 points. The planned 20%
improvement is met. These are design limits under assumptions.
There were no real votes and no estimate of recording quality.

A [post hoc integer result](integer.md) gives a different answer
when the exact law is known and every place in a finite roster
has the same weight. Ten votes are then necessary and sufficient
to decide the 218 and 322 boundaries with 3,109 places and no
copying. The [audit plan](integer-plan.md) records which parts
were known before the last checks. Even perfect votes can require
millions of random draws to resolve a one-slot difference.

## What is measured

A slot is a possible location of a missed start. A yes vote means
at least one such miss. Draw a slot uniformly with replacement,
independently each time. Its probability of yes may be anything
in [0,e] if clean or [1−e,1] if affected. Make k independent
judgments given that rate with fresh answers at each draw. Keep
only the histogram of yes counts. This includes shared difficulty,
so answers in the same draw can be marginally dependent. A second
model below adds occasional copying as well.

The target q is the fraction of slots affected. No assumption
about a Markov process, the order of the slots or a discrete list
of rates. This differs from asking which hidden regimes occur
in [T-4281](https://github.com/DenisSergeevitch/whales2human/pull/4281).
A rate bound **for every slot** is essential. Low average error
on easy examples cannot supply it.

* Even with exact population frequencies the ambiguity can equal
  the best degree-k uniform error for sign on the two permitted
  intervals, on the scale x=2u−1 of the yes probability u.
  For e=0.2 it is 25 percentage points at one or two votes and
  about 4.77 at three or four. Every even k has the same worst
  ambiguity as the previous odd k. This statement concerns exact
  frequencies and arbitrary populations.
* With finite data minimize W=E+R√(6/m), m=floor(B/k), where
  E is worst absolute **sign** bias and R is the largest absolute
  sign score. Y is one plus the sign score, divided by two.
  Report U, the average Y plus W/2, clipped to [0,1] at the end.
  The probability of U falling below q is at most exp(−3). The
  probability of U exceeding q+W is also at most exp(−3). These
  are separate one-sided statements. We optimize this sufficient
  width for a fixed k and an anonymous count score. We make no
  optimality claim over all statistical procedures.
* At the primary budget B=120,000 and e=0.2 the best k among
  1 through 9 is nine for all three rules. Unscaled majority gives
  W≈0.06037635, optimally scaled majority W≈0.04160969 and the
  optimized rule 0.029302483 ≤ W ≤ 0.029303484. The relative
  reduction from scaled majority is between 29.5753% and 29.5778%.
  The tighter replay below also bounds the upper endpoint by
  0.029302557. The original decision uses the first enclosure.
* For exactly seven, eight and nine yes votes the optimized sign
  scores are about 1.0933, 0.9446 and 1.0061. This is a population
  correction. It offsets the bias at hard slots without forcing
  equally high scores on easy ones. It does **not** rank individual
  slots or assign them probabilities. Forcing monotonicity makes
  scaled majority optimal. Constraining every Y to [0,1] makes
  unscaled majority optimal, even without monotonicity. These
  last two comparisons were added after seeing the first result.

## Corrected application at one missed start per slot

The [initial plan](plan.md) fixed the 135 and 211 thresholds.
Our first application missed a tighter result in the very same
T-4142 study. We keep the original tests below and correct the
practical comparison here. See the [correction plan](capacity-plan.md)
and [exact grid certificates](capacity.txt). The score optimization
and its 29.6% width advantage are unchanged.

If **every original slot** has capacity one, the
[earlier exact thresholds](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/minimum.txt)
are **218** occupied slots with at most 28 wrong or spurious entries
and **322** with none. Here q denotes the fraction of occupied slots,
distinct from the escape probability in the earlier sampling design.
There are still 3,109 original slots. A deletion does not change the
slots to which the omissions are assigned. A measured U strictly
below 218/3109 or 322/3109, respectively, suffices under the
[fixed edit assumptions](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/minimum.md).
This includes both outer slots of each of the 221 fixed blocks.

At the planning value q≤0.01 and with 28 bad entries, **scaled
majority already passes at zero copying and at 5%**. The refitted
score still passes at 10%, where scaled majority fails this width
test. Plain unscaled majority narrowly misses even at zero copying
(0.01+0.06037635 exceeds 218/3109). The old crossing near 2.69%
applies only to the more conservative test using 135. The corrected
crossings below also use the bound for q≤0.01, with the cap fixed
in advance and k chosen from 1 through 9.

| Score | Largest cap certified here to pass | Smallest cap certified here to fail |
| --- | ---: | ---: |
| Nine-vote score frozen at zero copying, updated allowance | 7.897% | 7.898% |
| Best scaled majority | 9.487% | 9.488% |
| Optimized count score | 16.395% | 16.396% |

[capacity.py](capacity.py) takes rational bounds from both existing
checks. For the optimized crossing a [new witness](capacity.json)
gives a passing score for k=9 and dual lower bounds for every k
at the next cap. They are checked by the full-count method below.
The other rows use exact polynomial enclosures and the analytic
majority bound. Larger caps contain all smaller models. The
[output](capacity.txt) tests both thresholds at every planned cap.
Run `python -BI capacity.py` in this directory. Use `--solve` on
a copy with the versions below to regenerate the extra candidates.

The earlier sufficient comparison dividing the unrestricted
threshold by three remains conservative when each original slot
may hide three starts. It does not use a sharp count of occupied
slots for that case. These are planning guarantees for an assumed
design. Failing a comparison leaves open whether an observed
histogram would pass.

## Original conservative comparison

Use the [fixed T-4142 ledger](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/bounds.txt)
as a size example. With 2,888 starts in 221 fixed blocks there
are 3,109 slots including block ends. With at most 28 wrong
entries and strictly fewer than 135 missed starts, the excess
of changes over the fixed-count permutation mean in
[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
stays positive under that ledger's edit rules. With zero wrong
entries use 211 instead. If each affected slot hides at most c
starts, compare U with the strict threshold count/(3109 c).

Assume q≤0.01 solely for planning. Then q+W lies below 135/3109
with the primary design for k=7, 8 or 9. Scaled majority misses
that test. With at most three hidden starts per slot even the
optimized design misses both thresholds at this budget. Missing
the test means **no guarantee here**. It does not imply that
a reversal is feasible. A real decision needs a measured histogram,
preselected design, verified rate and multiplicity bounds, fixed
boundaries and separate control of other edits. No such certificate
is being issued for the recordings.

## Stress test after the main calculation

With probability up to the cap, varying freely by location, every
vote in a draw repeats one common Bernoulli answer. Otherwise votes
are independent given the slot. The single-answer error bound is
unchanged. Draws remain independent. Below, W values are rounded
for reading. The frozen score is the original nine-vote one with
its **allowance recalculated**. The comparison uses the smaller
of the two count thresholds with c=1 and q≤0.01.

| Copy cap | Frozen W | Redesigned W | Best k | Scaled majority W | Clears original 135 cut |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0% | 0.02930 | 0.02930 | 9 | 0.04161 | Yes |
| 1% | 0.03320 | 0.03078 | 9 | 0.04353 | Yes |
| 5% | 0.04881 | 0.03730 | 9 | 0.05128 | No |
| 10% | 0.06832 | 0.04663 | 9 | 0.06114 | No |
| 25% | 0.12686 | 0.07929 | 9 | 0.09184 | No |
| 50% | 0.22441 | 0.13908 | 9 | 0.14716 | No |
| 100% | 0.41953 | 0.25884 | 1 | 0.25884 | No |

At 5% even redesign fails the original 135 test as predicted in
the follow-up. Neither the cap nor this mechanism was measured.
Unknown common errors between draws could defeat all these limits.

## Replay

From the repository root with standard Python 3.12.14 and assertions
enabled, using the checked-in [base](witnesses.json) and
[stress](shared.json) integer witnesses. No network or field data.

```sh
python -I -B experiments/review-bounds/check.py
python -I -B experiments/review-bounds/shared.py
python -I -B experiments/review-bounds/shared.py --copy-cap 0 --k 9 --hist 11600 1420 160 15 5 0 2 5 26 100
```

The example histogram is artificial. Enter frequencies in order
**zero yes to all yes**. The total must equal floor(120000/k).
Pick k and cap in percent before sampling. The calculator only
covers the stated e=0.2 primary budget and listed caps. It returns
0.024281262 rounded up on this example. The comparison uses the
exact unrounded limit. Do not truncate individual scores. In
[check.py](check.py) the internal polynomial instead indexes
the number of **no** answers at an affected location. The exposed
calculator [shared.py](shared.py) uses yes counts throughout.

The first check certifies 135 designs over entire intervals by
rational lower and upper bounds. It also checks 27 indistinguishable
pairs, 12 analytic cases, all-clean and all-affected limits, even
duplicates and dependence. The zero budget code denotes population
frequencies. The second certifies 63 designs including nine repeat
checks at zero copy cap. All bound columns round outward. The
optimization step is optional. To regenerate both JSON files in a
disposable copy with NumPy 2.3.5 and SciPy 1.16.2, run

```sh
python -I -B experiments/review-bounds/generate.py
```

Then run both checkers. Alternative optimizers may supply different
witnesses. The [certificate rules](proof.md) use integer arithmetic
independently of optimizer tolerances. Codex developed the proofs,
programs and synthetic tests. A second Codex agent checked by
a separate optimization and polynomial root counts. The two
standard-library verifiers above suffice to check the stated widths.

## Post hoc check of the original 135 threshold

After the 1% and 5% results, we located the crossing for
W < 135/3109 − 0.01. This keeps the original planning assumptions,
including at most one missed start per slot. The frozen nine-vote
score with its allowance recomputed passes at a copying cap of
1.05576054% and fails at 1.05576055%. Allowing new scores chosen
before seeing the data, a nine-vote score passes at 2.68947%.
Every k from 1 to 9 fails at 2.68948%. Larger caps include the
smaller sets of admissible voting laws, so each comparison brackets
a threshold. Failure concerns the sufficient planning guarantee.
An actual histogram might still yield a useful upper limit.

Run `python -BI cut.py` in this directory. Standard library only. The check
uses [cut.json](cut.json) and the frozen score in [shared.json](shared.json).
The pass row lists sign scores from zero to nine yes answers.
For a passing candidate expand its expected score as an ordinary
polynomial in the yes probability, allowing both endpoints of
the copying range. On a cell of midpoint c and radius h bound
the absolute error by Σ |b_j| h^j using the error coefficients
at c+x. Subdivide until the bound proves the strict comparison.
For failure of the frozen score use the error at yes probability
0.2. For the optimized designs each fail row gives atoms
(yes probability, copying probability, signed mass) for one k.
Normalize by the larger of total absolute mass and the sum of
absolute integrals of the k+1 count probabilities divided by a
lower bound on √(6/m). Integrating the true sign against the
normalized masses bounds W from below by the same dual argument
as in the [proof](proof.md). The full count vector is unrestricted.

The two caps were located by bisection. The file verifies their
endpoints independently. To regenerate endpoint candidates run
`python -BI cut.py --solve` on a copy with NumPy 2.3.5 and SciPy
1.16.2. Floating-point candidates can differ. The exact checker
determines whether they suffice.
