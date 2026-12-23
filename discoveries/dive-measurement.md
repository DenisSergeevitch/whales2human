# W02 · Could measurement error explain the five disagreements?

A second recorder puts the five-click opening in row **2552 at 511.19 ms**,
against **507.15 ms** on the caller's tag. Both exceed the 500 ms boundary.
The likely match would have been missed by requiring all four gaps to agree
within 2 ms. The last gap differs by 3.27 ms.

This [exploratory check](../experiments/w02-measurement-plan.md) keeps the
[45 W02 decisions](../experiments/dive-events.csv) fixed. We knew the five
disagreements and the individual margins before testing these two March 31 calls. No new
encounter enters the score. A second recorder can corroborate a timing
classification without identifying the caller or measuring sensor error.

On [March 2](#march-2-and-the-order-of-the-clicks), any four of the five
clicks in row 1197 already span more than 500 ms.

## Find the other opening without using its duration

Use [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues) row numbers
including the header. For each target on sw090b, leave it out before pairing
other openings with sw090a. Follow the [paired descent](../theories/current/paired-descent.md)
timing check. Each of four gaps must agree to under 2 ms. Keep one-to-one
pairs in the unique most populated one-second offset bin with at least five
matches. Take the median offset of the three closest pairs within 120 s.

Project the target start onto sw090a. Require exactly one annotated start
within 100 ms, counting short calls too, then require at least five clicks.
Only now compare the target gaps. Both matches are provisional. This is a
retrospective check and uses neighbors that can come after the target.

| Target on b | Local pairs | Three reference pairs, a/b | Offset b − a (s) | Unique a row | Start residual (ms) | Span b → a (ms) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2472 | 11 | 2185/2473, 2186/2474, 2187/2475 | −1449.7137 | 2184 | +0.3 | 191.9750 → 191.8024 |
| 2552 | 9 | 2265/2553, 2266/2554, 2263/2551 | −1449.6632 | 2264 | −0.3 | 507.1500 → 511.1917 |

For 2552 the four differences (a minus b) are +0.7917, −0.0083, −0.0084
and +3.2667 ms. Their sum is **+4.0417 ms**. Substituting either or both
second spans at the original b onset and checking depth and return again
leaves both forecasts unchanged. Clock behavior, travel paths, annotation
choices and a wrong match could contribute to the differences. The other
wearer's motion never replaces the caller's.

The onset, click count and four gaps on b also agree with
[Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment) rows 2438 and
2517 and [Gero and DSWP, S81A](../SOURCES.md#s81a-april-annotations) rows
2450 and 2529. These are related annotations. Agreement across copies cannot
bound errors shared by the original marks.

## Move the pressure clock

[Jacobs et al., S06](../SOURCES.md#s06-depth-and-posture) provide processed
10 Hz pressure. Reproduce [W02](dive.md) with the trailing five-sample
median. Move both endpoints of the speed estimate, the fifth click and the
entire return window together on all three sw090b trips. No eligibility,
speed classification or outcome changes at any of 21 integer shifts from
−10 to +10 samples. These are stress tests. Their frequency gives no
probability of a timing error.

| Row | −0.1 s | Original speed | +0.1 s | Range on ±1 s grid (m/s) |
| --- | ---: | ---: | ---: | ---: |
| 2398 | 0.92761 | 0.92946 | 0.92720 | 0.90641–0.94558 |
| 2472 | 0.86093 | 0.85988 | 0.86141 | 0.82515–0.88754 |
| 2552 | 1.21205 | 1.21791 | 1.21957 | 1.18302–1.23469 |

Both targets stayed away for at least 20 minutes. For each of the 12,000
possible return starts before the deadline, take the deepest filtered
sample in the next 50 samples including that start. Even the smallest
such maximum exceeds 10 m by 42.88 m (2472) and 195.52 m (2552).
At fixed timing, a uniform downward correction of the depth readings
would first lose eligibility at click five, after 38.31 and 189.00 m.

## What would change the score?

The speed boundary is 4.5 m of descent between six and one seconds before
the first click. Constant additive depth bias cancels. If each pressure
sample can be wrong by at most ε, each median can move by at most ε,
and their difference by at most 2ε. Shifting both five-sample windows
in opposite directions attains this bound. The replay checks both sides
of it. A common shift of all click times cancels from the opening span.

| Row | To switch speed | To switch sound |
| --- | --- | --- |
| 2472 | Increase the 4.299391 m difference to at least 4.5 m (about +20.06 cm, or 10.03 cm each in opposition) | Lengthen by at least 308.025 ms |
| 2552 | Reduce the 6.089547 m difference to below 4.5 m (about 79.48 cm each in opposition) | Shorten by **more than 7.15 ms**, or more than 3.575 ms per endpoint in opposition |

Exactly 500 ms still predicts a short trip. If each printed gap was rounded
to the nearest last displayed digit, the summed rounding bounds are 0.00020
and 0.00515 ms. Both onsets have a half-unit of 0.05 ms. Even together these
cannot reach the nearest pressure index boundary (5.475 ms across these two
calls). Printed precision does not measure physical accuracy.

| Scenario on the same 45 trips | Speed correct | Sound correct | Speed − sound, pooled (pp) | Equal weight per date (pp) |
| --- | ---: | ---: | ---: | ---: |
| Original, second spans or clock grid | 43 | 42 | +2.22 | +1.59 |
| Only 2472 speed switches | 44 | 42 | +4.44 | +2.78 |
| Only 2472 sound switches | 43 | 41 | +4.44 | +2.78 |
| Only 2552 speed switches | 42 | 42 | 0 | +0.40 |
| Only 2552 sound switches | 43 | 43 | 0 | +0.40 |
| Both original misses corrected | 44 | 43 | +2.22 | +1.59 |

The last five rows are counterfactuals. We have no deployment-specific
bound on pressure error, synchronization or the underlying click marks
in these files. Both candidate second views preserve the original classifications.
A calibrated pressure trace and blind, direct-path marking of synchronized
audio could test whether either original call was actually mismeasured.

## March 2 and the order of the clicks

**For row 1197, no single timestamp edit can make the opening fast
while keeping the same five clicks in order.** The fourth click already
arrives 597.3500 ms after the first. Moving the fifth earlier cannot get
below 500 ms. Moving the first later cannot do it either. The second to
fifth span alone is 538.7500 ms. Moving an interior mark leaves the
endpoints unchanged.

Even replacing one mark with a different click cannot produce a fast
opening if the other four stay in the first five. Of the five ways to
keep four marks, the shortest span is **538.7500 ms**. Dropping a mark
without replacement leaves only four clicks and loses eligibility.
The first-click and four-mark bounds follow from the observed order.
We added them after the planned fifth-click check.

This is a follow-up on the same 45 decisions. The [March 2 plan](../experiments/w02-measurement-plan.md#march-2-extension-after-the-march-31-analysis)
was recorded after the March 31 comparison. Only sw061b has March 2
click rows in the three tables checked. There is no independent second-tag
span for these examples. Do not count the three annotation tables as three
encounters.

### Pressure and return

None of the nine sw061b decisions lost eligibility or changed at any of
the 21 common clock shifts. Across the full sample, speed still scores
43/45 against 42/45 for sound. The columns below give speed in m/s and
the first sustained return after click five under the original alignment.

| S01 row | −0.1 s | Original | +0.1 s | Range on ±1 s grid | Return (min:sec) | Correct |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 232 | 0.68639 | 0.68155 | 0.66774 | 0.61645–0.76040 | 48:15.1 | Sound |
| 514 | 0.40611 | 0.39977 | 0.40106 | 0.39881–0.41503 | 13:25.6 | Speed |
| 1197 | 0.98182 | 0.98069 | 0.97491 | 0.96911–0.99604 | 44:10.8 | Speed |

The five-second depth difference would have to rise from 3.407761 m
(232) or 1.998838 m (514) to at least 4.5 m, or fall from 4.903465 m
(1197) to **below** 4.5 m. In the last case that would take opposing
errors of just over 20.17 cm per filtered endpoint if split evenly.
A common depth offset cancels. The minimum five-second peak minus 10 m
was +14.31, −10.31 and +92.27 m respectively at the original alignment.
The negative value reflects a shallow visit in the processed pressure data.
The files give no calibration bound for these particular readings.

### Annotation checks

| S01 | First to fifth (ms) | Change needed to switch | S19A / S81A rows | Can moving only click five do it? |
| --- | ---: | --- | --- | --- |
| 232 | 144.8000 | Lengthen by at least 355.2000 ms | 229 / 230 | No. Click six is at 188.2833 ms and even click eleven is at 443.2333 ms. |
| 514 | 420.3084 | Lengthen by at least 79.6916 ms | 508 / 509 | Yes. Click five is last. |
| 1197 | 723.0583 | Shorten by more than 223.0583 ms | 1184 / 1179 | No. Click four already exceeds 500 ms. |

Both related exports give the same onset, count and first four gaps.
For 514 and 1197, exact recording names miss both copies. The exports
shorten sw061b003 to sw061b00. Each start matches uniquely in both directions
on this tag within 1 ms, without inspecting the intervals. See the
[earlier recording correction](../theories/failed/local-turn.md).
The largest opening rounding bound is 0.0506 ms. Including onset rounding
still leaves the pressure indices unchanged.

The [overlap with row 1198](../theories/current/offset.md) matters for
source assignment. Five other marked clicks fall inside 1197's opening.
The nearest is 30.1191 ms from an opening mark. None of the three cases
has a competing mark within 2 ms. We cannot rule out a missing click or
a wrong assignment. Neither follows from an overlap alone. The
[full overlap check](dive-overlap.md) tests every five-versus-five
assignment and looks for the joint pattern in public recordings.

### Conditional changes on the same 45 trips

Move the fifth click alone when possible. Otherwise scale the first four
gaps together, keeping the onset and all later gaps fixed. This moves
the later clicks too in 232. Check eligibility and return again. Use 500 ms
to switch to slow and 499.999 ms to switch to fast. These examples are
arithmetic sensitivity checks, with no evidence that such errors occurred.

| Conditional change | Speed | Sound | Speed − sound, pooled (pp) | Equal dates (pp) |
| --- | ---: | ---: | ---: | ---: |
| Only 232 speed switches | 44 | 42 | +4.44 | +3.17 |
| Only 232 sound switches | 43 | 41 | +4.44 | +3.17 |
| Either 514 or 1197 speed switches, separately | 42 | 42 | 0 | 0 |
| Either 514 or 1197 sound switches, separately | 43 | 43 | 0 | 0 |
| Both March 2 sound misses corrected | 43 | 44 | −2.22 | −1.59 |
| All three March 2 misses corrected | 44 | 44 | 0 | 0 |

Correcting both sound misses on sw061b003 requires opposite changes in
span. A common clock offset leaves both spans unchanged.

[Run the check](../experiments/README.md#w02-measurement-check) ·
[Original finding](dive.md) · [PR #918](https://github.com/DenisSergeevitch/whales2human/pull/918)
