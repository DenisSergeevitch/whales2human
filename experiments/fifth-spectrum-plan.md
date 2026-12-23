# Can spectral change recover the link between two recordings?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
One reused day, 20 May 2018. [S04](../SOURCES.md#s04-may-recordings),
Gubnitsky et al. and DSWP. Use all fourteen files pinned in
[sensor-shape.sha256](sensor-shape.sha256), checked before analysis.
I know #202's four reversed spectral comparisons on early clicks, the
disputed 15/19 fifth mark in #485 and #513's S01 timing results. No
new spectral scores yet. No training, reserved data or biological test.

## What should transfer?

If the tag and path impose approximately stable spectral coloration
during a series, subtracting the mean shape of the first four clicks
might reveal a change shared by the two receivers on click five.
Alternatively the change itself depends on orientation, recording
conditions, echo or superposed clicks. After both fifth marks, with
all timing and roles withheld from the ranking, can such a difference
identify which B row goes with an A row? The reference is a tentative
four-click timing link. A and B denote devices. No assigned animals,
behavior, forecast horizon, identity or exposure.

## Freeze the reference first

1. Within the four a and three b files of #202, read only the first
   worksheet, columns 5–8. Header is row 1. Require four increasing
   marks after rounding to nearest 60 kHz sample. Link across tags if
   the first three gaps differ by at most 120 samples each. Require
   degree one on both sides over all files. Within each file pair
   require at least four such links and a first-mark offset no more
   than 900 samples from the median of the *other* links, as in #202.
   No count equality, focal flag, spectral selection or fifth times.
2. Retain a link for evaluation only with increasing fifth marks on
   both sheets (column 9). Preserve the published marks including
   disputes. At each of the ten marks use #202's measure. Read 20 ms
   before and 5 ms after, center on the strongest absolute deviation
   from the local mean within ±2 ms inclusive. Require amplitude
   ≥3 times the population standard deviation in the first 15 ms of
   that window, nonzero background and full windows. Report failures.
3. Mean-remove the 210 samples centered at the peak (105 before,
   105 from the peak), multiply by a symmetric Hann taper, use a
   240-point DFT. Take natural log power floored at 1e-20 in bins
   4–39, then subtract the mean across bins. Score Euclidean distance.
   Primary feature is fifth shape minus mean shape of clicks 1–4
   on that tag. Baselines use the raw fifth shape or that mean alone.

## Failure and uncertainty

Within each file pair with at least five scored links, rank every B
against each A by increasing distance. Score the fraction of wrong B
rows farther away than the reference B, ties half, averaged over A.
Require at least two file pairs. In each require ≥0.60 (chance 0.50),
≥0.05 above **both** baselines, and above the 95th percentile (linear
interpolation) of scores from all nonzero cyclic shifts of B answers
in A first-mark order, ties by row. Shifts preserve B feature vectors.
Fail on any contrary qualifying pair. Insufficient support alone is
inconclusive. Descriptive screens only, no population inference.

Print row IDs, ranks, top choices and misses. Report reverse ranks,
dropping each link from both galleries and queries, a 120-sample taper
at the same center using the same 240-point transform, and excluding
links with clipped primary windows (absolute sample ≥0.999) or an
overlap of first-through-fifth mark spans with another scored link on
either tag (inclusive, remove both). Check removing the disputed
a15 row 12 / b19 row 11 if present. Keep the primary rule unchanged.
Windows share a day. Timing labels may be wrong. Strong ranks would
justify a new blinded test on other days only.

Replay with Python 3.11+, numpy, soundfile and xlrd.
Run `python3 -I experiments/fifth_spectrum.py S04` with the flat
directory of seven FLACs and seven XLS files. Independently recount
links and recompute the ranking with a second implementation.

## One substitution after scoring

[#517](https://github.com/DenisSergeevitch/whales2human/pull/517).
[Original plan](https://github.com/weals-theater/whales2human/blob/d13a05dd06574c6ed8aa02f35414ed147a0ee400/experiments/fifth-spectrum-plan.md).
Only 15/19 qualifies (10 links). Change scored 49/90 and ranked the
disputed row last. 16/21 had only three complete scored links. Do not
change eligibility, pulse index, support floor or the initial verdict.

Does the independent timing proposal in
[#485](https://github.com/DenisSergeevitch/whales2human/pull/485)
resolve the worst rank? In a copy of the ten-link analysis, replace
only B19 row 11 fifth center by zero-based sample 8,113,520. Keep
the original peak search and all other marks and candidates fixed.
If signal checks fail, abstain. Report the rank of B11 for A12, the
number of A queries with correct top choice and all three rank scores
before and after. To resolve the ranking error the correct B must come
first for this A, even if the measure improves short of that. One
retrospective diagnostic only. The alternative was suggested from the
same encounter and the primary measurement already failed. Neither
rank can adjudicate the physical path on its own.

## Why did the replacement abstain?

The corrected replacement replay and separate implementation both
abstained at the proposed center. The first trial had passed completed
five-mark rows to the prefix reader by mistake, producing no comparison.
The corrected replay starts from the frozen four-mark links. All
primary results are unchanged.

Before measuring energy, test whether the other overlapping series
dominates what the rule counts as background there. The row 10
pulse at 135.2068333 s in #485 lies 18.5 ms before the proposed row
11 center. For both row 11 centers report the original peak/background
ratio and the fraction of demeaned background sum of squares within
±1 ms inclusive of that row 10 time. Compare with every full sliding
121-sample block in that same 900-sample background. Call it dominant
only above half the total. If outside the window report zero overlap.
Do not remove samples or score a rejected replacement. This measures
a selection effect at a known overlap. It cannot certify that the
earlier candidate is correct or that any particular source made it.
