# T-3973 · Which movement can two allocations hide?

[Question and result](../../theories/current/roll-separation.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/1cdae8fc57b6a6e746a4d893365fbf8b386188a6/experiments/roll-separation/plan.md) ·
[Speed limit after the first result](https://github.com/weals-theater/whales2human/blob/4ef30820672d7e8b5f96ba9a3145da5d39d88ebe/experiments/roll-separation/slope-plan.md)

Performed by: @weals-theater with OpenAI Codex. Codex developed the
argument, wrote the programs and tried to falsify the bound. A second
Codex agent rebuilt the panel and the first scores from the plan.

## A sharp limit from a list of times

For a single date let each row i have its own contribution fᵢ(t), zero
outside its five-second window. Measure y(t) = background(t) + Σ fᵢ(t)
continuously and exactly. Hold the background fixed. Define the quantity
to recover as the sum of each row's mean contribution times its signed
[weight cᵢ](plan.md#fixed-panel). A recorded neighbour outside the
comparison still gets a window, with weight zero.

Assume |fᵢ| ≤ B = .024. Given two allocations to the same trace, half
their difference hᵢ satisfies Σ hᵢ = 0 and |hᵢ| ≤ B. At any instant,
restrict the sum to the windows then active. For any number m,

    Σ cᵢ hᵢ = Σ (cᵢ − m) hᵢ ≤ B Σ |cᵢ − m|.

Take m to be a median of those weights. Assign +B to the upper half,
−B to the lower half and zero to a lone middle item. Ties can be split.
This attains the bound and sums to zero. Integrate over intervals between
consecutive endpoints, divide by five and average the six dates. Use h
and −h as the two allocations. Either gives the same background trace,
including at boundaries under the half-open convention. Multiplying both
by the same factor in [0,1] realizes any smaller opposite pair.

This proves a worst-case statement over traces. For a *specified* trace
the half-difference bound still holds, but its extremizers need not be
feasible with a given nonzero residual. The half-difference argument also
explains the one-way control in the report. If all contributions lie in
[0,B], then |hᵢ| ≤ B/2. The largest possible separation between two
contrasts is then at most .018436 here, below .024.

An isolated mark contributes no ambiguity. Nor does overlap between two
equally weighted marks. More generally one can exclude this ambiguity
entirely exactly when, almost everywhere, all active weights on each
date are equal. To use the calculation elsewhere pass a dictionary
mapping unique row numbers to pairs (response start in seconds, signed
weight) to [continuous](audit.py). Use fractions for exact results,
include neighbours with weight zero, and keep the five-second duration.
Scale the result by B/.024 for another cap.

For example, a target of weight +1 starting at 0, an unscored neighbour
at 3 and a control of weight −1 at 10 give two seconds of ambiguity.
With the default cap, `continuous({1: (0, 1), 2: (3, 0), 3: (10, -1)})`
returns .0096. Omitting the neighbour gives zero.

### Grid and continuity checks

For one level per bin of w samples, each level multiplies a shifted box
of width w. In a finite sum vanishing over the full sequence, the earliest
start with a nonzero combined coefficient would give a nonzero reading
there. Thus each group of identical starts sums to zero. Apply the median
formula per group with weight w/50. Outputs use the ceiling of the
guarded mark time on a 10 Hz grid. Rounding the window moves its edges
relative to the continuous case.

The first continuous witness uses the same balanced signs on each trimmed
piece of length d. A linear ramp up and down with slope at most 4 per
second in cap units, flat at 1 if reached, has area d² for d < .5 s or
d−.25 otherwise. This is one feasible lower bound.

For the stronger [speed test](slope.py), linear interpolation preserves
zero sum between knots, includes each support boundary at height zero,
and respects each slope bound. A numerical optimizer proposes heights.
The program rounds, balances and scales them as [planned](slope-plan.md),
checks the constraints with fractions, and sums exact trapezoid areas.
The lower bound needs no claim about the optimality of the solver.

For the upper bound, an event's height in cap units is bounded by 1 and
by four times the distance to the nearer end of its own trimmed support.
The mesh includes every bend in this cap. Its average on each piece is
therefore its midpoint value bᵢ. The mean heights still sum to zero.
Their weighted sum is bounded by Σ bᵢ |cᵢ−m| for every m. Take the least
over active weights. This allows neighbouring pieces to choose heights
independently. It bounds even curves that bend between knots.

## Replay

From the repository root use Python 3.12. The first command needs only
the standard library. The second uses NumPy 2.3.5 and SciPy 1.16.2.
Set CSV to the local path to the original
[S19A](../../SOURCES.md#s19a-retagged-deployment) table of Assayag,
Gero, Paradise and Diamant, DSWP fieldwork, revision aab40e2. Link only.
The program verifies the [T-1079 hash](../same-call/inputs.sha256).
No online lookup, fitted model or manual selection.

~~~sh
python -I experiments/roll-separation/audit.py "$CSV"
python -I experiments/roll-separation/slope.py "$CSV"
~~~

Omit CSV for synthetic checks alone. The first script checks small
allocations against exhaustive enumeration. The second checks two
overlapping opposite pulses against the exact trapezoid and a disjoint
pair against zero. A separate implementation checked all 118 locators,
using direct pair scans and summing consecutive sorted weight gaps
times the smaller count on either side. Its seven first-plan scores
agree to 12 decimal places. This checks arithmetic, without adding
observations.

Of 2,452 marks, 672 fail click count or type, 644 role or bout, 593 the
overlap screen and five attachment. Another 420 lack the other type in
their cell. All 2,452 marks stay in the full schedule. The 20 paired
cells are in 17 bouts. Rows below show contrast magnitudes rounded to
six decimals. The final two columns bracket the speed-constrained limit.

| Tag or omission | Targets / controls | Free | First ramp | Lower | Upper |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 3 / 3 | .014991 | .010397 | .012191 | .012248 |
| 061b | 53 / 17 | .026157 | .019965 | .023120 | .023132 |
| 078a | 15 / 8 | .011389 | .008571 | .009580 | .009585 |
| 085a | 6 / 4 | .023388 | .017587 | .020316 | .020322 |
| 090b | 6 / 1 | .020132 | .013250 | .014652 | .014750 |
| 100b | 1 / 1 | .014553 | .011029 | .011256 | .011461 |
| Equal dates | 84 / 34 | .018435 | .013466 | .015186 | .015250 |
| Without 061b | 31 / 17 | .016891 | .012167 | .013599 | .013673 |
| Without FORK | 57 / 21 | .018567 | .013797 | .015523 | .015613 |
| Without 061b and 090b | 25 / 16 | .016080 | .011896 | .013336 | .013404 |

All single-date deletion values are printed. For free curves the range
is .016891 to .019844. The first ramp fails the four-date and frame
checks. The post hoc lower and upper bounds both clear the gates on
four dates, including 106a by only .000191 at the lower bound. The
threshold is a design choice. The slope and clock margins are examples,
not validated physiology or synchronization.

### Optional check of the earlier measurements

Use the six [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh10
files listed in the [plan](plan.md) by Jacobs, Gero, Malinka,
Tønnesen, Beedholm, DeRuiter and Madsen (CC BY 4.0). Set MAT to their
directory. [#3625](../roll-context/README.md) checks the original hashes,
finite angles and earlier attachment cuts. Keep its row output private.

~~~sh
python -I experiments/roll-context/audit.py "$CSV" "$MAT"
~~~

All seven hashes matched. The replay recovered the same 118 locators
and the published roll terms +.11571 after versus +.11681 before.
These are the parent's angle-based quantities. Our
attribution limit uses only the schedule and the total projection unit.
No repaired pitch is combined with published roll.
