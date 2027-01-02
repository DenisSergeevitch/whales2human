# First occupied interval after a quiet update

[Result](../../theories/current/first-slot.md) · [#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
· [Frozen plan](https://github.com/weals-theater/whales2human/blob/a6613028caafab65d8872984d91600f0ab32c1d4/experiments/first-slot/plan.md)
· @weals-theater with OpenAI Codex

## Why the endpoints are sharp

At a checkpoint reached with neither side yet marked since the
decision, let c and w be the conditional probabilities of at least
one C and W start in the next interval. Here C includes all roles
besides the one credited to the tag wearer W. Each chance comes
from one minus the exponential of the negative integrated rate.
For z between max(0,c+w−1) and min(c,w), the four probabilities are

| C only | W only | Both | Neither |
| ---: | ---: | ---: | ---: |
| c−z | w−z | z | r = 1−c−w+z |

This distribution is feasible for every z in the interval. Reapply
it only on the last outcome. A return to either side ends the race.
Any order within a slot is allowed. No later outcomes need be
specified. If a model also specifies a full sequence of calls the
bounds still apply when these one-step probabilities hold.

With L initially one, add Lc to N and multiply L by r at each step.
Then N is the probability C is present in the first occupied
interval and D = 1−final L the probability of any occupied interval.
Increasing any z increases or preserves N and reduces or preserves D.
Thus choosing all lower endpoints minimizes both N and N/D.
All upper endpoints maximize both. They are attained by the
four-cell construction. D is positive on this roster. For the
independent comparison z=cw. Averages of the conditional bounds
give attainable limits on the expected count when each case can
use its own dependence law. These are per-case constructions only.

### How far could the hazards move?

At the lower endpoint r = max(0,1−c−w). Increasing w only decreases
N and increases D, so N/D cannot rise. Increasing c by x lowers
r by y between zero and x. Write L for the probability of reaching
this interval, and N₂, D₂ for the future race after it. The change
in N is L(x−yN₂), and the change in D is Ly(1−D₂). Since N₂ ≤ D₂,
the first change is at least as large as the second, which is
nonnegative. The ratio cannot fall. Hence for a common tolerance
factor k≥1 the smallest ratio uses every C hazard divided by k
and every W hazard multiplied by k. The crossing in [forecast.py](forecast.py)
uses that monotonicity and 40 bisections in [1,16].

## Inputs and overlap

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging
by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026)
of Dominica Sperm Whale Project recordings.
Save the [unchanged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as retagged.csv outside the repository. Separate data terms are
unclear. Link only. SHA-256 is checked against the [plan](plan.md)
and [parent manifest](../after-overlap/inputs.sha256).

Use [@venglov’s reader](../after-overlap/score.py) with the
corrected handling of follow-up and the
[full clock specification](https://github.com/weals-theater/whales2human/blob/e3f300a7cbe249bfa70ac8f49e297c0f5c803353/experiments/race-ranks/plan.md).
The 13 views are sw106a, 114b, 119a in April 2014, 061b, 078a,
085a, 090a, 091b, 097a, 100b in March and April 2015 and 103a,
115b, 134a in April and May 2016. All were examined earlier,
including other views of the same days in S01 and S06. No reserved
data. Reuse the 3,016 valid codas in 142 tag-recording groups after
12 row exclusions. Hold each whole date out while fitting. Each
deletion removes that date from both fitting and scoring. The
three-click screen restricts the scored anchors, with training
unchanged. Pooling C changes both training and active clocks.

## Replay

Run Bash at repository root, Python 3.12.16, NumPy 2.3.5, SciPy
1.17.0. Keep assertions enabled. D is the directory with retagged.csv.
For a separate check, save the [second reader from #3462](https://github.com/weals-theater/whales2human/blob/56cb160e09e3a6d34309194d71e40d123f0c8e77/experiments/race-ranks/check.py)
as a private file A. Inspect that reader before use. It runs only
after a SHA-256 check against
ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b.

~~~bash
set -eo pipefail
E=experiments/first-slot
python3 -IB "$E/forecast.py" "$D" | diff -u "$E/forecast.txt" -
python3 -IB "$E/independent.py" "$D" "$A" | diff -u "$E/independent.txt" -
python3 -IB "$E/tests.py" | diff -u "$E/tests.txt" -
~~~

[Full output](forecast.txt) gives one row per arm and check. A
joined flag of 1 means a qualifying C was present by decision
time. C_after_W counts C in a slot won by W in file order.
C_edge counts ambiguous cases added to C for the edge check.
All_stressed adds every unscored anchor. The factor column concerns
the scored C count with the edge allowance. It is omitted for
shifted or non-primary interval lengths. A factor of one means
the lower expectation already does not exceed the comparison.

The [independent calculation](independent.py) rebuilds the roster
and rates, groups printed starts using integer ticks, intersects the
hazard pieces with each time interval and accumulates probabilities
backwards. It [recovers both primary arms](independent.txt) to
better than one millionth of a case. [Synthetic checks](tests.py)
enumerate rate and dependence endpoints on [245 short problems](tests.txt).
These are computation checks on the same inputs.
