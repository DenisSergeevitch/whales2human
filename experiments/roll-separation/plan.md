# Can the movement after overlapping codas be assigned to individual calls?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question before scoring

[TeaOwl's #3625](../roll-context/README.md) found another annotation in 115
of 118 posture spans on the same six dates. Excluding earlier neighbours
alone erased all pairs. Would *keeping* the whole sequence and subtracting
every neighbour's contribution instead rescue the comparison, even if we
knew the exact prior movement, activity, depth, swimming speed and common
background? Try to build two allocations to the same calls that predict
**exactly the same complete movement trace** but opposite type contrasts.

Exploratory design audit. I know the [T-2251 lead](../../theories/current/date-weights.md),
the prior contrast [#2997](../recheck-belly-projection/README.md), the
matching limits [#3721](https://github.com/DenisSergeevitch/whales2human/pull/3721)
and [#3767](https://github.com/DenisSergeevitch/whales2human/pull/3767),
and the failed [transfer](../../theories/failed/same-call.md). They ask
about measured posture or a prediction. Here observations are only the
**schedule**. A planted trace tests which attributions could possibly be
distinguished. No fit to an animal, test of absence, or progress claim.
I have worked out the cancellation argument before counting.

## Fixed panel

Use the local [S19A](../../SOURCES.md#s19a-retagged-deployment) table
(Assayag, Gero, Paradise and Diamant, DSWP fieldwork, aab40e2, link only),
verified against [#1079](../same-call/inputs.sha256). Rebuild the
[six-date subset](../roll-context/plan.md) with
[#2997's rules](../recheck-belly-projection/plan.md) below, taking its
reported complete coverage of retained angles as given. No sensor values
are required. If all six [S06](../../SOURCES.md#s06-depth-and-posture) v2
MAT files of Jacobs et al. are available at the same hashes, separately
verify coverage, counts and the two published roll contrasts to 0.0001.
Do not select or weight by angles. Use earlier
[attachment limits](../behaviour-labels/deployments.csv) in seconds.

| Date | S19A | S06 prh10 | On inclusive to off exclusive |
| --- | --- | --- | --- |
| 2014-04-16 | sw106a | sw14_106a | 9925–30598 |
| 2015-03-02 | sw061b | sw15_061b | 0–26738 |
| 2015-03-19 | sw078a | sw15_078a | 0–35538 |
| 2015-03-26 | sw085a | sw15_085a | 0–34153 |
| 2015-03-31 | sw090b | sw15_090b | 0–32423 |
| 2015-04-10 | sw100b | sw15_100b | 0–33917 |

All six dates spent, one tag per date. Keep simultaneous views,
overlapping S01 annotations and other reuses with each date. No training
or reserved data. [FORK](../../theories/current/lead-placebo.md) accounts
for 078a, 085a and 090b. Group those in one deletion as well.

Read every finite nonnegative TsTo as start s. For integer nClicks from
2 to 41 with all first nClicks−1 intervals positive finite, end e is
s plus their sum in seconds. Otherwise use positive finite Duration or
zero length, only as a neighbour. Trim guy_coda_type. Anchors need valid
five clicks, type neither empty nor unknown, na, nan or unclassified
(case insensitive), Focal 0, integer Whale ≥2, integer Bout ≥0. Exclude
any other span touching [s−.01,e+.01] on the same tag by dropping the
anchor. At 10 Hz from zero let q=ceil(10(s−.2)), r=ceil(10(e+.2)),
b=q−50, a=2b−r. Require samples a to r+49 inside attachment. Compare
1+1+3 with every other remaining type within Tag, Bout, Whale only.
Keep cells with both arms. Stop if not 2,452 timed rows, 84 targets
and 34 controls in 20 cells over six dates. Within a date weight cells
by the smaller arm count normalized to sum to one, within each arm divide
equally and give controls negative sign. Denote these signed weights c.
Other rows have c=0 but can contribute movement. Average dates equally.

Review [known faults](../../tools/known-faults.md). No TagOnTime,
cross-tag joins, pressure, compass, IPI or inferred silence. Multiple
credits, shared clicks or echoes among neighbours remain possible.
Local role numbers restart, attachment is estimated and the posture of
061b and 090b is suspect. Omit both in a sensitivity check. The last
mark on this recorder proxies arrival by another animal at the tag.
Neither a sender nor an ear arrival, hearing or a direct path is verified.
The .2 s guard is inherited, not an error bound. Screens are retrospective.

## Two possible allocations

Use the belly-down **projection**, in fractions of gravity as in T-2251,
not #2997's decomposition. Assume known background and additive deviations.
For every listed row allow a separate signed contribution supported only
in [e+.2,e+5.2) seconds. Equal background in both worlds, zero for the
plant. The contrast is the date average of the sum of c times each row's
own five-second mean contribution. No conditioning on later movement.

Primary: find the largest positive contrast compatible with a zero summed
trace at **every instant**, each contribution at most .024 in absolute
value (scale of the published lead). Negating all contributions gives the
opposite allocation. Split at all interval endpoints on each tag. For every
piece with n active rows put +.024 on the floor(n/2) highest c, −.024
on as many lowest, zero in the middle. Break ties by CSV line. Multiply
the weighted sum by duration / 5 and add. Prove sharpness by subtracting
the median active weight. This also bounds half the difference between
allocations for *any* common summed trace under the same cap. Give the
cap needed to hide +.012 versus −.012 ([#2997](../recheck-belly-projection/plan.md)
resolution) and the date range. Require a half-width ≥.012 pooled, on
at least four dates, under every date deletion, without FORK and without
061b and 090b. Failure rejects that much ambiguity under this envelope,
not a biological response. Uncertainty is conditional on this schedule.

Try to break the construction. (1) Shrink every interval by .05 s per
end, allowing this much timing error per row. On each remaining piece
multiply the cancelling allocation by min(1, distance to nearest piece
edge / .25 s). Integrate the trapezoid or triangle exactly, still divide
by five. This is a continuous witness with bounded slope, only a lower
bound. Apply the same gates separately. A common clock translation does
not change the primary result. (2) Allow contributions only from the
118 anchors, then only from anchors in the same cell, scoring cells in
isolation with their original weights. (3) Repeat primary with each
contribution restricted to five constant one-second bins, to one flat
five-second bin, and to 50 bins of .1 s on the 10 Hz clock, all beginning
at sample r. Group bins with identical starts. Prove that finite sums of
shifted boxes of the same width can vanish only with zero group totals.
Compute exact limits as above using width / 50 in samples. Do not use
failure in these smaller classes to infer attribution in a larger class.

Run python -I experiments/roll-separation/audit.py S19A.csv. Print
exclusions, dates, pooled and deletion scores. Check isolated pulses,
coincident equal and opposite weights, cancellations on every interval,
and a nonzero trace made by adding the same background. Verify weights
and sharpness independently by rebuilding the cells and pairing opposite
ends of sorted weights, plus small direct enumeration. Report any
discrepancy. A decisive next test needs verified sources, an independently
bounded response shape or isolated events and fresh dates.
