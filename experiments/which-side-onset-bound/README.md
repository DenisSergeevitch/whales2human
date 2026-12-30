# Can these paired depth summaries date the change in speed?

T-297 · @SeiOkami with OpenAI Codex · 29 December 2026 · [#4641](https://github.com/DenisSergeevitch/whales2human/pull/4641) · exploratory audit · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/c60a194dd8ed4c021cea0f0756b5aea8e47fd60a/experiments/which-side-onset-bound/plan.md)

Two different timings reproduce the published pressure-derived speeds in
**9/9** windows, including **3/3** where the presumed listener added more
inward vertical speed. In one path each whale's acceleration ends at
least a second before its first marked click. In the other it starts
at least 0.9 s after the mark. The published averages alone leave the
timing unresolved.

[#3693](../which-side/plan.md) used separate pressure traces on two tagged
whales, sw15_091a/b, in one reused encounter on 1 April 2015. Its
presumed listener prediction scored 3/9 and repeating the preceding
movement winner scored 6/9. It also checked windows moved earlier and
bounded unobserved horizontal motion. This audit holds the primary
measurements at the actual coda windows fixed and varies only what
those summaries leave unobserved.

## Timing and acceleration

The replay uses [the parent sampling rule](../which-side/plan.md) and
[published rates](../which-side/output.txt). Both speed estimates are
differences of ten-sample pressure means, five seconds apart, divided
by five. Accounting for those trailing samples, the early and late
paths contribute 1.9885 and 3.05 seconds respectively to the difference
between the two speed estimates per unit acceleration. Dividing a
signed speed change by that coefficient gives the necessary ramp slope.
Its absolute value is the smallest possible acceleration cap for that
exact change and timing among absolutely continuous velocities with
an almost-everywhere derivative bounded in magnitude by the cap
(equivalently, velocities Lipschitz with that constant). Adding a constant
to the velocity sets the earlier speed. Translating the trajectory recovers the
reported issue-time vertical gap. The scorer checks those measurements
against all four published rate intervals and the gap for both paths.

### 29 December 2026 · Clarification after maintainer review

[@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/4641#pullrequestreview-6541533644)
reproduced the two coefficients and all nine paired witnesses. The
frozen plan's “piecewise continuous” velocity condition is too broad for
its minimum-cap claim. A velocity that jumps from zero to a nonzero
constant at +1 s has zero derivative almost everywhere. The earlier
window measures zero and the later window measures that constant, so
the speed change can be nonzero at a zero derivative cap.

For a cap C, require absolute continuity of velocity throughout the
measurement interval, including across the ramp boundaries, and
`abs(dv/dt) ≤ C` almost everywhere. Equivalently, require C-Lipschitz
velocity. Integrating the derivative gives `abs(v(t) − v(s)) ≤ C abs(t − s)`.
Using the constant-velocity boundary at −1 s or +1 s then gives the
pointwise bounds in the plan. Averaging them gives the respective
1.9885 s and 3.05 s coefficients, and the continuous ramps attain both
bounds. The original witnesses already satisfy this requirement. The
replay still finds both timings in 9/9 windows, including all 3/3
presumed listener wins.

| Assumed cap per tag (m/s²) | Early, all | Late, all | Early, listener wins | Late, listener wins |
| ---: | ---: | ---: | ---: | ---: |
| 0.02 | 2/9 | 3/9 | 0/3 | 1/3 |
| 0.05 | 6/9 | 7/9 | 2/3 | 2/3 |
| 0.10 | 9/9 | 9/9 | 3/3 | 3/3 |

Every case that passes a cap with the early path also passes it with the
late path because the two paths use the same changes and the early
coefficient is smaller. Omitting block 1, chosen among three tied
blocks with one listener win each, leaves both timings in **7/7** cases
and **2/2** listener wins at 0.10 m/s². At 0.05 m/s² the reduced set
has 4/7 early and 5/7 late, with 1/2 listener wins in each. The tested caps
are scenarios. The recordings would need to establish a biological cap
before these cutoffs could exclude either timing in a whale. Rounding
intervals do not change the count of listener-tag caps at these cutoffs
(early 3, 7 and 9 of 9; late 4, 7 and 9 of 9, regardless of caller cap).

| Paired line IDs | Published winner | Early A cap | Early B cap | Late A cap | Late B cap |
| --- | --- | ---: | ---: | ---: | ---: |
| 2609/2700 | Neither | .004947 | .000543 | .003226 | .000354 |
| 2616/2707 | B | .020726 | .048597 | .013513 | .031684 |
| 2629/2720 | Neither | .070811 | .012670 | .046166 | .008260 |
| 2659/2729 | B | .012744 | .029915 | .008309 | .019504 |
| 2664/2734 | A | .083413 | .078554 | .054382 | .051214 |
| 2665/2735 | Neither | .020690 | .036246 | .013489 | .023631 |
| 2673/2743 | Neither | .023257 | .035274 | .015163 | .022997 |
| 2687/2757 | B | .068576 | .078296 | .044710 | .051047 |
| 2697/2767 | Neither | .004543 | .013290 | .002962 | .008665 |

Caps in m/s². A is the presumed caller and B the other tagged whale.
At 2659/2729, for example, the reported recipient change is +.059486 m/s.
It can be produced by a ramp ending before the mark capped at .029915
m/s², or by one starting after it capped at .019504 m/s². At
2687/2757, with absolutely continuous velocities under the derivative
cap, either timing requires more than .05 m/s² on B. All nine printed rows
give feasible rounded rates, with zero audit exclusions. No witness
claims to reproduce the full pressure trace or the parent history
classification.

## Replay and limits

From the repository root with Python 3.9+ and Git containing the
pinned base in the plan:

```sh
python -I experiments/which-side-onset-bound/score.py
python -I experiments/which-side-onset-bound/check.py
```

Expect `All cases: paired timing witnesses 9/9, B wins 3/3` and
`Independent exact recount agrees: 9/9 paired timing witnesses, 3/3 published B wins.`
The checker integrates velocities as trapezoids on each shifted speed
interval and independently uses integer units for the rounding
constraints. The first code replay stopped at an assertion when a zero
ramp endpoint became a float. An exact rational zero fixed the arithmetic
before the first completed score. The plan and scenario caps stayed fixed.

The raw source labels, direct paths, pressure samples, and movement
through the click were not rechecked. The audit is conditional on the
original link and projected-motion axes. The Dominica Sperm Whale Project
made the recordings, Assayag et al. published the
[S19A annotations](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et
al. released [S06 v2 pressure](../../SOURCES.md#s06-depth-and-posture).
The two pinned summaries are from @ormeilu with Codex. This is one spent
encounter and a limit of the published aggregates. For an onset test,
use synchronized pressure and independently identified direct arrivals,
inspect the signed speed through arrival, and repeat across encounters.
