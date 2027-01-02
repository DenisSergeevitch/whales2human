# Does it matter which call came immediately before?

26 December 2026 · @madf12 with OpenAI Codex · exploratory audit

[T-2989](../../theories/current/paired-increment.md) gained 1.86 percentage
points in ranking slowdown on the same March 19, March 31 and April 1,
2015 Dominica data used here. If the **specific previous ending** predicts
braking, its gain should exceed that of endings moved among nearby calls
with the same current ending, even after dropping any one run.

I know the published outcomes, including the leverage of B line 2743,
[T-2958](../../theories/failed/paired-within.md) and the failure of
[T-3336](../../theories/failed/paired-once.md) to beat persistence on
displacement. No new scores seen. The rival here is a run rich in
stretched endings during a shared change in activity. The question is
whether the previous ending helps locate *when* within that run.
See the [movement guide](../../theories/current/listener-summary.md).

## Observations and clocks

Reconstruct the [T-2989 cohort](../paired-increment-plan.md) with its
[code](../paired_increment.py) and [linkage](../paired_quiet.py).
All views of a date, including S01, S19A reannotations, excerpts and
other simultaneous tags, form one spent group. No training, reserved
dates or independent test. Ignore the CSV date strings. Use only these
paired deployments, both directions, throughout the listed intervals.
The offset is the second tag clock minus the first, in seconds.

| 2015 date | Tags in order | Offset | S06 usable seconds, half open |
| --- | --- | ---: | --- |
| March 19 | 078a, 078c | −2466.838 | [0,35538), [0,36143) |
| March 31 | 090a, 090b | −1449.715 | [0,36851), [0,32423) |
| April 1 | 091a, 091b | −2000.202 | [0,31504), [5373,29500) |

Use the Dominica Sperm Whale Project observations in Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 and
Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2. Check
the CSV and all six sw15_*prh10.mat files against [inputs](../inputs.sha256)
and [additional pins](../recipient-pace.sha256), where S14 means S19A.
Use the [paired swing download](../README.md#paired-swing), omitting
119a/b, in external D. No raw records in the contribution.

* Across all RECs on each tag use TsTo through TsTo plus the first
  nClicks−1 intervals, decimal seconds. Match rows of equal count 3–41
  with all gaps positive, corresponding differences ≤0.002000000001 s
  and both endpoint offsets within 0.5 s of the table. Both rows must
  have exactly one such match across all roles. Both tags must have
  at least one wearer label (Focal 1.0, Whale 1). A is that role and
  B the tag with Focal 0.0, Whale present and different from 1. Reject
  if A also matches any opposite wearer by count and gaps at any time.
  Retain five clicks. Stretch means gap four > gap three on both tags.
  Disagreement abstains. Never follow a nonwearer number across calls.
* [Known faults](../../tools/known-faults.md) limit the claim to
  movement at paired annotations. No use of angles, loudness, IPI,
  trained labels or silence. The 061b lost clicks and blank 133b are
  outside scope. An event on two tags counts once. Whole-record matching
  and eventual count are retrospective. Echoes, shared marks, missed
  calls, attachment, clock drift, timing precision, filtering delay and
  even speaker credit remain uncertain. S19A and pressure share the
  recorder timeline, not a verified propagation clock. No path bounds,
  raw arrivals or proof of hearing. Abstain on causal order and on all
  identified recipients.
* Read 10 Hz pressure, positive down, via [s06.py](../../tools/s06.py)
  with faults and end repairs. Interpolate through 0–1.2 and 3999.1 s
  on 078a, 0–1 on 090b and 0–1.1 on 091b, expanded a second each
  way with nearest endpoint extension. Apply the table limits. Mask
  zero-based ticks 163460 on 078c and 64320 on 091a at skipped time.
  Also report removing any run touching either tag from its skip
  onward (either mark's end on the affected clock, plus 6 s).
* At t = floor(10 × (B end + 1 s)), use pressure through t inclusive.
  Each displacement over 50 ticks ending at k is median of k−9…k
  minus median of k−49…k−40. Require finite complete windows ending
  at t−100, t−50, t and t+50. Call the latter three b, c and y.
  Zero b or c abstains. Report any loss for future coverage separately.
  Verify histories with all later samples removed. No later marks enter
  the movement features. The animal may already be slowing at t.
* Sort retained links per B tag by B start then CSV line (header 1).
  Start a new run at the first link and whenever on either clock the
  next start fails to increase, precedes the prior end or is more than
  ten seconds after the prior start. Use only consecutive links, with
  no search past a break. A run need not be a biological exchange and
  can contain other unlinked calls. Each link except the first in its
  run yields one case with previous stretch P and current stretch C.

## Score and try to break the forecast

Rank loss of vertical progress L = sign(c) × (c−y) in the following
five seconds. Higher means more braking, including reversal. Compare
movement S = sign(c) × (b−c) with S + 0.10 m × P (stretch = 1).
Use decimals from stringified displacement as in T-2989. Score correct
order 1, reversed 0 and either tie ½. Average over pairs within date,
then equally over dates with pairs. No fit.

1. Reproduce T-2989 on all unordered cases on one B tag with same sign
   of c, t at least 50 ticks apart and different P. Stop on disagreement
   with 288 pairs and gain 0.018596 rounded to six places.
2. **Primary** keeps the tag, sign and separation rules, requires equal
   C and admits **both** equal and different P. This holds current ending
   class fixed and avoids selecting comparisons by the variable we move.
   Report the same fixed panel without the C restriction as a bridge.
3. For each run, make separate lists of P in case order for C = 0 and
   C = 1. Independently rotate each list by every possible circular
   offset including zero with equal weight. Keep the case times, movement,
   C and pair list intact. This keeps local transition counts and cyclic
   order within C, not the complete original sequence. It is a timing
   placebo, never a forecast. Constant and singleton lists stay fixed.
   Report the exact mean gain over rotations by averaging each pair
   over the offsets of the one or two lists it touches. Compare actual
   accuracy with that mean, by date and overall. Also show the fraction
   of rotations tying or beating actual gain per date. Enumerate jointly
   over lists that can affect the score (|ΔS| ≤ 0.10 m). If the product
   exceeds 200,000, estimate this fraction only using 100,000 draws per
   date with replacement, Python Random(2989 + numeric day of year),
   randrange per list ordered by tag, run first B line and C. Phase
   exchangeability is unverified. These fractions are descriptive.
4. Remove each whole run in turn, dropping its cases without reconnecting.
   Keep the same dates for each deletion or mark unsupported. Report the
   range of actual gain and excess over the rotation mean. Show dates
   separately, leave each out, and repeat the primary comparison without
   post-skip runs. Print pair locators, predictions, outcomes, errors,
   exclusions and counts, including how many rankings can change.
   Independently recount the changed rankings and rotation mean from
   source locators using separate arithmetic before reporting.

## What could this study detect?

This audits whether the order is necessary for a useful improvement.
It cannot test the absence of a listener response or earn a translation
check. At most three dates allow a best one-sided sign fraction of 1/8,
or 1/4 without one. Even a perfect cue cannot change a pair with
|ΔS| > 10 cm. Count that ceiling and the tighter number that can vary
across phases. Use the parent study's two percentage points as the
useful gain (one extra correct order in 50), now over all matched
comparisons. Retain a lead only if gain ≥2 points, excess over phase
mean positive on at least two dates and positive overall after every
run deletion and the skip screen, with gain also positive in each
of these reruns. If no pair can vary or fewer than two dates have
variable rankings, order is unresolved. Retire the specified useful
forecast on this panel if it misses two points or fails to beat mean
rotation, otherwise call failed robustness or inadequate support
inconclusive. No threshold search.

Run from repository root with NumPy and SciPy installed and D as above.

```sh
python3 -I experiments/ending-phase/score.py "$D"
```
