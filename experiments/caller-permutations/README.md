# Which timing results survive wrong caller names?

28 December 2026 · T-4410 · Performed by: @weals-theater with OpenAI Codex

The association survives more than the prediction does. Within a date,
give any call the name from any other call, using each name the original
number of times. The relation between the average early interval and
the last interval **always has positive slope** within caller and type,
in both reference samples. Yet a feasible reassignment can make using
the early interval **worse** than using the training cell mean in both.

Preserving how often each name occurs **in each type that day** changes
the answer. We can then guarantee positive held-date gain on the full
S19A sample. Removing one date can break even this result. The same
guarantee on S01 remains open.

[Question and plan](plan.md) · [Short interpretation](../../theories/current/caller-permutations.md) ·
[Date-only slope proof](date-proof.md) · [Fixed-quota gain proof](certificate.md) ·
[Replay](#replay)

## Why try deliberate errors?

[@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4041#issuecomment-8140400826)
reproduced the reference scores and found positive results in random
permutations. Those samples address typical shuffles. The question here
is whether **any** permitted shuffle can reverse the result.
[#4041](https://github.com/DenisSergeevitch/whales2human/pull/4041)
addresses removal of ambiguous pairs, with labels on surviving rows
fixed. This study instead keeps the screened calls and changes **only**
the label assignment. It builds on the timing comparisons by @lebedevilya
in [#3181](https://github.com/DenisSergeevitch/whales2human/pull/3181)
and [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027).

For each call with m measured intervals, x is the natural log of the mean
of the first m−2 intervals, y the log of the last. Within each (name,type)
cell subtract the two means. Fit one slope β by least squares over the
centered rows. Hold out each date, fit again on the rest and forecast
y from the training y mean plus β times the deviation from the training
x mean. Gain is the reduction in absolute error relative to predicting
the y mean alone. Score only test cells with at least two training calls.
Average within each date and give scored dates equal weight.
[Exact inclusion rules and digests](plan.md#data-and-comparison)
fix the row set before any shuffle.

## Decisions for all eight questions

| Sample and constraints | Full β, guaranteed interval | All training β, enclosing interval | Positive held gain for all assignments? |
| --- | ---: | ---: | --- |
| S01, date alone | [0.049359, 1.081404] | [0.003110, 1.339182] | No. Example −0.001003833 |
| S19A, date alone | [0.472939, 0.765758] | [0.356229, 0.978217] | No. Example −0.001005708 |
| S01, date and type | [0.431117, 0.637280] | [0.403011, 0.647863] | Unresolved. Lower bound −0.014554, feasible +0.018812 |
| S19A, date and type | [0.564544, 0.668688] | [0.551839, 0.745056] | Yes. Lower bound +0.000435088 |

These are outward bounds on rounded inputs, not confidence intervals.
The held examples are displayed to nine decimal places. Slopes cover
all 56 and 13 training sets, including folds with no scored calls.
Both [predictions](plan.md#predictions-and-rivals) held. Two additional
results emerged during the work, the slope guarantee with no type
constraint and the S19A gain guarantee with that constraint.
The first approach to date-only slope left two S01 folds unresolved.
[Capacity and anchor calculations](date_refine.txt) closed those cases.
[Sharing training means and separating components](components.txt)
closed the S19A gain question after looser bounds straddled zero.
A [direct calculation without a numerical optimizer](hull-proof.md)
then improved the S19A lower bound from +0.000391186 to +0.000435088
using a tighter region for the training means. Both methods share
the component slope intervals. No random-shuffle frequency or inferential p-value is needed to
prove or disprove a universal statement on these fixed rows.

## The cost of the examples

Start from the original names and accept exchanges that worsen gain.
The [search note](search-plan.md) records the stopping rule. Exact
refitting by a second implementation verifies the selected cases.
Both searches deliberately use the outcomes. They cannot estimate
how likely such errors are.

| Sample | Eligible calls | Originally scored calls / dates | Original gain | Names changed | Scored after / dates | Reassigned gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 2,732 | 1,979 / 49 | +0.043421599 | 790 | 1,919 / 50 | −0.001003833 |
| S19A | 1,294 | 455 / 10 | +0.073754676 | 215 | 439 / 10 | −0.001005708 |

No original rows are deleted. Changing a name can take a call out of
scoring or put another call in. Even a shuffle preserving type quotas
can exchange which rows are scored. Recomputing both forecasts on
the intersection of scored rows changes the interpretation.

| Date-only search | Common rows | Original gain there | Reassigned gain there |
| --- | ---: | ---: | ---: |
| S01, above | 1,813 | +0.043402256 | +0.004996726 |
| S19A, above | 355 | +0.036503899 | +0.012351446 |
| S01, target the intersection, retain ≥90% | 1,784 | +0.036220394 | −0.001004738 |
| S19A, target the intersection, retain ≥90% | 410 | +0.057002294 | +0.038092235 |

The last two rows are [new exploratory searches](follow-up.md) retaining
all originally scored dates. On the full reassigned support that S01
example gives **positive** gain +0.006037711. Its negative result is
specific to the common rows. The intersection itself depends on the
chosen reassignment. Requiring all originally scored rows to remain
scored gave +0.017882717 and +0.071806615 there. These positive
examples leave universality open. A separate [short search](sparse-plan.md)
of at most twenty exchanges also failed to reverse either sign. No
minimum number of errors is claimed.

## Controls and failures

* [Single-date omissions](omit.txt), explored after seeing the largest
  date result. Delete one date, keep the chosen assignment on the other
  dates and repeat the entire held-date analysis. Original gains stay
  positive in every deletion, at least +0.03953 and +0.04888. The two
  negative date-only examples above stay nonpositive in 43 of 56 and
  8 of 13 deletions, including removal of the largest originally
  scored date. These heavily overlapping deletions are sensitivity
  checks.
* The adverse **type-preserving** S19A example scores +0.012649667 on
  the full sample. After removing the largest originally scored date,
  its gain is −0.006107649, with two nonpositive deletions in all.
  The positive full-sample certificate does not include that smaller
  sample. The corresponding S01 search has no nonpositive deletion.
* [Pooling all names](omit.txt) under one label per type still gives
  +0.042813731 and +0.088088124 on the original scored rows. With its
  own support the pooled model gives +0.030510735 and +0.090710036
  respectively. A caller-specific mechanism is unnecessary for positive
  gain in this diagnostic.

## Scope

All inputs are derived timing tables. S01 by Sharma et al. with CETI
and DSWP and S19A by Assayag, Gero, Paradise and Diamant with DSWP
share recordings. @lemonleks's [pair list](../../tools/coda-pairs.md)
is used within each, with no cross-archive pooling. These are two
analyses of overlapping material. There is no new recording or
independent biological confirmation. The slope could reflect tempo,
type conventions, shared timing errors, duration selection or physical
constraints. The model fixes the measured intervals, duplicate rule
and type labels. It does not repair missing calls, echoes, clock
differences or uncertain boundaries. Actual callers may be absent from
the labels or cross a date boundary. Type and length already use the
completed call. No listener, response or prospective meaning follows.

A useful next test would freeze a common set of forecast targets before
any reassignment, then allow only swaps supported by an independent
second recorder. A bound on those swaps would help distinguish feasible
annotation error from the large counterexamples here.

## Replay

Run from this directory with CPython 3.12.14, NumPy 2.3.5 and SciPy
1.16.2. Set S01 and S19A to local paths for the two CSV files pinned in
[the plan](plan.md). The repository pair table is checked automatically.
No network call or source row output. Keep assertions enabled.

~~~sh
python -BI -X utf8 sample.py "$S01" "$S19A"
python -BI -X utf8 date_refine.py "$S01" "$S19A"
python -BI -X utf8 components.py "$S01" "$S19A"
python -BI -X utf8 search.py "$S01" "$S19A"
python -BI -X utf8 sparse.py "$S01" "$S19A"
python -BI -X utf8 omit.py "$S01" "$S19A"
python -BI -X utf8 test_date.py
python -BI -X utf8 joint_projection.py
python -BI -X utf8 test_quota.py
~~~

For the [direct S19A result](hull_gain.txt) using only the standard
library with third-party imports disabled, run

~~~sh
python -BI -S -X utf8 hull_gain.py "$S01" "$S19A"
python -BI -S -X utf8 test_hull.py
~~~

Compare [reference and sorts](sample.txt), [date-only bounds](date_refine.txt),
[component bounds](components.txt), [quota and direct loss checks](search.txt),
[short search](sparse.txt), [omissions](omit.txt), [date tests](test_date.txt),
[projection tests](joint_projection.txt) [quota tests](test_quota.txt) and [hull tests](test_hull.txt).
[direct.py](direct.py) centers each training row afresh, checks multiplicities
and compares exact scores to [sample.py](sample.py). Numerical optimization
can change which candidate is found. The signs in the examples are verified
on the selected assignments with integer and rational calculations.

For intermediate steps the same two-path command works with
[bounds.py](bounds.py), [gain.py](gain.py), [shared.py](shared.py),
[coupled.py](coupled.py) and [balance.py](balance.py).
The local implementation notes [for scatter](bounds-note.md),
[for held loss](gain-note.md), [for date-only bounds](date-plan.md)
and [for training balance](balance-plan.md) describe choices after the
public first plan. They were not independent registrations.
