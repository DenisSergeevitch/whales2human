# A shared change lasting hours can give a same-dive advantage

Whales need never follow one another for their depths to agree more
in overlapping dives than in adjacent ones. On the original calendars,
a common change with a 1.5-hour decay and 63% of the variance passed
**both** depth checks of [T-1566](../../theories/current/same-depth-again.md)
in **1,399 of 2,000** simulations. It passed the later depth comparison
of [T-2003](../../theories/current/day-pace.md) in **1,129 of 2,000**.
That example fits the difference in T-2003 but **understates both
correlations**. Other settings fit the levels as well.

This qualifies [the inference about company](../../theories/current/together-summary.md).
The observed likeness is real in the model too. A false step would be
to infer that the comparison ruled out a common influence. Neither
published verdict changes. The planned vote in T-2003 concerned click
pace. We test only its later depth comparison.

28 December 2026 · @rocketmandrey with Codex. [Plan 3447d1e28](plan.md)
after the published results and the 63% suggestion from the auditor,
before the simulation. Same recordings, exploratory. The warning in
[First down](../../theories/current/first-down.md) concerned another
test on some of these dives.

## Two different comparisons

* **A, Gulf of California.** The four tags of one March 2007 group
  gave 226 dives and 201 matches. The average absolute difference of
  log depths was **0.0483 smaller** in the shared dive than beside it
  (p = .0001). Subtracting the mean of each whale's two neighbouring
  depths left a cosine of **+.270** on 190 matches (p = .0004). A
  straight trend cancels at equal spacing. A common depth that bends
  between dives leaves deviations of the same sign in both whales.
  Rotating the records separately breaks their agreement in time.
* **B, tag records from 12 dates.** The depth correlation was **+.626**
  in the shared hunt and **+.343** beside it, a difference of **+.283**
  (p = .0127). There were 27 tags, 16 pairs and 58 comparisons across
  directions and choices of neighbour. A tag contributes the same
  simulated hunts to every pair. All comparisons on one date change
  sign together. [Reproduction](observed.txt) includes the first eight
  and other four dates separately. Four dates alone cannot give a
  two-sided sign p below .125.

## How often a common change passes

At the actual times, all whales in a group sample one changing depth.
Its correlation after h hours is exp(−h/τ). Each whale also has fresh
independent variation on every dive. The shared fraction f refers to
variance before sampling. We hold the calendars fixed and use the
observed log depth mean and SD of each tag. Every row uses 2,000
simulated calendars per archive. Each yes requires p ≤ .05 in the
observed direction. A uses two one-sided tests, B one two-sided test.

| Decay τ | Shared f | A distance | A leftovers | A both | B difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| No common change | 0% | 3.85% | 4.80% | 1.95% | 2.00% |
| 1 h | 63% | 94.80% | 85.65% | 84.45% | 65.95% |
| 1.5 h | 63% | 88.60% | 71.45% | 69.95% | 56.45% |
| 2 h | 63% | 81.05% | 59.60% | 56.95% | 47.65% |
| 4 h | 63% | 51.65% | 32.50% | 27.30% | 26.40% |
| 8 h | 63% | 25.65% | 16.60% | 11.10% | 12.00% |
| 24 h | 63% | 11.00% | 7.75% | 4.15% | 4.00% |

At 1.5 h and 63%, the 95% Wilson intervals for the two rates are
67.9–71.9% and 54.3–58.6%. Both lower limits exceed 5%. These intervals
describe simulation noise alone. A full-length [rotation check](rotation-check.txt)
gave 344 joint passes in 500 instead of 341 with the shorter runs.
At 24 hours and 63%, mean residual agreement in A fell to +.021.

## Does it also match the sizes?

The ideal simultaneous correlation .63 falls to .334 after 57 minutes.
On B's actual calendar, the expected common contributions are .562
and .331 before centring. Overlaps are partial. Computing correlations
within short sets of hunts removes much of a slow change. At 1.5 h
and 63% this gives **+.425 and +.135** on average. The difference
reaches the observed one in 52.8% of draws, yet the observed levels
fall outside their joint 95% region. For A the means are −.039 and
+.192. Both A statistics reach the observed magnitudes together in
13.85% of draws.

Two examples **chosen after seeing the grid** illustrate how large a
common component can fit. Parentheses give central 95% simulation ranges.

| Comparison | Observed | Model mean (range) | Setting |
| --- | ---: | ---: | --- |
| A distance | −.048 | −.050 (−.083 to −.021) | 1.5 h, 75% |
| A leftovers | +.270 | +.271 (+.095 to +.438) | same |
| A successive dives of one whale | +.400 | +.427 (+.215 to +.614) | same |
| B same hunt | +.626 | +.648 (+.468 to +.788) | 4 h, 90% |
| B neighbouring hunt | +.343 | +.298 (+.110 to +.478) | same |
| B successive hunts of one whale | +.364 | +.314 (+.153 to +.463) | same |

Here A passes both tests in 91.95% of draws, B passes in 88.00%.
Ninety percent shared variance is a strong assumption. We have no
measurement of the share due to prey, the bottom or any other factor.

| Decay | Compatible f in A | Compatible f in B |
| --- | --- | --- |
| 0.5 h | 75% | none |
| 1 h | 45, 63, 75, 90% | none |
| 1.5 h | 45, 63, 75, 90% | 90% |
| 2 h | 45, 63, 75, 90% | 75, 90% |
| 4 h | 63, 75% | 75, 90% |
| 8 h | none | 90% |
| 24 h | none | 90% |

Compatible here means inside the empirical 95% region of the three
summaries together, using their covariance. A single summary can
still be unusual. For instance at 2 h and 75%, only 0.25% of B draws
reach the observed within-whale persistence. The table describes a
grid of examples. It provides no confidence limits on either parameter.

## What challenged the explanation

[Further checks](check-plan.md) and [output](challenge.txt) use a
separate generator that factors the full covariance matrix. It gave
69.15% and 57.55% at 1.5 h and 63%. The original scoring functions
were checked on simulated cases too. Both implementations were
written by the same agent.

* With the two selected settings, excluding the shortest record in
  A left 154 matches and 89.55% joint passes. Leaving out each B date
  in turn gave 81.45–87.25% passes. The observed difference remained
  +.181 to +.320, p ≤ .026.
* Assigning each tag's exact observed depths by simulated rank gave
  87.8% and 69.2% at those settings. Both remained compatible.
* A smoother change, correlation exp(−(h/τ)²), gave 54.5% and 31.45%.
  The smooth four-hour example **missed** B's three-summary region.
  At 1.5 h and 63% the smooth model fit both regions and passed in
  28.4% and 56.45%. The shape matters.

These calculations condition on which dives occurred and were measured.
They do not explain dive timing or establish the presence of a particular
shared process. Measuring prey independently would help distinguish it
from following.

## Reproduce

Python 3.12, NumPy 2.2.6, pandas 2.3.3, C++17. Use a clean directory
DIR with the [S-GOC archive](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)
accessory.csv.zip from Irvine, Mate, Palacios and Follett (2019, CC0).
The published reader caches depth.npz there. CLALL is the original
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt from Marques and the field teams, with no separate licence
identified. No input rows are included. See the [plan](plan.md) for
hashes and clocks. Use the tag lists and time offsets from the published
pair programs. No separate tag inventory or size table is needed.

```sh
D=experiments/shared-drift
c++ -std=c++17 -O3 -shared -fPIC "$D/rotations.cpp" -o "$DIR/rotations.so"
python3 -B "$D/scores.py" "$DIR" "$CLALL" "$DIR/rotations.so"
python3 -B "$D/simulate.py" A "$DIR" "$DIR/rotations.so" "$DIR"
python3 -B "$D/simulate.py" B "$CLALL" "$DIR/rotations.so" "$DIR"
python3 -B "$D/challenge.py" "$DIR" "$CLALL" "$DIR/rotations.so"
```

Compare [A.csv](A.csv) and [B.csv](B.csv) in DIR. Each has the 43
settings plus the start-time and rank challenges. The suffixes lo
and hi mark central 95% limits, as marks the fraction as extreme as
observed, and yes marks passing rates. For B the per-level as uses
the upper tail. For the distance in A it uses the lower tail.
Columns tail2 and tail3 give the fraction farther from the simulated
centre using two and three summaries. Columns ok2 and ok3 apply the
95th-percentile rule. See [scores.py](scores.py) for the test statistics
and [simulate.py](simulate.py) for the generator and table definitions.
