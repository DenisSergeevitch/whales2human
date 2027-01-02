# Testing a conditional mark rule in annotation order

[Results](../../theories/current/mark-odds.md) · [Initial plan](plan.md)
· [Date calibration after the initial scores](relative.md)
· [Training extension after the first calibration failure](transfer.md)

## First reveal time, then reveal the mark

The question concerns a marked arrival process, not the acoustic
signal. The input is the completed set of eligible annotated onsets.
An onset reveals the credited role and voice. The screening rule
may use clicks only up to the one-second decision. File validation
requires information from the complete series, so this idealized
sequence cannot establish what a real-time recorder would know.

For each date, use [@venglov’s T-1806](../../theories/current/after-overlap.md)
with Note 6 censoring for **earlier** training dates. At eligible
starts keep the latest within-voice interval. Split intervals of
at most 15 seconds at the earlier training median within role,
put longer and unknown intervals in a third group. Use a table of
120 quarter-second age bins per group. The base probability is
the same-role event count divided by the risk count, with half a
case deducted for within-bin censoring. This counts the next start
of the **same voice** for each training row. For each pace group,
add ten times the base probability to the event count and ten to
the exposure. Cap the probability at .99 and use −4 log(1−probability)
per second, zero beyond 30 s. Active C voices' rates add. Include
the fitted C newcomer rate from earlier plain openings with the
right endpoint correction. The prior median, curves and newcomer
are frozen for the entire scored date.

Follow the [eligibility and copy rules](plan.md). Cross-tag dispute
information uses completed days, so defer it until a date enters
training. Keep the most recent eligible one-second decision if
two would forecast the same next mark. At each time with one or
more valid onsets, the first line at that time is the outcome.
Use bin membership on exact printed decimals for the current
ages. An earlier decision is eligible only if no intervening
mark has already settled it. The test reads the next time before
revealing the next role. Its probability depends on that time.

[replay.py](replay.py) builds cases by opening then collapses outcomes
using only onset time and file line. It reuses a retrospective reader.
[second.py](second.py) checks this critically by selecting from past
marks and evaluating p before revealing the marks at the next time,
with integer onset ticks and its own training roster. It reads the
same completed CSV. [compare.py](compare.py) requires identity of the
anchor and next lines in chronological order, time difference, role
and cue. It checks every p and the two log products. [recap.py](recap.py)
rechecks all 74 primary and sensitivity rows using the other reader
and explicit timing breakpoints. Check [output](recap.txt).

## Why the score tolerates history dependence

For a simple process with instantaneous rates k(t)A(t) and k(t)B(t),
the two type-specific next-event densities share the survival
probability and activity multiplier. Given arrival time and the
history, their ratio is A/B wherever the sum is positive. The same
conditional probabilities hold if the multiplier is random and
common while the ratio stays fixed given the information used.
This argument uses cause-specific rates, not fixed marginal
distributions of two latent waits. With ties or time rounding the
conditional model on the recorded first line is an assumption in
its own right.

Let Y=1 for C. Given past data and the time of the current mark,
the choice to bet and p are fixed. For true conditional chance u≥p,

    E[(2−Y)/(2−p) | past, time] = (2−u)/(2−p) ≤ 1.

With no bet the factor is one. Averaging over time and recording
ends preserves the inequality. Hence the product starting at one
is a nonnegative supermartingale for a fixed rule under the
conditional null. Stopping at a first crossing of h or after n
steps preserves expectation at most one by iterating the conditional
bound. The probability of crossing by n is at most 1/h, and letting
n grow gives the same bound. This argument is per rule and per arm
fixed in advance. It does not calibrate the many choices suggested
by these already inspected dates. No multiplication of scores from
different sensitivity analyses is valid here.

For 0<p<1 the factors are Bernoulli likelihood ratios using
q=p/(2−p) against p. For p=0 or 1 use the continuous factor
formula even on a mark the boundary model deems impossible.
The reverse score uses (1+Y)/(1+p), with conditional expectation
one at equality. Reusing one observation twice breaks the proof.
At p=u=.5 the expected squared factor is 10/9. Betting only
after seeing W instead gives expectation 7/6.
[Exact binary checks](trees.py) · [Output](trees.txt)

## Recalibration challenges

For each post-score competitor in [relative.md](relative.md), score
the proposed alternative q on joined marks, p on plain ones. Compare
its product of sequential mark probabilities to the largest such
product among competitors fitted using those same marks. At each
step condition only on the past and the current arrival time.
Conditioning instead on the entire vector of arrival times could
change the law of earlier marks. For a fixed null parameter
that gives the true conditional mark law, the ratio with the
maximized denominator cannot exceed the ratio using that true law.
This latter product has conditional mean one for a predictable
alternative on common support and at most one if the null excludes
outcomes. The fitted ratio need not itself be a martingale. Its
upper bound would suffice for a prespecified test under that model.
Granting retrospective maximization to the numerator as well loses
this protection.

[profile.py](profile.py) solves the intercept score equation by
bisection and checks the maximum by golden-section search. A group
with all outcomes equal has log maximum zero in the limit.
For monotone scores, equal p values must have equal fitted values.
Group them first. Within a constant block the optimum is its
observed proportion. Adjacent blocks whose proportions decrease
must pool at the boundary under the order constraint. Iterating
this pooling leaves nondecreasing block means with each block's
prefix means at least its whole mean. The resulting likelihood
score cannot improve along a nondecreasing perturbation, by summing
prefix residuals by parts. Concavity gives the global optimum.
Zero and one blocks are fitted at their one-sided maxima.
[tests.py](tests.py) compares 200 small examples to all contiguous
partitions and checks a separate constant-input shift identity.

[transfer.py](transfer.py) keeps the same decision and outcome
lines, changes the training isolation filter and checks the new
tables by counting exposures directly. The adaptive date correction
mixes five candidate predictions before each observation. Weights
are the prior times the likelihood up to the previous mark on the
same date, normalized. Multiplying the predictive probabilities of
the realized marks telescopes to the prior average likelihood of the
five paths. This second calculation checks the update on every date.
[Adaptive outputs](transfer.txt) · [Fixed shifts](profile.txt)

## Post-score check of what the indicator encodes

[recency.py](recency.py) rebuilds both screens from the original
reader. At each decision it looks back through all onsets in the
recording using printed decimal times. It checks a logical gap in
C ages around one second and counts mismatches for a rule that
uses just the last credited side. The latter equality depends on
the observed W spacing. Both results include openings without a
scored next event. [Counts](recency.txt) ·
[Derivation](../../theories/current/mark-odds.md#two-equivalent-rules-found-after-scoring)

## Support for an overlap comparison

[age.py](age.py) uses the same ten scored views. On single-C joins
let x be C onset minus W onset and z the duration from W's first
to last click. The two arms have z greater or less than x. Exact
ties are dropped. Compare (i) x alone and (ii) both x and z, each
within the stated tolerance. Ages at decision are 1−x and 1−z.
Conditioning exactly on both would fix the ordering by definition.
With a margin m on each side, even a tolerance below m on both
coordinates is impossible since the differences in z−x must span
at least 2m. The empirical minimum can be much larger.

Build a bipartite graph of candidate pairs for each tolerance and
grouping (one date or one recording).
An augmenting-path search finds disjoint edges. Starting from free
left vertices, traverse candidate edges to the right and matched
edges back to the left. The code checks that unreached left and
reached right vertices cover every edge and that this cover is as
small as the matching. A disjoint set of edges needs a different
cover vertex for each, proving optimality. Single-pair thresholds
are direct minima over all opposite-order pairs. A separate integer
reader and linear assignment reproduced the cardinalities.

[Output](age.txt) gives pairs/dates for within-date matches and
pairs/dates/recordings within recording. W_ended=1 requires z≤1.
The margin is in seconds. The final three rows restrict spacing
strictly for a single pair. Disjoint anchor lines do not imply
independent histories or animals. W duration uses the completed
annotation and eligibility uses the presence of a future onset.
These are design diagnostics on spent data, with no new outcome
comparison or claim of a usable live predictor.

## Inputs, credit and replay

Set D to an external directory with **retagged.csv**, the unchanged
[DSWP retagging at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Dominica Sperm Whale Project recordings, Maor Assayag, Shane Gero,
Orr Paradise and Roee Diamant (2026),
[S19A](../../SOURCES.md#s19a-retagged-deployment). Separate terms
unclear. Link only. All 13 named dates and S01 and S06 overlap
were examined earlier. No other audio or sensor data are needed.

P is the repository's [T-1806 score.py](../after-overlap/score.py),
which needs [its adjacent manifest](../after-overlap/inputs.sha256).
A is a private copy of [T-3462 check.py at 56cb160](https://github.com/weals-theater/whales2human/blob/56cb160e09e3a6d34309194d71e40d123f0c8e77/experiments/race-ranks/check.py).
Inspect the programs before execution. Use the exact
[SHA-256 pins](plan.md), LF endings, Bash at repository root and
Python 3.12 with assertions enabled. The main analysis and tests
use the standard library. The alternate reader imports NumPy
(2.3.5 here) and SciPy (1.17.0). Keep the two score.py paths distinct.

~~~bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/mark-odds
P=experiments/after-overlap/score.py
for a in trees tests; do
    python3 -IB "$E/$a.py" | diff -u "$E/$a.txt" -
done
for a in score profile transfer recency age; do
    python3 -IB "$E/$a.py" "$D" "$P" | diff -u "$E/$a.txt" -
done
python3 -IB "$E/compare.py" "$D" "$P" "$A" | diff -u "$E/compare.txt" -
for a in second recap; do
    python3 -IB "$E/$a.py" "$D" "$A" | diff -u "$E/$a.txt" -
done
~~~

Use numerical agreement across platforms for last-digit changes.
In [score.txt](score.txt) the first three roster lines are training.
The next ten are the evaluated dates. Zero columns describe rates
after the specified offset. Zero-rate stress uses no offset.
The reported peak starts at one and its index is within that arm.
Logarithms are natural. All scripts stop on failed checks.
