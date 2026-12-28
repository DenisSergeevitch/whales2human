# Can details of a spectrum match the same coda on another tag?

@eugeneasib with OpenAI Codex · exploratory HEAR audit · 27 December 2026

[#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759)
found opposite changes of broad spectral balance in 13 of 39 pairs.
[#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608)
studied detail on a single tag. Here fine structure should recover more
cross-tag partners than broad balance at the same rate of accepting
a substitute when the linked partner is absent. Equal counts prevent
matching by length.

## Frozen support

Reproduce the primary 39 pairs of [@ormeilu's plan](https://github.com/ormeilu/whales2human/blob/c9ec791306/experiments/tilt-transfer/plan.md)
and [screen](https://github.com/ormeilu/whales2human/blob/c9ec791306/experiments/tilt-transfer/score.py)
through nominal posture with the acc repair. Use its ten verified inputs
and [S06 reader](../../tools/s06.md) at
`201be8534aa2094f9a4818a552efc3858b634100`. Preserve both focal views,
overlapping spans and the published 091 links. Stop on a mismatch.
[S182C](../../SOURCES.md#s182c-click-spectra) and
[S293P](../../SOURCES.md#s293p-paired-click-spectra) are one file.

Support checked before scoring. All 39 links occur in
[#3852](https://github.com/DenisSergeevitch/whales2human/pull/3852),
none flagged, one view per link removed by its full deletion. Retain
both views as one event. The 119, 090, 091 groups have 32, 1 and 6
events with 406 spectra in total. No new match scores inspected.
These reused recording dates share animals. No independent sources,
listener identities or real-time prediction.

## Matched choices

Within date compare each unordered pair of distinct events with equal
click count. Require on **each tag** corresponding gaps within 20 ms,
mean levels within 6 dB, starting depths within 10 m and initial
orientation frames within 30° by the parent trace formula. Use the
parent's mean over clicks of 10 log10 summed power in [1,10) kHz.
No onset-time or coda-type cutoff. The tighter posture comparison in
#3759 left only one date. Also repeat with 3 dB, 5 m and 15°. Compare
both directions of the event swap. For each query on tag a offer the
linked and rival calls on b, then remove the linked one. These are
retrospectively matched choices, with catalogue information in eligibility.

Use 10 log10 power in the 38 bins. Centre each click across frequency.
Within date and tag subtract the mean vector over all other events,
averaging clicks within event first and excluding both competing events.
Skip if no calibration event. For each corrected click take upper minus
lower mean split at 5 kHz as broad balance. For detail keep residuals
after least-squares regression across bins on intercept, frequency in
kHz and indicator for ≥5 kHz. Each method minimizes root mean square
difference across corresponding clicks and all its coordinates.

## Equal substitution rates

Pool directed choices equally within date. A correct retrieval requires
the linked distance to be smaller and accepted, half credit on ties.
For each method and date accept the smallest 10% of rival-only distances,
using the smallest observed cutoff reaching 10% and fractional
acceptance at that boundary for exactly 10%.
Apply this same distance rule to linked distances. Report unthresholded
results and repeat at 50%. Equal distances throughout give count-only
credit of 5% at the primary setting. This measures a retrospective
tradeoff, without calibrating any deployment threshold.

Report losses, distinct events, comparisons and scores by date.
Require two dates with at least two vertex-disjoint eligible comparisons
each. Average all supported dates equally. Detail at 10% must beat
balance and count alone overall and after omitting each date. Otherwise
unsupported or insufficient. Check distances and boundary fractions
independently. Changing beam, path, tag response and wrong links remain
possible. No field accuracy or progress claim.
