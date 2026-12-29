# Can the tag read the rhythm inside one coda?

T-4003 · [#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Plan](../../experiments/coda-imprint/plan.md) ·
[Replay, credits and proof](../../experiments/coda-imprint/README.md)

**Most substitutes came from another call of the same type.** Of
387 pairs of short calls credited to other whales, **371 (95.9%)**
share the same S19A `guy_coda_type`. Across all 387 pairs, a tag
favoured the actual intervals over their reversal **57.94%** of the
time. Replace the interior clicks with those from the paired call,
keeping the two outer clicks fixed. The tag still favoured that rhythm
over its reversal **59.09%** of the time. Asked to choose between the
two, it picked the real one **47.87%** of the time. This was a follow-up
to an unexpected result, on the same observations.

## Original test

A coda is a short series of clicks. [@gulldan's T-2648](../../discoveries/click-imprint.md)
showed that a tag's movement record could sometimes distinguish the
order of **48 regular search clicks**. [T-3643](click-source-clocks.md)
by @EugenDeSavoyen and [@abarsegov's check](click-source-clocks.md#what-can-the-positive-control-detect)
showed how little of that advantage remained on five clicks. Picking
the credited tag on a paired coda also failed. Here we give the test
one recording, the start, the end and all gaps of one coda. Can it
choose their order? How strong a signal could that comparison see?

On each tag separately we estimated the small, signed three-axis
pattern around regular [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
marks in [S06](../../SOURCES.md#s06-depth-and-posture).
We added copies at each candidate time, removed a straight trend and
chose the order with the smaller squared error on all three axes.
The test uses the entire window. It is a retrospective measurement.
[S19A](../../SOURCES.md#s19a-retagged-deployment) Focal 1 means the
annotators credited the tag wearer, Focal 0 another animal. Either
credit could be wrong. No direct path, sender or listener is verified.

| Choice on 11 reused dates | Cases | Acceleration | Shift ±17 s | Magnetic field | Shift ±17 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 regular clicks | 790 | 56.20% | 48.66% | 50.84% | 52.12% |
| First five of those | 790 | 51.45% | 48.28% | 49.88% | 48.84% |
| **Focal 1 coda** | **430** | **51.41%** | **49.92%** | 50.32% | 46.58% |
| Focal 0 coda | 878 | 59.59% | 46.75% | 53.81% | 50.23% |

Rates give dates equal weight. Shift the observations in both
directions and average. The 24-click control passed 55% and a
five-point advantage. The **Focal 1 prediction failed** all three
margins. It needed 60% and five points above each of the shifted
comparison and Focal 0. Its advantage over shifts ranged from −2.65
to +3.75 points leaving one linked group out. Focal 0 stayed ahead
by 6.63–10.64 points. Removing 106a, 061b and 090b together gave
51.64% on Focal 1 against 47.31% shifted and 59.10% on Focal 0.

## Would an exact copy have worked?

We planted either candidate at its own strength in the nearby shifted
record, scoring both orders equally. The reader even knows the shape
and strength of the added trace. On the 430 Focal 1 schedules it still
reached only **54.76%**. The strength needed for 60% was about
**2.59 times** the fitted search pattern, 2.21–3.11 leaving out a
date or a linked group. With the orientation of the added rhythm
known to us this calculation has an [exact threshold](../../experiments/coda-imprint/README.md#what-amplitude-is-enough)
on each background. It says nothing about how much a real click moves
a tag. Shorter rhythms, ordinary body motion, clock error, shared
vibration, mounting changes and a different pattern during codas all
remain possible. See [what a test can see](../current/chance-summary.md#could-the-test-have-seen-it).

## Why did the other calls do better?

After seeing the role difference we [specified an exchange](../../experiments/coda-imprint/another.md).
The Focal 0 score was still 55.62% against 49.55% shifted without
the two small dates with the highest scores. But that comparison
moves every candidate away from the marked call. We instead took
pairs on the same tag with the same credit and count, at most 10%
apart in duration. We exchanged the interiors both ways, stretching
the incoming rhythm to land exactly on the original endpoints.

| Acceleration, equal dates | Pairs | Real vs reversed | Substitute vs its reversal | Real vs substitute |
| --- | ---: | ---: | ---: | ---: |
| Focal 0 | 387 | 57.94% | 59.09% | 47.87% |
| Focal 0 shifted ±17 s | 387 | 47.80% | 46.58% | 47.52% |
| Focal 1 | 183 | 54.50% | 58.44% | 49.77% |

Ten dates per row. Focal 0 failed the extra test. The real rhythm
needed a five-point lead over the substitute in the first two columns
of rates and 55% in the last. After omitting any linked group the lead
ranged from −3.63 to +2.31 points and direct choice from 46.47% to
50.09%. The comparison is compatible with sensitivity to the broad
pattern around a call. It cannot identify which particular intervals
occurred.

There is a catch. [Checking distances afterwards](../../experiments/coda-imprint/scale.md),
the median displacement of an interior click, averaged within each
Focal 0 call, was **167.56 ms** under reversal and **13.76 ms** under
exchange. Samples are 100 ms apart. For the latter choice a planted
copy reached only 52.32% at its fitted strength. Two rhythms can be
genuinely different yet too close for this reader. The result leaves
the cause of the coarse preference open.

[@crimeacs pointed out the type overlap](https://github.com/DenisSergeevitch/whales2human/pull/4003#issuecomment-8123238539).
We [checked both catalogue fields](../../experiments/coda-imprint/README.md#type-overlap).
Only **10 of 387** pairs differ under both classifications. A reader
sensitive to coda type could favour both versions over their reversals.
The exchange tests the exact timing of one call and leaves sensitivity
to type unresolved.

For future claims about type, **pair calls of different types**.
Set the smallest displacement worth distinguishing first. Plant
signals of measured strength and timing uncertainty on realistic
backgrounds at that displacement. If they are recoverable, test
independently localized clicks on fresh deployments with faster
motion samples and a measured relation between the two clocks.
