# Twenty views missed 1,899 of 2,000 weak targets together

T-5582 · [#5582](https://github.com/DenisSergeevitch/whales2human/pull/5582)
· @eugeneasib with OpenAI Codex · 1 January 2027
· [Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/e9ee039bb5ac6e269a9cc57c2ce57634742818f1/experiments/joint-blind-audit/plan.md)
· [Full results](audit.txt) · [Origin comparison](origins.txt)

**Agreement concealed errors.** On fresh synthetic groups, all five
models at all four sampling origins missed 94.95% of weak targets
together. Multiplying their individual miss rates within each condition
predicted 77.21%. This gap is a property of the joint decisions under
one simulator. A target that is intrinsically difficult can defeat every
reader even without a direct dependency in the implementation.

## What was held out

We used [S4992M](../../SOURCES.md#s4992m), the project's MIT synthetic
array and training code at [68e63ce68](https://github.com/DenisSergeevitch/whales2human/tree/68e63ce68ebcae272bb5dfa7dea88f8a3d6f2d93/experiments/joint-rescue).
The [earlier grid study](../joint-rescue/phase.md) saw that one sample
could change a decision. [Noise scaling](../joint-rescue/noise-budget.md)
already fit five readers. [Held channels](https://github.com/DenisSergeevitch/whales2human/pull/5470)
tested a different confirmation rule. We measured the whole set of
negative decisions on new indices with smaller, newly trained fits.
No field recordings, external labels or independently sampled animals.

All classifiers use the same generator and Variable features. F0–F3 use
fixed training origins. R uses one random origin per pair. All see the
same training windows. There were 4,000 training groups, 1,000 calibration
groups, 500 development groups and 2,000 check groups. We kept both arms
and all grid variants together. Check has 1,000 weak and 1,000 strong
panel-index groups. Each gives a pair of views with one or two competing
trains. A view here is a 256 ms target scene with its corresponding
background. Detector votes on a scene are repeated measurements.

## Held comparison

Each row has 500 weak targets. N uses narrower shapes and timing than V.
The expected percentage uses the product of twenty marginal miss rates
within the row. The excess is observed minus expected in percentage points.

| Panel / rivals | All missed | Observed | Product | Excess |
| --- | ---: | ---: | ---: | ---: |
| N / one | 440 | 88.00% | 40.37% | 47.63 |
| N / two | 484 | 96.80% | 88.82% | 7.98 |
| V / one | 480 | 96.00% | 82.60% | 13.40 |
| V / two | 495 | 99.00% | 97.04% | 1.96 |

The equal-cell mean excess was **17.74 points**, with a 95% grouped
bootstrap interval of 13.79–21.55. The mean cleared the planned five
points, all four cells were positive and the lower limit exceeded zero.
The result is conditional on these fits, cutoffs and generator. It
does not measure a universal penalty. In the last row detection was
so rare that even the independent product was close to one.

Development gave 16.45 points. On check the first and second halves
gave 18.45 and 16.95 points. Deleting any one model left a positive
contrast. Permuting columns independently within conditions reduced
the average excess to −0.02 points. Strong targets gave 27.52 points.

## A union spends more alarms

F0 at origin zero detected 42 weak targets with 19 background alarms.
Moving that one fit to origin one lost 17 weak hits and added five.
Scanning the four matched training and test origins detected 71 weak
targets with 36 alarms. Using all twenty gave 101 weak hits and 66
alarms in 4,000 backgrounds. The majority variant in [the origin
table](origins.txt) requires **more** than ten votes, while [the
planned table](audit.txt) also shows ten or more. The strict majority
and diagonal union are descriptive diagnostics.

Of 59 weak additions to F0, 32 had backgrounds unchanged except for
removal of the target. For 23 of those, removal erased the union
alert. In the other nine the background already fired. For the other
27 additions a different bearing was substituted. Counting every
extra hit as evidence of finding the target would overstate recovery.
This is not a matched-cost performance ranking.

## What a review could find

With equal numbers of backgrounds and targets, a random audit of
five unanimously negative windows within any of these four cells has
at least 95% probability of exposing one miss. This is a deliberately
target-rich census. With nineteen background copies for each target,
the exact finite-population requirements are 70, 62, 63 and 59 in
table order. Duplicating backgrounds is only a prevalence scenario.
The [cluster count](audit.txt) instead opens both interference arms
and both labels for one index, inspecting every unanimous negative.
One such index exceeds 95% in each panel because almost every
constructed index comes with a missed target. These numbers **cannot
size a field audit**. Sample complete quiet windows independently of
any reader and estimate prevalence by encounter and noise condition.

## Check the grouped interval without fitting a model

2 January 2027 · [Review follow-up](https://github.com/DenisSergeevitch/whales2human/pull/5582#pullrequestreview-6586276474). The [check votes](check_masks.tsv)
keep the individual decisions behind the aggregate counts. From this
directory run the following with Python and NumPy (tested with 2.3.5).
Only [masks.py](masks.py) and the TSV are needed for this calculation.

~~~sh
python3 -IB masks.py
~~~

Expected output in proportions

~~~text
misses NF ND VF VD 440 484 480 495
all weak misses 1899 of 2000
background alarms union 66 F0-0 19
weak excess 0.17741777
bootstrap 0.13787578 0.21554708 material True
~~~

All 8,000 rows belong to the original check split. Each (panel, index)
has both arms (`free`, `double`), each with a background and a target
(weak at even indices, strong at odd ones). Indices run from 15400000
through 15400999 separately in N and V. Read `mask20` as 20 binary
digits, **bit zero at the right**. Bit `5*k + j` is one if the score at
origin k (0–3) for model j (F0, F1, F2, F3, R in that order) strictly
exceeds its calibration cutoff. Ties are negative. Thus the rightmost
bit is F0 at origin 0 and the leftmost is R at origin 3. Leading zeros
matter for the text format.

The recount pairs the two arms by index. For the weak comparison it
draws 500 even indices with replacement 2,000 times for N, then for V
using the same NumPy generator seeded with 151009. It recomputes all
twenty marginal miss rates within each cell on every draw, subtracts
their product from the simultaneous miss rate and averages the four
differences. The linear 2.5% and 97.5% quantiles are 13.79 and 21.55
percentage points. This checks the conditional interval. The table
does not encode the alternate-bearing flag used for target removal.

To regenerate the table after the full replay below, use the same D.
The exporter checks the calibration and check probability digests,
keys and thresholds before writing any rows.

~~~sh
python3 -IB masks.py --export "$D" > "$D/check_masks.tsv"
cmp check_masks.tsv "$D/check_masks.tsv"
~~~

SHA-256 (LF) is `1f58ea6d8673eec7940f267ce2d6c260644c370175ef24a3c431c3fef4518df4`.
The full rerun matched the six original transcripts. Comparing every
exported bit with the primary evaluator gave 160,000 matches out of
160,000. No model, threshold, split or decision rule changed.

## Replay

Keep the sibling joint-rescue directory at the cited version. On Linux
x86-64 we used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn
1.8.0, joblib 1.5.3 and threadpoolctl 3.6.0. From this directory use
a new external directory D. No network or original audio is required.

~~~sh
python -IB replay.py "$D" --jobs 5
~~~

Expect five tests and six matching outputs. For a repeat fit on the
locally generated arrays, add --cached-features. It checks direct phase
extraction on the first block of each arm and panel and fits all five
models again. The full command also checks the [feature digests](features.txt).
The [training transcript](training.txt) pins the probabilities.
Numerical dispatch has changed scores [before](../joint-rescue/cutoff.md).
Report fingerprint changes before comparing decisions.

The second implementation uses integer vote masks, exact products,
sequential sampling probabilities and reweighted group counts.
[Its check](verified.txt) agrees on thresholds, all vote totals,
the weak effect, grouped limits and review crossings. The generator
and cached probabilities remain shared. This is an independent
calculation on simulated truth, not a replication on real negatives.
