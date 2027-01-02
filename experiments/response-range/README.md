# T-4034 · Estimating a contrast on overlapping schedules

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[Question](../../theories/current/response-range.md) ·
[Plan before scoring](https://github.com/weals-theater/whales2human/blob/0d713fa2378a95eb5dd18278a7e1ca7f0452fb15/experiments/response-range/plan.md) ·
[Transfer check after the first controls](https://github.com/weals-theater/whales2human/blob/2942d612e1a535a316f4d4f5edc21446d1b11da5/experiments/response-range/isolation-plan.md)

The [proof](proof.md) gives an estimator with a guaranteed absolute
error and two assignments proving no estimator can do better in the
worst case. This is a measurement study on reused schedules. It makes
no forecast and uses no observed posture. The numbers are fractions
of gravity in an additive projection model.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2. Save the
[original S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as `../S19A.csv` outside the repository. Run at the root.

```sh
python3 -I experiments/response-range/score.py ../S19A.csv
```

Optional arguments `--figure ../precision.svg` and
`--certificates ../weights.json` regenerate the [figure](precision.svg)
and export local coefficients for the primary case. Keep timings and
coefficients local. No network calls or other datasets. Use
[panel.py](panel.py) for the exact input hash, exclusions and weights,
[bounds.py](bounds.py) for the two certificates, [frontier.py](frontier.py)
for the boundary and [validation.py](validation.py) for ranks and small
direct comparisons. A run requires assertions. Compare numerical brackets,
since different optimizers can choose different equally good weights.

To check a local certificate for a date, take `beta` as 150 class levels
in units of B = .024, 50 lags per class in order 0, 1, 2. Keys of `w`
are 10 Hz sample indices. Missing keys have weight zero. Multiply each
reading in the original units by its weight, sum and **divide by 50**.
Average dates equally. The coefficient file is a design for these
schedules only. Never apply those indices to another recording.

## Checks on the schedule

[Selection and attachment bounds](plan.md#same-opportunities) follow
[#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973)
and [@crimeacs's three classes](https://github.com/DenisSergeevitch/whales2human/pull/3973#issuecomment-8123308306).
All 2,452 contributions can enter the sum. For scoring, exclude in
order 672 by count or type, 644 by role or bout, 593 by overlap,
five by attachment and 420 without both classes in their cell. This
leaves 84 targets and 34 controls in 20 cells across 17 bouts.

Here R is the minimum worst-case error. For the primary scenario δ and
ε both equal .0024. In the last two columns both five-click classes
repeat exactly and every other contribution can vary up to the cap.
The first shares these curves across all typed five-click calls.
The second shares them only across scored calls. Both columns keep
ε = .0024. Equal dates always means equal weight per included date.

| Tag or deletion | Targets / controls | Primary R | All typed fives | Scored only |
| --- | ---: | ---: | ---: | ---: |
| 106a | 3 / 3 | .006560 | .003600 | .003696 |
| 061b | 53 / 17 | .006736 | .001323 | .002400 |
| 078a | 15 / 8 | .005090 | .001511 | .002724 |
| 085a | 6 / 4 | .005739 | .001202 | .003792 |
| 090b | 6 / 1 | .006552 | .001728 | .012000 |
| 100b | 1 / 1 | .006840 | .001884 | .017760 |
| Equal dates | 84 / 34 | .006253 | .001875 | .007062 |
| Without 061b | 31 / 17 | .006156 | .001985 | .007994 |
| Without repeat set | 57 / 21 | .006712 | .002269 | .007952 |
| Without 061b and 090b | 25 / 16 | .006057 | .002049 | .006993 |

The primary prediction held on six dates. Leave-one-date-out means
ranged from .006135 to .006485. A second Codex agent reconstructed
the six schedules independently and checked the proposed levels by
minimizing over local prices, and the weights by their worst-case sum.
The mean lay in [.00625279291, .00625279307]. Each date's bracket
was narrower than 2.13 × 10⁻¹⁰. In 24 artificial tests a separate
program with one variable per contribution and explicit pairwise
range constraints agreed within 10⁻⁸ of the cap in normalized units.

## What happens with perfect readings?

| Curves allowed to vary freely, others repeat exactly | Equal-date R |
| --- | ---: |
| None | 0 |
| Everything except the two five-click classes | 0 |
| The two five-click classes only | .014290 |
| All classes | .018447 |

The endpoints reproduce the review's common-curve conclusion and
the earlier **sampled** result. The earlier continuous limit .018435
asks a different question. The intermediate controls show where the
repeatability assumption matters.

In the [follow-up](isolation-plan.md) discard every time with an
unrestricted call. Compare exact ranks for the 100 remaining columns
before and after appending the five-click contrast. R uses all times,
including the discarded ones, to enforce the amplitude cap. See the
[rank argument](proof.md#discarding-unrestricted-neighbours).

| Tag | Times with only typed fives | Rank | Times with only scored calls | Rank then augmented rank | R with only scored calls sharing curves |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 1,179 | 100 | 175 | 91 → 91 | 0 |
| 061b | 16,003 | 100 | 1,406 | 100 → 100 | 0 |
| 078a | 3,579 | 100 | 536 | 100 → 100 | 0 |
| 085a | 10,171 | 100 | 245 | 100 → 100 | 0 |
| 090b | 7,585 | 100 | 212 | 84 → 85 | .007680 |
| 100b | 3,699 | 100 | 70 | 70 → 71 | .014400 |

Without transfer beyond the scored calls, R averages .003680. With
ε = .0024 this rises to .007062. The 090b case reaches the .012
boundary exactly. The first rounded levels on several other dates
missed a constraint by one integer unit, 1/(2520 × 10⁹) of B. We
shrank those levels toward zero before checking all constraints.
The checks use feasible values only. No outcome rule changed.

## How much uncertainty can be allowed?

Smallest budgets making ±.012 simultaneously possible on the same
measurements, with all three classes having the same variation limit.
The interval endpoints below are rounded outwards.

| Limiting case | Lower bound | Upper bound |
| --- | ---: | ---: |
| δ = 0, minimize ε | .01619517 | .01619551 |
| ε = 0, minimize δ | .01090882 | .01090904 |
| δ = ε, minimize both | .00460594 | .00460604 |

Across the whole interval 0 ≤ δ ≤ .024, the maximum vertical width
of the [boundary](precision.svg) was below .000070. The plotted
lines are the two bounds. The script prints all knots and supporting
lines. Beyond δ = .01091 the required ε is zero.

For a schedule with one contribution per time, the error is exactly
2 min(B, ε). Direct readings bound each contribution by ε at zero
trace. Constant opposite values at the two scored classes attain
this bound, even at δ = 0. The numerical check at ε = .006 initially
bracketed .012, and this construction settles equality. Reading the
original boundary at ε = .006 **after scoring** gives a crossover δ
between .0029005 and .0029309. With more variation, isolated windows
can be preferable. A fixed absolute noise budget per summed reading
is crucial to this comparison.

## Sources and scope

[DSWP via Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment),
[S06 attachment information](../../SOURCES.md#s06-depth-and-posture)
and [method credits](../../SOURCES.md#s4034m-optimal-recovery).
See the [plan](plan.md) for links, known faults and exclusions.
Sensor uncertainty, nonlinear interactions, misassigned arrivals, changes
in source direction and unmarked events are outside the calculation
unless their combined residual fits the assumed error allowance.
