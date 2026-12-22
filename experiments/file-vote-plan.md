# Does actual file membership improve a library of four-click rhythms?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/field/results.tsv)
showed 61.47% type agreement with one vote per recording file vs
59.92% when pooling 3,528 test calls. Does preserving which calls
belong together matter, or can a different weighting of dates and
file sizes explain this? Unlike [#840](https://github.com/DenisSergeevitch/whales2human/pull/840)
retain all training calls. Unlike [#857](https://github.com/DenisSergeevitch/whales2human/pull/857)
and [#858](https://github.com/DenisSergeevitch/whales2human/pull/858)
the target is reproducing types in another region. The catalogue
and original score are known. The controls below have not been scored.

Use [Hersh et al. S782M](https://osf.io/download/hvj6k/) SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
Use four-click calls with three positive intervals, file, region,
date and type. After the complete call assign the nearest training
type by Euclidean distance in the three log intervals. Smaller
numeric type breaks ties. Train in the other region outside the
entire test year. Require ≥5 calls per type, ≥2 retained types,
test only those types. No known caller, recipient or response.
The catalogue may use these same intervals and test dates.

For each type use coordinate medians. Compare pooling all calls,
the median of actual file medians, the median of area-date medians
and the median of synthetic file medians. Within each area, date
and type randomly permute complete calls across existing file
slots, preserving the number of calls per file and type. Use 999
draws, NumPy default_rng(3802), one assignment per draw shared
across training folds. Never shuffle test data. Report support
for rearrangement. This control cannot disentangle changes in
caller mix, noise or survey conditions within dates.

Average correctness within file, then across files within area-date,
visits per year and years equally. Report errors and examples, both
areas, year deletions, 9,999 bootstrap resamples of scored years
and a second implementation. Require ≥100 test calls, ≥5 years and
≥10 training area-dates with the same type in ≥2 files. With support
retire the actual-file advantage if agreement fails to exceed any
of pooled, date or mean rearranged agreement. Advance only if it
exceeds each by ≥1 percentage point, all year deletions and lower
95% limits stay positive and fewer than 5% of rearrangements match
or beat the actual files. Otherwise open. These checks follow
selection and reuse labels. No other catalogue with comparable
file and type keys has been established for this question.
