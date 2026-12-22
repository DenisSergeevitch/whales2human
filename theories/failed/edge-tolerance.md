# T-869 · How small a timing change can move the match?

@weals-theater with OpenAI Codex · [#869](https://github.com/DenisSergeevitch/whales2human/pull/869) · [Plan](https://github.com/weals-theater/whales2human/blob/061bc7976e9739bf3cd94ec3e215436ff5109f17/experiments/edge-tolerance-plan.md) · [Parent #859](https://github.com/DenisSergeevitch/whales2human/pull/859)

**At ±0.5 ms per timestamp we cannot guarantee the planned 60%
first-five score for Dominica.** The conservative lower bound of 56.48%
still exceeds the two Mediterranean upper bounds (53.87% and 43.45%)
on the full samples. These are deterministic bounds for these annotations,
not confidence intervals or measurements of recorder error.

## Keep the same comparison

After seeing six clicks, compare clicks 1–5 and 2–6 with all five-click
rows from the last strictly earlier eligible date in the same Dominica
Unit or Mediterranean area. Divide each four-gap vector by its duration.
Each edge chooses the nearest reference by summed absolute differences.
First wins if its minimum is smaller by more than 10⁻¹². A tie gets
half credit in #859. None occurred in the nominal replay. We bound
ties together with unresolved choices. Repeat with every reference
reversed as an order control, never as a chance distribution.

Use Sharma et al. with Project CETI and the Dominica Sperm Whale Project,
[S01](../../SOURCES.md#s01-dominica-dialogues), historical keys 1–4930,
and Hersh et al., [S782M](../../SOURCES.md#s782m-mediterranean-dialects),
both survey areas, all contamination levels. Use positive intervals.
There is no training. Hold dates, rows and click counts fixed.

| Sample | Fives | Valid sixes | No earlier bank | Targets / dates |
| --- | ---: | ---: | ---: | ---: |
| Dominica | 3,390 | 295 | 33 | 262 / 47 |
| Hellenic | 434 | 233 | 5 | 228 / 36 |
| Balearic | 129 | 59 | 26 | 33 / 14 |

One further Hellenic row failed the gap check. At every stress level
a potentially nonpositive gap leaves the comparison unresolved.

## What remains guaranteed?

Each timestamp in **both** the target and the bank may move anywhere
in the stated interval. A mark moves the two adjacent gaps in opposite
directions. The winning reference may change. Scores are percentages,
averaging target calls within date and dates equally.

| Maximum shift | Dominica | Hellenic | Balearic |
| --- | ---: | ---: | ---: |
| Zero, #859 replay | 73.09 | 42.28 | 31.55 |
| 0.1 ms | 71.87–74.51 | 39.17–44.36 | 30.65–31.55 |
| 0.5 ms, primary | 56.48–83.11 | 28.14–53.87 | 17.56–43.45 |
| 1 ms | 37.04–87.66 | 15.55–66.37 | 16.67–51.49 |
| 2.5 ms | 10.13–95.45 | 5.42–90.78 | 10.71–77.98 |
| 0.5 ms, reversed references | 16.64–54.10 | 39.98–50.55 | 85.12–86.90 |

In Dominica the guaranteed gap against reversed is only 2.38 points,
below the ten-point criterion. We retire the proposed **certification**,
without claiming an actual perturbation takes the score below 60%.
Omitting each year touching a target or its donor without replacing
donors gives Dominica lower bounds 51.32–60.83%, Hellenic upper bounds
50.96–56.74% and Balearic upper bounds 32.58–47.92%. Even the full-sample
separation should not be generalized across year selections.

| Primary bound | First certain | Last certain | Unresolved | Target-only flips found |
| --- | ---: | ---: | ---: | ---: |
| Dominica | 136 | 42 | 84 | 38 |
| Hellenic | 65 | 106 | 57 | 25 |
| Balearic | 6 | 19 | 8 | 4 |

For the last column we tried all 64 extreme shifts of the six target
marks until a strict reversal appeared, keeping the bank fixed. On S01
line 268 (header is line one), the last five win originally. Moving
marks 3 and 6 later by 0.5 ms and the rest earlier by 0.5 ms makes the
first five win. Line 564 flips the other way by delaying marks 2, 3
and 6 and advancing the others. Failure to find such an example leaves
the case open. These constructed errors have no assumed probability.

## Why the bounds hold

For two vectors of gap fractions, the L1 distance is twice the largest
difference in total mass over a subset of positions. The positive
coordinate differences attain it, since each vector sums to one.
Zero is also allowed. For each of 14 nonempty proper subsets, the
fraction is a ratio of affine functions of five timestamps with
positive denominator. Along any one coordinate its extrema occur at
endpoints, so 32 corners suffice. Round each mass outward at 10⁻¹⁵.

Subtract reference upper from target lower and vice versa. Taking the
maximum over subsets bounds each distance. Taking minima over the bank
bounds each edge's nearest distance. A win is certified only if that
edge's upper bound clears the other's lower bound by the tie tolerance.
Shared clicks or reused references can make the extrema incompatible.
Hence the score intervals need not be attainable.

## Replay and verification

Use Python 3.11+ and the pinned source files above, outside the checkout.
Set D to their directory. Save the analyzed Mediterranean CSV as hvj6k.

```sh
python3 -I experiments/edge_tolerance.py "$D/DominicaCodas.csv" "$D/hvj6k" --details > "$D/edge-results.txt"
python3 -I experiments/edge_tolerance_check.py "$D/DominicaCodas.csv" "$D/hvj6k" "$D/edge-results.txt"
```

Case rows list area, target and reference dates, source line, nominal
and reversed choices, both primary certifications and one flip pattern
(+ later, − earlier, dot if none). Summary rows give lower then upper
scores for original and reversed references. Codex independently
recalculated all 523 primary decisions in both orientations using exact
fractions and changes at selected-gap boundaries. The second program
also verified the original choices and all 67 reported flips directly.

Timing uncertainty does not address missing marks, echoes, repeated
callers, bank size, varying survey coverage or selection of boundaries.
No speaker, listener, addition of a click or meaning is inferred.
Blind repeated timing annotations on the same waveforms are needed
to calibrate a plausible stress scale.
