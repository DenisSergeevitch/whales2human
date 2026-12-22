# T-119 · Do the peaks used to predict another whale's tilt survive a recount?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory audit of
[#119](../theories/failed/buzz-peaks.md). I know its corrected scores and
examples, the clocks, the methods, the two CSV headers and supplementary
dictionary. I have seen [#150](https://github.com/DenisSergeevitch/whales2human/pull/150)'s
bin alignment and maximum ties and [#190](https://github.com/DenisSergeevitch/whales2human/pull/190)'s
renewal result. No source rows inspected or recounted here yet. This
reuses all three deployment groups. None is new biological evidence.

## First check the measurement

Perhaps a summary count obscures the predicted positive effect of repeated
rate peaks. Compare `btab` to `ltab` in [S101B](../SOURCES.md#s101b-buzz-tables)
Data Sheet 1, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
Use just the seven #119 tags. Assign half-second bins by tag and elapsed
time within each audited buzz, allowing the 10 ms end offset from #150.
Check unique use, coverage, positive widths, cadence, missing values,
maximum rate (`rMax`) and peak count (`repChange`). Tabulate failures
by deployment and give source locators. Challenge the join by displacing
summaries one buzz within tag.

Count **interior** local maxima of the complete full-width rates, merging
a flat top into one peak. Require a rise and a fall, at least three full
bins, no gaps or ambiguity. Do not interpolate. Check strict single-bin
tops and allowing endpoints and a partial last bin separately. An ambiguous
tie, filtering choice or unclear edge convention alone cannot prove an
error. Flag a summary above even the one-peak-per-alternating-bin bound
including endpoints, or a maximum contradicted by a fully covered sequence,
and investigate alternative explanations before attributing a discrepancy.
Audit acoustic measurements before scoring any forecasts.

## Test the same prediction

At B's audited buzz start, more peaks in A's latest completed buzz should
predict higher square root of B's pitch variance over the coming buzz.
Use the [corrected clocks, assignment, cutoffs, exclusions, baselines,
ridge penalty and weights](buzz-peaks-plan.md) unchanged. P is B's
immediately previous buzz ending >0–600 s earlier. A is on a different
wearer and finished 30–600 s earlier. Keep both directions together
through midnight. Fit only on 18 July 2005, test on 1 and 5 July 2017.
Shared prey and B's movement already underway are rivals. The tags
distinguish wearers. No direct arrivals, pulse-level echo check or proof
of hearing. Unmarked time does not imply silence.

Replay the original. On common triples with recountable A and P, compare
the original count with the recount, replacing both earlier counts and
refitting on the same eligible training cases. Never select by B's new
peak count. Score context minus augmented mean squared error within
recipient, then average recipients within day and days equally. Compare
also with history and repeat. Print exclusions and every miss. Challenge
with #119's within-tag depth and duration rotations preserving donor reuse,
a quality restriction on A, P ending ≥30 s earlier and deletion of each
most used A. Recheck decisive counts and losses independently.

Require ≥20 cases, ≥10 distinct A and both directions on each test date.
Less is inconclusive. A nonpositive training coefficient or nonpositive
gain on either supported date fails the recount prediction. A candidate
needs ≥2% saved each date, beating history and repeat, pooled rotation
tail ≤.05 and positive pooled gains under the challenges. Otherwise
inconclusive. No changes to rescue a failure. A fresh test would require
synchronized paired signals, continuous posture and prey context.

Run from the checkout with Python 3.11+ and NumPy, keeping the ZIP outside.

```sh
python3 -I experiments/buzz_peaks.py "$D/buzz.zip" --test
python3 -I experiments/buzz_recount.py "$D/buzz.zip" --details
```

## After matching, before any forecast replay

[Initial plan](https://github.com/Waland2/whales2human/commit/b43cac01d7384c6a548286786f91750ba014e03c)
· [PR #234](https://github.com/DenisSergeevitch/whales2human/pull/234).
All 27,202 bins map to 1,108 buzzes. The partial bin is **first**, never
last. Use all full bins as planned and check inclusion of the actual
partial bin. Three rows are short and five more lack summaries. Of 1,100
comparisons, 551 interior counts agree and 549 are smaller. None exceeds
the alternating-bin bound. Inspecting 2005 examples suggests counting
**starts of falls**, including flat stretches followed by a drop, could
explain the extra peaks. Check this against the reverse convention (ends
of rises), both with and without the leading bin. Compare on 2005, then
report the same diagnostics unchanged on 2017. This interpretation is
exploratory. Do not treat a matching formula as the authors' code.

Thirty maxima exceed every full bin and 55 fall below. Check the former
against one detection in 10 ms and the latter against quality flags.
Recheck both counts and maxima on series with every bin flagged good.
To isolate maximum-rate sensitivity, repeat both fits replacing only
above-full maxima by the full-bin maximum in A and P. Separately
replace all A and P maxima by full-bin maxima. Preserve the primary
peak-count comparison, original sample and all failures. List repeated
uses of affected measurements. No tuning on forecast outcomes.

## Lock the source check separately

The count of triples of consecutive rates with `left <= middle > right`,
including the leading partial bin, matched 533/533 on the 2005 tags and
567/567 on the 2017 tags. The opposite rule `left < middle >= right`
matched 197 and 183. Split extra counts into drops from the first
full-rate level and drops after a pause in a decline. Look for examples
with no rate increase at all. Displace within comparable rows by one
position cyclically in tag order, without skipping ties.

Before examining any other deployment, fix a separate check of this
measurement definition on **all remaining tags** in the same ZIP,
using only keys, times, rates and summary counts. Require exact agreement
on every unambiguous complete series with ≥3 full bins and both summaries,
or report the exceptions. This checks only the measurement formula.
The paired sample and all forecast choices remain restricted to the
seven planned tags. The other tags share processing and cannot replicate
a listener effect.

### Precision note before the final source check

The first outside-tag read encountered 99,579 rows with no measurements
after the 3,715 named buzzes. Ignore those rows. An initial pass rounding
start and width separately to milliseconds required a leading *partial*
bin and matched 1,924/1,924. The same coverage test at microseconds,
accepting full first bins, gave 1,921/1,921. Rounding two separate
quantities before adding can create an apparent gap of one time unit.
Use the CSV numbers directly with absolute tolerance 0.000001 s on edge
comparisons, require positive widths (allow a full first bin), reject a
bin assigned twice and show all exclusions. In particular, ltab row
30656 is in two audited intervals. This check does not change eligibility
on the seven paired tags.

## After the paired replay

[Scorer](https://github.com/Waland2/whales2human/commit/4d6a6bbff78c325a15f1e290188b7c9e085fec32).
All 294 training rows and 201/202 test rows remained. The slope changed
from −.00179 to −.01260, with 0.84% and 2.52% savings on the two dates
after recounting. The positive prediction failed. Dropping just the one
B with short P also reversed the small July 5 loss for the original
counts. Since changing P changes the baseline, isolate the cue by
replacing **A alone** on all 202 and on the common 201. Also replace
P alone on 201. Leave rates as published. Reflect the primary fitted
adjustment around its context forecast, before clipping, as in #119.
This checks the proposed sign on both dates without fitting a test
weight. Report the effect of removing each recipient and keeping only
the first eligible B per A. These post hoc checks cannot rescue the rule.

An intermediate float conversion counted a second overlap because
btab row 1253 ends 0.0000000000016 s beyond the next start in the
printed numbers. Applying the recorded tolerance at both search edges
restored the 1,960 outside-tag comparisons, all exact matches. The
29 ms overlap at 1250–1251 remains excluded.

The [report](../theories/failed/buzz-recount.md) gives the negative
decision, all alternatives and the [independent check](README.md#recounting-buzz-peaks).
