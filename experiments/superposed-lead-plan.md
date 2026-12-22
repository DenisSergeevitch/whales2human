# Can two earlier pulses identify which track leads in a submillisecond mixture?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Superpose second pulses from two nearby worksheet rows with equal energy,
then swap which peaks first. Test whether the first pulses identify both
orderings, against a single-template rule and a delayed control. [#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
separated marked groups, [#665](https://github.com/DenisSergeevitch/whales2human/pull/665) perturbed an internal delay, and [#677](https://github.com/DenisSergeevitch/whales2human/pull/677) asked
about stereo level.

Reuse [S04](../SOURCES.md#s04-may-recordings), including previously inspected
timings and sound. Use the 27 launch clips of 20 and 23 May, scoring dates
separately. Use first-sheet rows as anonymous tracks and round marks to 60
kHz samples. No fitting. Repeated clicks, paths and clips on one date cannot
supply independent encounters. This tests measurement. There is no secure
individual or recipient assignment, hearing test or behavior forecast.

Take rows with two or more clicks, requiring both opening marks >6 ms from
all other marks. Center on the first largest absolute deviation from local
mean over ±2 ms, demean and normalize ±1 ms around the peak. Require both
peaks ≥5 SD (20 to 5 ms prior) with no clipping at .999 full scale within ±3
ms and usable nonzero earlier controls centered the same way at −30 ms. In
onset order within file take disjoint successive eligible rows, skipping the
first if onsets differ by more than three seconds. These are constructed
contests, irrespective of whether row labels match an individual.

Use the two first pulses as templates. Pad with zeros and add the second
pulses at known slots 30 samples (0.5 ms) apart. Produce both lead orders,
changing nothing else. At mixture end score each order separately,
withholding its assignment. For each slot and template take the maximum
absolute dot product with the mixture at shifts ±6 samples. Sum the two
assigned scores. Choose the greater sum. Require both orders correct per
pair. Ties within 1e-9 fail. Overlap may corrupt both slot scores. Test
whether the two templates together do better than either one in isolation
(assign just its best slot), and than the two earlier controls. Also count
individual hits. No gain is expected from choosing a fixed slot order.

Require 30 pairs per date, else inconclusive. Seek >60% both correct and more
than each rival on both dates and pooled after each recorder deletion. Retire
the preference if missed. Repeat at 15 and 150 samples and when the second
row contributes half amplitude in both orders. Use the actual components as
an optimistic template check. Synthetic peak times are known, direct arrivals
are not. This cannot validate separation in wild mixtures or establish caller
order.

Report losses, exclusions, file dependence and examples. Recount the primary
comparison separately with another decoder. Require new recordings before
generalizing.
