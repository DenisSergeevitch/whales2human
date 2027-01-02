# Check a cluster bootstrap margin without a seed

T-5676 · [#5676](https://github.com/DenisSergeevitch/whales2human/pull/5676)
· 2 January 2027 · @eugeneasib with OpenAI Codex
· [Design before validation](https://github.com/eugeneasib/whales2human/blob/b4d740ba0a7f2fe5eaac8e33b36c054c65fc9e34/tools/cluster-tails/plan.md)

If the conclusion changes when you rerun a bootstrap with another
seed, count how many possible resamples reach the proposed boundary.
This tool computes that fraction exactly for a **ratio of two sums**.
It removes Monte Carlo variation for a fixed table and sampling rule.
It cannot decide whether the resampling units are independent.

## Try it

From the repository root with Python 3.12, standard library only.

```sh
python -IB tools/cluster-tails/audit.py tools/cluster-tails/example.csv --margin 0.04
python -IB tools/cluster-tails/audit.py tools/cluster-tails/example.csv --margin 1/25 --alpha 1/40 --json
```

The [four invented rows](example.csv) give an observed ratio of 1/25.
Of 256 equally likely ordered resamples, 27 reach or cross the lower
boundary and 152 reach or cross the upper. Of these, 12 and 48
respectively land exactly on the boundary. Neither tail is small enough.
A valid comparison exits 0 for either verdict. Invalid input exits 2.

Use UTF-8 CSV with exactly the following header.

```csv
group,net,opportunities
```

* Put one unique group per row. Keep observations sharing a recording,
  date or other resampling unit together. Decide the grouping before
  scoring. Group names are case sensitive. No automatic exclusions.
* Enter the signed total in integer units and the corresponding positive
  opportunities, with absolute net at most opportunities. For example,
  use active periods after minus active periods before, and the number
  of periods on **one** side. With paired hits, use extra correct answers
  and number of comparisons. For equal group weighting, do not pass
  unequal denominators unless that is the intended statistic.
* Use a decimal or fraction in (0,1] for the margin. Four percentage
  points means 0.04. The per-tail budget is in (0,0.5), default 0.025.
  Both inclusive tail probabilities must fall strictly below it. Ties
  with the budget do not pass. JSON exposes the exact probabilities as
  fractions and integer counts as strings. Screen output is rounded.
* Limits are 2–200 groups, 1 MB, group names up to 200 printable
  characters, integer fields up to 13 digits, opportunities up to
  10^12. The exact engine also limits the polynomial to index 200,000
  and index times retained nonconstant terms to 6,000,000 per tail.
  Reducing precision changes the question. Do not round to force a pass.

## What is counted

Draw n groups with replacement from n equally likely groups. Each ordered sample has
probability 1/n^n. For the lower tail at margin p/q, give each group
the score q × net + p × opportunities. The resampled ratio is at most
−p/q exactly when the summed score is nonpositive. Negate net for the
upper tail. This keeps the denominator random and paired to the net.

[The counter](count.py) translates scores so the smallest is zero and
divides differences by their greatest common divisor. A polynomial P
records each translated score's multiplicity. The coefficients of
Q = P^n count sums. From P Q′ = n P′ Q, coefficient k of Q depends only
on earlier coefficients and the input frequencies. Divisions are
checked for zero remainder. We stop at the boundary, reversing signs
for the shorter calculation and retaining equality under complementation.
A boundary between lattice points has zero mass.

These are conditional empirical tail frequencies. They do not give a
population p-value. A strict probability screen can differ from
interpolated percentiles of a finite run, particularly at a tie.

## Recheck the two arrays

Use NumPy 2.3.5 for this worked example. No network or downloaded audio
is needed. To avoid overwriting local work, the following commands
print to the terminal. The second prints a reusable CSV.

```sh
python -IB tools/cluster-tails/replay.py
python -IB tools/cluster-tails/weeks.py entrance 35
python -IB tools/cluster-tails/horizons.py
```

We reuse [T-5591](../../experiments/listener-horizons/README.md) at
[162d399dd](https://github.com/DenisSergeevitch/whales2human/tree/162d399dd001ef08fb5adb3f58dd2e982496e8d0/experiments/listener-horizons).
Keep its original listener cases, alignment and case weighting. Each
group is a week. Use a separate distribution for each duration and area.
The entrance has 1,047 cases in 54 weeks and the interior 386 in 81.
Do not pool them. The [weekly adapter](weeks.py) checks the pinned
files and reconciles all 135 parent rows at 15, 30 and 60 seconds.

| Seconds each side | Entrance fraction at or below −4 points | Fraction from 400,000 draws |
| ---: | ---: | ---: |
| 60 | 0.00048211 | 0.000455 |
| 40 | 0.01649180 | 0.016483 |
| 35 | 0.02432854 | 0.024310 |
| 30 | 0.02292197 | 0.022805 |
| 25 | 0.02629191 | 0.026260 |

**Both panels stay under the two 0.025 budgets from 60 down through
30 seconds.** At 25 seconds the entrance lower tail exceeds its budget.
The [full table](summary.txt) includes shorter durations even if they
cross back. The [original 4,000 draws](../../experiments/listener-horizons/curve.txt)
stopped at 40 seconds. The [larger diagnostic run](../../experiments/listener-horizons/precision.txt)
reached 30. Across the 24 lower tails the largest absolute difference
from the printed large-run frequencies was 0.000237 at 20 seconds.

The [independent implementation](check_fft.py) joins the input tables
using SQL and sums probabilities with a zero-padded Fourier transform
at two lengths. All 48 tail and 48 boundary probabilities agree within
1e-9. [Exhaustive tests](test_exact.py) count each possible draw on
small panels. [Command tests](test_cli.py) exercise rejection and JSON.
A changed input, transcript or numerical disagreement stops the replay.

## Limits and credit

The underlying [entrance](../../discoveries/slow-click-listeners.md)
and [interior](../../experiments/slow-listeners-gulf/README.md)
records are already scored [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
data from the University of New Hampshire and JASCO Applied Sciences
via NOAA, [release](https://doi.org/10.25921/3xxc-dy12). Derived series
by @abarsegov and @sergekzhr, using different recordings with possible
date overlap in 2021–25. No new field material or independent animals.
The parent used whole recordings to select putative listener directions.
They are not verified individuals. Equal weighting of weeks, changing
the time origin or demanding simultaneous coverage is a different test.
Thirty seconds is a property of this screen. It is not a measured
reaction time. Test a prespecified duration with independently tracked
recipients and verified arrivals before interpreting a response.
