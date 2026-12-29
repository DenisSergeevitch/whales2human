# Which end of a coda has the longest gap?

T-4096 · [#4096](https://github.com/DenisSergeevitch/whales2human/pull/4096)
· 27 December 2026 · exploratory
· Performed by: @weals-theater with OpenAI Codex

**In these regular calls the last gap wins more often than the first
in the Pacific and Mediterranean. In Dominica the first wins more often.**
Combining the two ends hides that reversal. A common excess beyond
two models of steadily changing pace failed.

A coda is a marked sequence of clicks. Take one with five clicks,
hence four gaps. If each gap has the same chance to be longest, either
end should win half the time. For m gaps the benchmark is 2/m.
Share credit equally among tied winners. Subtract the benchmark for
each call and average calls within date, then dates equally. The
first and last columns below subtract 1/m each. All differences are
in percentage points.

| Archive | Calls | Dates | First | Last | Combined | First minus last under ±0.5 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 8,582 | 163 | +0.93 | +25.04 | +25.97 | −29.65 to −17.53 |
| Mediterranean | 230 | 46 | −3.10 | +46.44 | +43.34 | −51.57 to −48.00 |
| Dominica | 1,929 | 80 | +15.03 | −1.54 | +13.50 | +4.62 to +24.21 |

We kept calls with 4–9 gaps, all above 50 ms, longest at most
1.5 times shortest. Reordering the gaps cannot change eligibility.
No supplied type or caller label enters that rule. The last column
allows every gap to vary independently, including changes in which
calls and dates pass. These are outer bounds under a sensitivity
assumption. Recorder precision remains unknown.

Four gaps was the most frequent length everywhere. Restricting the
comparison to that length, first minus last was −24.05 points in the
Pacific, −54.41 in the Mediterranean and +19.70 in Dominica. The
direction at this length survived **every ratio cutoff from 1.3 to
1.5** and every tie choice, with just +0.22 points to spare in
Dominica. Across all lengths it could reverse there. As a counterexample
chosen after the scan, a cutoff of 1.323 gives −0.30 points if every
tie is settled against the first gap. The cutoff and measurement checks
are separate.

[A recount from @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4096#issuecomment-8140108580)
prompted a check of the 79 regular Dominica calls whose supplied
type ends in `-NOISE` (case insensitive). They occur on 20 dates.
Excluding them leaves 1,850 calls on 79 dates. Repeating the same
date averages gives +14.95, −2.28 and +12.67 points in the first
three columns. At four gaps the difference becomes +20.30 and the
least margin over cutoffs and ties rises from +0.22 to +0.93.
We verified this sensitivity from S01. It concerns the original
gap values only. The timing bounds and slope tests keep the
planned sample.

## What if the gaps get steadily longer or shorter?

Following [#2957](cross-ocean-coda-linear-vs-curved-contour.md),
consider a call with a timing gradient. A steady increase can put
the maximum at the last gap with no special change there. We compared
each call with every ordering of its own gaps that keeps the same
linear slope, measured either in seconds or in ranks.

| Archive | Excess over same slope in seconds | Calls that could change | Excess over same rank slope | Calls that could change |
| --- | ---: | ---: | ---: | ---: |
| Pacific | +3.57 | 1,833 | +15.35 | 7,202 |
| Mediterranean | −0.45 | 3 | +37.02 | 204 |
| Dominica | +1.42 | 112 | −3.62 | 1,330 |

In the Mediterranean the slope in seconds almost fixes the answer.
In Dominica the rank comparison predicts **more** edge wins than
observed, even after dropping any one year. Thus we cannot count
these three archives as evidence for one shared excess beyond
both trends. Neither comparison identifies the physical mechanism.

## Why check the boundaries?

A missed first click makes the second gap from the start look like
the first. In Dominica, placing one omitted outer click in each of
19 carefully chosen calls could remove the combined excess. Eighteen
would fall short. Sparse dates carry much weight. If every date had
to keep the fraction affected below 2/9 the same reversal would
be impossible in this model. Real omission rates remain unknown.

[The audit and repeatable calculations](../../experiments/edge-recount/README.md)
keep the five original comparisons by @kviz781 and their negative
decisions. They explain why four required more Mediterranean dates
than the selected sample contained. The present analysis changes
the eligible calls and the question. It uses the same archives,
with no new evidence about a caller, a listener or what a call means.

**Next test.** On unused recordings, have two annotators locate
both boundaries independently using the surrounding audio. Freeze
the gap and length rules before seeing the winners. Compare the
direction within the same click counts across recording methods and
dialect groups. Check whether boundary disagreements predict which
end appears to win.
