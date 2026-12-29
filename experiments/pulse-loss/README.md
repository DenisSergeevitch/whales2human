# Equal counts can still require a missed pulse on each side

28 December 2026 · T-4516 · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Proof](proof.md) · [Outputs](results.txt)
· [Independent checks](checks.txt)

**The timing bound passed its prediction on all five reused
encounter groups.** Of 433 links with equally long lists,
59 require at least one missing counterpart on **each** side
under the stated model. Across all 441 links, counting the length
differences alone gives 9 absent marks. The exact timing minimum
is 153 at 0.5 ms error per arrival and 45 at 2.5 ms.

These are conditional comparisons of annotated lists. They do
not measure actual sensor failure. **Tied times are excluded.**
A strictly positive gap shorter than twice the arrival allowance
is admissible, even when recorded order could be wrong. With
equal timestamps the same test can give a false claim of
feasibility. See the [counterexample](proof.md#ties-and-computation).

## What counts as a miss?

One moving source emits distinct pulses that propagate directly
at 1500 m/s. Source and both receivers can each move at up to
4.5 m/s. Range is unrestricted. Keep each linked pair separate,
with free clock origins and the same time unit on both sides.
An emission recorded on one side and absent on the other costs
one. An emission absent on both sides leaves the cost unchanged,
and any number could be missing from both lists.

We take all marks as real and each arrival as registered at most
once per side, within 0.5 ms of its time up to clock origin.
Two lists with the same length can still omit **different**
pulses. A later peak, a mistaken link, a split train, duplicate
marks or two animals inside one row can mimic this pattern.
No animal or click label is used to decide which pulses match.

For each candidate common pulse let d be the observed lag and t
the midpoint. The [theorem](proof.md) gives a matching rule. Among all strictly increasing
partial matchings, maximize the number K of matched pulses
subject to the following inequality for every two matches,

$$
|\Delta d|\le 2\kappa\Delta t+4\sigma,
\qquad \kappa=\frac{2cv}{c^2+v^2}.
$$

Here c and v are propagation and motion speeds and σ is the
per-arrival allowance. For list lengths n,m the exact minimum
is n+m−2K. It decreases by one per allowed false mark until
reaching zero. We prove necessity from the travel times and
sufficiency by constructing one moving source and both receivers
on a line, including every pulse recorded on only one side.
This construction can put receivers very far away, an intentional
relaxation. More realistic range constraints might increase the
minimum or leave no fit.

## Evidence

The [initial plan](https://github.com/weals-theater/whales2human/blob/aa5498f25e0f5f82f45c60820884987c29343ec0/experiments/pulse-loss/plan.md)
was recorded before these comparisons. This is exploratory on
previously studied observations. Starting with 461
[@lemonleks links](../../tools/coda-pairs.md), remove six split
or reused links and 14 under the time, click and
[#4389 tail](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
screens. We need no unique first match. We keep 441 links
containing 4,719 listed marks. A three-view encounter can
contribute to multiple links. All sums count **link comparisons**.
We make no demand that independently constructed histories or
false-mark budgets agree across links.

The largest possible total is 2,283 shared detections. Thus the
minimum loss is 4,719−2×2,283=153. All 144 in excess of the
length difference come from equally long lists. Of the 59
affected links, 46 need two false marks and 13 need four to
remove that excess without invoking misses. Excluding both
known clock-skip groups leaves 46 affected links out of 346
in three groups, with minimum loss 114 against length gap four.
Leaving out any one group gives 65–151 minimum losses and
25–58 affected links. The planned criteria were at least
three groups overall and one after both exclusions.

| Sensitivity setting | Links | Length gap | Minimum absent | Excess | Links with excess | Groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact times | 441 | 9 | 265 | 256 | 97 | 5 |
| 0.5 ms | 441 | 9 | 153 | 144 | 59 | 5 |
| 1 ms | 441 | 9 | 103 | 94 | 42 | 5 |
| 2.5 ms | 441 | 9 | 45 | 36 | 18 | 5 |
| 5 ms | 441 | 9 | 21 | 12 | 6 | 3 |
| Stationary | 441 | 9 | 309 | 300 | 102 | 5 |
| Speed up to 9 m/s | 441 | 9 | 97 | 88 | 39 | 5 |
| Combined relaxation | 441 | 9 | 25 | 16 | 8 | 4 |
| Include every positive short gap | 452 | 21 | 173 | 152 | 62 | 5 |

Unchanged parameters follow the 0.5 ms setting. The combined
relaxation uses 1450 m/s sound speed, 9 m/s motion and an allowance
of 2.5 ms plus 0.001 times the longer listed duration on **each**
arrival. This enlarges the clock-error model without fitting a
clock drift. The last row still excludes zero gaps.

## Could the lists simply start and end in different places?

[Post hoc plan](edges-plan.md) · [Output](edges.txt)
· [Clock and boundary proof](proof.md#boundary-and-scale-checks-post-hoc)

We then required the shared pulses to form an uninterrupted run
in both lists. At 0.5 ms, 37 links in four groups cannot attain
their minimum loss this way. Keeping all loss at the edges costs
112 more marks across the panel. At 2.5 ms the counts are eight
links in three groups and 28 more marks. **These internal-loss
counts condition on attaining the optimum.** With no requirement
on overlap, one paired pulse always permits boundary-only loss.
A weaker overlap requirement of three shared pulses and 60%
of the shorter list admits all 441 links with free losses.
With only boundary losses it admits 431 at 0.5 ms and 440 at
2.5 ms.

For equally long lists, the least common error allowance making
**every** link lossless at the same speed limits is 19.3214 ms,
14.8269–19.3214 ms after omitting a single group. At 0.5 ms,
even giving the second clock any one positive scale per link
leaves 49 of the 59 incompatible links. Restricting relative
rates to within 20 or 1000 ppm of unity leaves 59 or 58.
At 2.5 ms the analogous counts are 14, 18 and 18. Unrestricted
nonlinear time warping removes this comparison for equally long
lists.

## Relation to other tests

[T-3790](../../theories/current/alternation-cost.md) measured
different openings under a 5 ms band and checked a drift bound
on selected alignments. We optimize over **all** partial matchings
including ones outside that band. [#4509](https://github.com/DenisSergeevitch/whales2human/pull/4509)
compares first common pulses across trains under a source-radius
limit, omitting one ambiguous opening. Here each train has its
own unrestricted source position and all its clicks must fit.

A hidden pulse inside a coda is different from a wholly missing
coda. These comparisons do not calibrate the gaps or roles in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
or [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
A third independently synchronized recorder with localized direct
arrivals is needed to distinguish timing and segmentation errors
from true absent pulses. Even that recorder may share blind spots.

## Replay

Use the unmodified
[S19A retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
Dominica Sperm Whale Project via Assayag, Gero, Paradise and
Diamant. Separate table terms unclear. Only aggregate outputs
and analysis code here. [Pinned tools](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/tools)
include the links, [encounters](../../tools/encounter-register.md)
and [known faults](../../tools/known-faults.md). The common reader
[lists.py](lists.py) checks the [hashes](plan.md#inputs-and-decision).
The post hoc plan was saved locally after primary results and
before the boundary and scale calculations.

Use Python 3.11 or later, standard library, assertions on.
From this directory replace both arguments with local paths.

```sh
python -IB fit.py S19A.csv tools
python -IB paths.py S19A.csv tools
python -IB check.py S19A.csv tools
python -IB edges.py S19A.csv tools
```

Compare [results.txt](results.txt), [checks.txt](checks.txt) for
the second and third commands separated by one blank line, and
[edges.txt](edges.txt). The interval recursion in [fit.py](fit.py)
agreed with the separate ratio graph in [check.py](check.py)
on all 3,980 link/settings. [paths.py](paths.py) verified all
441 primary and 452 wider-panel constructions with rational
arithmetic. There were also 252 synthetic checks, including
overlapping uncertainty intervals at and beyond equality.
