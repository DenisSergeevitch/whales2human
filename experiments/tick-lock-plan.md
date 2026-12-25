# Is the third click a local timing anchor in four-click codas?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory transfer

The [screen](https://github.com/weals-theater/whales2human/tree/cde0b4382d7695c8b778d13a7824195451250794/experiments/sequence-tests/field)
selected this after earlier experiments on these archives. In
497 Mediterranean file-by-type cells, the mean disagreement at
click three was 29.181 ms versus 35.854 ms averaged over clicks
two and four. Fifteen of 16 years favored the third. We know
that contrast. We have not scored the separate controls below
or tested this effect on the Pacific collection.

[Hersh et al. S782M](https://osf.io/download/hvj6k/) SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
[Hersh et al. S02 v2](../SOURCES.md#s02-pacific-codas) SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Use all valid dates with four clicks and positive finite gaps A, B,
C in seconds. Sum these intervals. After the full sequence, compare
times from the first mark. No forecasting a listener, assuming common
caller identity or interpreting an unmatched annotation as silence.

## Tests before scoring

A variable closing gap can inflate the neighbor average even if
the third mark is less stable than the second. For all unordered
pairs of calls per cell calculate mean absolute discrepancies in
A, B, A+B and A+B+C. Compare A+B separately to A and A+B+C.
Also compare with the expected discrepancy of A+B after randomly
permuting B within the cell. Preserve each interval distribution.
Compute the expectation exactly. Averaging the two signs of a
donor difference gives max(|ΔA|,|ΔB|), averaged over independent
pairs drawn from the same cell, with the original pairing allowed.

Use Mediterranean files within area and date and Pacific grpvar
within loc and date. Require valid keys and at least two calls.
First separate by published type, excluding missing types. Then
repeat ignoring type altogether, including untyped calls. This
guards against tight grouping produced by the annotation model.
Average pair scores within cell, cells within file or group,
then files or groups within area-date, visits within year and
years equally. The two archives are separate collections. Do not
pool their labels or estimates.

For each archive require ≥20 typed cells and ≥5 years. With
support retire the proposed local minimum if the third-click
discrepancy is no lower than either neighbor in either archive.
Otherwise advance only with ≥1 ms advantage over each neighbor
and the permutation in both archives, every year deletion still
positive, a positive lower bound of a 95% year bootstrap for
each contrast and positive contrasts without conditioning on
type. Otherwise open. Show original scores, counterexamples,
year breakdown and an independent calculation. Earlier selection
and reused dates preclude population inference.
