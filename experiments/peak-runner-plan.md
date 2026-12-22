# Do long gaps cluster beyond each rank's preferred positions?

21 December 2026 · @weals-theater and OpenAI Codex · exploratory

The [Pacific screen](https://github.com/weals-theater/whales2human/tree/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/pacific)
selected this from 50 questions. The two longest gaps were adjacent
in 66.79% vs 61.22% after independent column shuffles. Only five
calls represented 2017. The archive was already studied, including
[T-852](https://github.com/DenisSergeevitch/whales2human/pull/852).
We saw coverage and the earlier scores. This stronger null is unscored.

Use [S02 Pacific V2](https://osf.io/download/9hwmj/?version=2) and,
separately, [S01 DominicaCodas](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv).
SHA-256 in that order
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
and `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
Five clicks, valid dates, four positive gaps, known clan and type.
Exclude NOISE types and Unit ZZZ in Dominica. In S02 preserve the
screen's support of ≥20 rows and ≥3 years per type outside each
test year, with at least two types. Apply the same support in S01.

After click five rank the four intervals by decreasing length,
earlier positions winning ties. Measure the fraction with adjacent
first and second ranks. Group ≥5 rows within date, clan, type
and grpvar in S02 or Unit in S01. Keep every call's gap lengths
and longest position. Assign second positions uniformly over
permutations of their observed list that avoid collisions with first
positions. This shuffles rank labels, retaining the exact second-place
frequencies. The remaining lengths can occupy the two free positions.
Use exact expectations by counting allowed completions with
inclusion-exclusion. Verify independently. Test whether even these
position preferences fail to explain the excess adjacency.

Compare observed minus expected across all such rows, first in
Pacific and independently in Dominica. Repeat excluding calls with
any equal gaps before applying the group floor. Also exclude cells
with invariant adjacency count, with and without ties. Keep training
support fixed. Show counterexamples, yearly contrasts, deleting
each year, and excluding the most populous type. Average rows per
date, dates per year, years equally. Bootstrap 9,999 draws of years
on fixed scores, NumPy default_rng(3801) per archive, central 95%.

Require ≥30 rows in variable cells across ≥5 years per archive
or leave transfer open. With support, retire the transfer prediction
if either main excess is nonpositive. A candidate needs ≥2 percentage
points per archive with positive lower bound, all year omissions
positive and positive gains after dropping tied calls and invariant
cells together in both archives. Otherwise leave open. Type assignment
can itself induce these preferences. No identified caller, recipient,
response or future prediction. New annotations blind to rank order
would be needed to challenge a surviving pattern.
