# T-4246 · Which second clicks leave no time for a compulsory delay?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/failed/pending-copy.md) · [Initial plan](plan.md) · [Follow-up on path lengths](path-plan.md)

**The predicted contradiction at 30% failed.** The same marks that permit 30% at one common latency can contradict it at another. The distinction concerns how far an originally shorter, still pending first interval must move toward the other role's interval. It says nothing about the proportion of animals responding. Codex designed the rule, derived the bounds, implemented the two calculations and checked their agreement. The programmes analyze reused annotations, without manual case selection.

## Replay

Use Python 3.12.14 as tested, standard library only. From the repository root set S to a local copy of the [S19A retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). See the [source ledger](../../SOURCES.md#s19a-retagged-deployment) and [input hashes](plan.md#recordings-and-selection). Dominica Sperm Whale Project fieldwork, Assayag, Gero, Paradise and Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665)). Separate data terms unclear. Only links and aggregate results are supplied. Keep the CSV outside the repository. Include the project's [deployment limits](../behaviour-labels/deployments.csv) and [paired-view register](../../tools/coda-pairs.csv). The optional `--root` can point to a complete repository checkout containing both files. Inputs are checked before scoring.

```sh
D=experiments/pending-copy
python -BI "$D/check.py"
python -BI "$D/pending.py" "$S"
python -BI "$D/check.py" "$S"
python -BI "$D/paths.py" "$S"
python -BI "$D/path_check.py" "$S"
```

The first command needs no data. Compare the next four outputs with [the first calculation](pending.txt), [its check](check.txt), [the path extension](paths.txt) and [the geometric check](path_check.txt). Retain assertions. All decisions use rational numbers. Displayed decimal limits are rounded.

## Model and observable constraint

Suppose the first two clicks of A reach the listener at 0 and x. The listener B starts at d with 0 < d < x, planning a positive interval z before its second emission. Write y for B's realized interval and D = d + y − x for the lag of the two second clicks. The comparison uses the entire first interval of A, which becomes available at x, plus latency t ≥ 0. No adjustment of B's first click is proposed. The original schedule can reflect B's past, the setting and any cues available before the update.

At x + t, a scheduled click is pending if z ≥ r = x − d + t. If r ≤ z < x, require y = z + α(x − z) with b ≤ α ≤ 1. Otherwise an earlier emission remains unchanged and a longer schedule may stay put or move toward x without crossing it. This tests one mandatory **delay**. An independent later change to B's schedule is outside the model.

If t ≥ d, no shorter schedule is still pending. Any observed y can then be reproduced with z = y. For d > t, an already emitted click gives D < t. A pending short schedule gives

    y ≥ r + b(x − r),    D ≥ t + b(d − t).

A longer one gives D ≥ d. Conversely if D < t or D ≥ d, choose z = y unchanged. For t + b(d − t) ≤ D < d take z = r and α = (D − t)/(d − t). This constructs every admissible observation, including the lower edge. At b = 0 nothing is excluded. At b = 1 the whole interval [t,d) is impossible. The no-update model z = y always fits, even under common rhythms or strong first-gap agreement.

**Synthetic example.** In milliseconds let x = 200, d = 100 and t = 20. The earliest pending interval is 120. A half adjustment makes it at least 160. A second-click lag of 59 is impossible and 60 is possible. With two separate examples at lags 30 and 65, the first rules out every t from 0 to 30 and the second rules out every t above 30 up to 50. Allowing a different t on each pair saves both. As a *common* rule the fraction can approach one half from below, but cannot attain it.

## Four uncertain marks

For a fixed nominated pair after the margins in the [plan](plan.md#time-uncertainty-and-decision), all four stamps can move independently by ±e. Differences d and D use disjoint stamps. Set

    m = d − 2e,    L = D − 2e,    U = D + 2e.

A contradiction survives **every** perturbation exactly when

    t ≤ L    and    U < b m + (1 − b)t.

The first failure lets the click be already emitted. For the second choose the smallest d and largest D. The observable forbidden interval for nominal D thus has width max(0, b(d − t − 2e) − 4e), closed at its left and open at its right. This models total timing errors including any residual path corrections. It does not repair assignment, reorder the nomination or recover a missing mark.

For b < 1 an individual conflict holds on ((U − b m)/(1 − b), L] within the allowed latency range. For b = 1 require U < m and t ≤ L. [pending.py](pending.py) counts at zero and changes immediately **after** each endpoint, combining ties before testing the next count. The minimum over all common t is the smallest number of exceptions. Only intervals covering the entire range force an exception when each pair can choose its own t. No distribution or independence across dates is required for these statements.

For a fixed t every pair with t ≤ L and U < m imposes the ceiling

    b ≤ (U − t)/(m − t).

Use 1 if none applies. Each active ceiling decreases strictly until its pair leaves immediately after L. Thus the supremum of the common fraction occurs at zero or as a right limit just after such a departure. A larger right limit below 1 is unattained. A limit of 1 in an empty active set is attained. With separate latencies each pair either escapes at the top T of the latency range or imposes U/m at zero. Take the smallest of those remaining caps. The claims are sharp for these boxes and an unrestricted positive schedule for each pair.

## From arrival at the tag to the two relevant times

This [secondary calculation](path-plan.md) uses conditional physical scales from [a direct-path analysis](../../theories/current/prefix-tracks.md), with different geometry. In [paths.py](paths.py), all times are in ms. A's measured stamp already includes travel to the recorder. Add g, the travel time to the hearing point minus travel time to the recorder. For B subtract its travel time h to the recorder. Thus d and D each need a subtraction u = g + h, in addition to independent marking errors ±a.

Assume constant sound speed c ≥ 1,450 m/s and all point speeds at most v = 10 m/s. If both points on B remain within R metres of the tag at equal times, the path difference between arrival at one point and the other is bounded by R plus v times the arrival-time difference. The same argument applies from emission to reception of B's own sound. Hence

    H = 1000 R / (1450 − v),    −H ≤ g ≤ H,    0 ≤ h ≤ H,    −H ≤ u ≤ 2H.

Let X = x + 2a and Y = y + 2a for the intervals on the recording clock. If A's two emissions are P apart, the source moves at most vP and the recorder at most vX in consistent time units. Then (c − v)P ≤ (c + v)X. The two A arrivals at the ear are at most X + 2H apart. B's two emissions are at most Y + H apart. Bound the changes of three separate path lengths by the sums of endpoint travel. A-to-ear contributes at most v(P + X + 2H), A-to-tag contributes v(P + X), and B-to-tag contributes v(2Y + H). On division by c, using the slowest allowed sound speed throughout, the following bound results.

    |u₂ − u₁| ≤ K = min(3H, (v/1450) [2 (1450 + v) X/(1450 − v) + 2X + 2Y + 3H]).

Compare K = 0, this motion bound and K = 3H. The worst lower end L takes u₂ = 2H. To maximize corrected D minus b times corrected d, choose u₂ = −H and u₁ = −H + K. Indeed −u₂ + b u₁ ≤ −(1 − b)u₂ + bK for every allowed b. The same conflict formula therefore applies with

    m = d − 2a + H − K,    L = D − 2a − 2H,    U = D + 2a + H.

Here m is the value at the optimizing corner, which can exceed the marginal minimum of corrected d. The low and high tests need not use the same corner. These bounds are exact for the offset polygons. They only enclose possible physical trajectories. Compatibility inside a polygon is insufficient to construct a track. The path length, sound speed, assignment and ±2 ms marking allowance have not been validated on these events.

## Checks and limitations

* [check.py](check.py) reconstructs the source tuples separately with decimal times, including both first intervals, first and second lags, margins and screens. All 138 match. It writes the three possible scheduling branches as linear inequalities, including strict ones, and removes the unseen schedule and perturbed lags using Fourier–Motzkin elimination. Endpoint counts, exact ceilings and fractions just either side agree in 144 settings. [path_check.py](path_check.py) sums the endpoint displacements separately and checks polygon vertices in 1,455 pair/scenario combinations. Projection at those vertices agrees in 144 additional sweeps. For fixed latency escape is a union of linear half-planes, so a feasible escape occurs at some vertex. The original summaries were byte-identical after retaining both intervals for this extension.
* Every timestamp is an annotation on a single recorder. We did not independently verify direct pulses, clipping, masking, sampling precision, identity, reception or the smoothness of the recorder clock. No external clock alignment is used. A skipped section within a pair would breach the error model. Wearer assignments can track [loudness](../../theories/current/caller-audio.md). An outside role may pool multiple animals. We use no inter-pulse size estimate, type, repeated caller identity or count of silence. Missing rows can change adjacency.
* The restricted screen removes all [registered paired views](../../tools/coda-pairs.md), including conflicting wearer assignments, and checks for shared clicks or similar initial sequences. It is retrospective and can depend on agreement. The [overlap audit](../../theories/current/second-voice.md) and [missing clicks](../../theories/current/ending-sound.md) show that neither screen guarantees a complete or correctly assigned record. Date omission includes the known problematic recording's date. Dates come from deployment keys, avoiding multiple text spellings. Only date counts and omission ranges are released to avoid identifying individual records.
* These are deterministic constraints on selected annotations. Fractions of incompatible pairs do not estimate the population frequency of responding. No test of a missing biological effect is made. Weak adjustments, a skipped update, recovery of the original rhythm, anticipation and a common activity change all remain possible.
