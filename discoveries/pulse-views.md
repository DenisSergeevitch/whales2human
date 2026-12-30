# Two tags agree on the clicks and disagree on the pulses

A sperm whale's click can contain several pulses. We asked whether a change
in the time between the first two pulses **inside** a click helps predict
another whale's [next turn](../theories/failed/pulse-turn-5s.md).
The forecast failed. Checking its input exposed a separate problem.

**Two tags apparently recorded the same two calls. One measured no change
in pulse spacing. The other measured a change of 1.37 milliseconds.**
Treating the change measured at one recorder as a property shared by all
listeners would give conflicting answers in this example.

Could the local measurement still matter to each wearer? On 29 matched
comparisons it cut error in the [predicted difference between their turns](../theories/failed/pulse-turn-5s.md#two-wearers-and-the-same-calls)
by just 0.42%. It cut error by 3.78% for turns that **preceded** the
call. We also found [competing peaks](#two-possible-delays-in-one-click)
in separate synchronized audio. The cause of the original discrepancy
remains open.

## A pair you can check by hand

On 29 April 2014 off Dominica, the two call starts were **5.0663 seconds
apart on each tag**. Compare these rows in the [Assayag et al. table](../SOURCES.md#s19a-retagged-deployment),
counting the header as row 1. For each call take the median of the first
three inter-pulse intervals (IPI1–3), then subtract the earlier median.

| Recorder | Earlier → later row | Change in median pulse spacing | Using all five clicks |
| --- | --- | ---: | ---: |
| sw119a | 3554 → 3555 | 0.000 ms | 0.000 ms |
| sw119b | 3648 → 3649 | +1.367 ms | +1.342 ms |

The four gaps **between** clicks provide a separate way to match the calls.
Across all eight gaps, the largest difference between recorders is just
0.0167 ms. Fourteen other unique matches nearby support the clock offset.
[Sharma et al.](../SOURCES.md#s01-dominica-dialogues) list the same starts
and local roles in rows 3460–3461 and 3554–3555 of their dialogue CSV.
The two tables share observations. Neither tag assigned either call to
its wearer. Only sw119a entered the original forecast. A later paired
check used both wearers.

Could a difference in clock rate stretch one measurement? For the earlier
call, dividing each gap on B by its counterpart on A gives ratios between
0.999953 and 1.000146. The pulse median ratio is **0.543767**. A uniform
time scaling of that call cannot account for both. Which pulse was
identified, reflections, recording angle, transcription and an incorrect
match remain possible explanations. Neither table alone resolves them.

A later [audit against tag audio](../theories/current/audio-ipi.md)
([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)) read
other whales' codas blind on sw061b (2 March 2015). About 22.5 % of their
S19A pulse intervals were wrong, almost all too low, and about a quarter
of those errors (5.6 % of all those views) were readings at half the true
interval. The sw119b value here has that shape (0.533–0.556 of sw119a
click by click, 0.544 for the coda; inside the audit's half band,
0.44–0.56) and lies in the low range, at or below 2.72 ms, where all of
the audit's too-low errors sit. That makes a half-interval reading on
sw119b the most likely explanation. No audio exists for 29 April 2014
to confirm it, and neither row is the wearer's own view.

[Replaying the audit](../experiments/pulse-repair/README.md) clarifies
the 5.6 %. Of 99 paired views labelled as other whales, 29 had large
disagreements. A reader using the first channel decided 26 of these
cases and found five halves. Weighting 5/26 by 29/99 gives 5.63 %.
This assumes the decisions
represent the unresolved cases and treats agreements as correct.
With the proposed row repairs, the same five decisions give 6.09 %
by extrapolation. Three new large disagreements still need readings.
The first channel also supplied the plots used to judge the intervals.
The true pulse spacing in the disputed 2014 pair remains unknown.

## How often did that matter?

We linked calls without using pulse spacing, role or movement. A change
means an absolute median difference of at least 0.20 ms, the screen in
[#60](https://github.com/DenisSergeevitch/whales2human/pull/60). Our
turn forecast used the continuous difference. The table counts pairs of
successive matched calls, with the tags ordered alphabetically.

| Sample | Pairs | Neither tag | First only | Second only | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| All qualifying pairs | 183 | 151 | 12 | 10 | 10 |
| Both tags mark both calls as coming from other whales | 68 | 55 | 4 | 9 | 0 |
| Pairs used in the forecast on the first tag | 43 | 39 | 1 | 3 | 0 |

The last two rows are overlapping checks. Of 68 pairs marked as incoming
on both tags, **13 crossed the threshold on one recorder and none on both**.
Seven disagreed even with one measurement ≤0.15 and the other ≥0.25 ms.
Tightening the click match from 2 to 1 ms gave 11 single-tag changes
and zero shared changes in 67 such pairs. A stricter rule can create new
unique matches and change which linked calls are adjacent.

A small number of changes limits this comparison. Shared changes would
be rare even under independence. Of those 68 pairs, 57 came from 31 March
2015 (seven disagreements), ten from 29 April 2014 (six) and one from
19 March 2015 (zero). Dropping the largest date leaves six disagreements
in 11 pairs. Adjacent pairs can reuse calls. These counts do not establish
a general rate or a tendency for whales to receive opposite signals.

## How we tried to break the match

- On each multi-tag [development date](../experiments/README.md#which-recordings-count),
  match four positive opening gaps to within 2 ms each. Require a unique
  partner in both directions per tag pair. This gave 263 links. Reversing
  the four gaps on one tag gave zero. That decoy does not rule out matching
  repeated rhythms or shared annotation decisions.
- Order links by the first tag. Require adjacent links in the same order
  and recording segment on each tag, at most 15 s apart, with separations
  agreeing to 20 ms. All 226 candidates had another link within 120 s
  supporting the first offset to 0.10 s. The pulse quality screen from
  the forecast excluded 43. The three contributing dates supplied 54,
  3 and 126 pairs in chronological order.
- In 41 of 183 pairs at least one call carried role 1 on both tags.
  See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21).
  We assign no caller identity from those labels. Signed pulse changes
  had the same direction in 113 pairs, opposite directions in 41 and
  at least one zero in 29. The largest absolute discrepancy was 1.967 ms
  (3550 → 3551 against 3644 → 3645). We chose the example above after
  matching because the click timing agreed closely and it entered the forecast.

## Two possible delays in one click

We could not identify these particular calls in [Paradise et al.'s
clips](../SOURCES.md#s07-wham-clips). We then asked a narrower question
on a separate [Jacobs et al. recording](../SOURCES.md#s06-depth-and-posture)
from 13 April 2018. If a computer picks the strongest repeating interval
in a click, can two microphones favor different intervals even when both
intervals are present at each microphone?

Yes, for this estimator. Here is the first example that survived a longer
window in the reserved audio. In file 013, start at zero-based samples
598655, 595264 and 602915 on channels 3, 4 and 5 respectively. The leading
waveform on channel 3 matched the others with absolute correlations of
0.974 and 0.930. A separate calculation measured how strongly each
waveform resembled a delayed copy of itself. Larger values win.

| Microphone | Shorter delay, ms | Strength | Longer delay, ms | Strength |
| --- | ---: | ---: | ---: | ---: |
| 3 | 2.896 | **0.13868** | 3.226 | 0.11413 |
| 4 | 2.858 | 0.14153 | 3.222 | **0.15198** |

Microphone 5 favored 2.899 ms. The first two winners remained different
when the window ended 10 ms after the leading peak instead of 8 ms.

We [fixed the comparison](../experiments/pulse-audio-plan.md#lock-before-files-011030)
on the first ten minutes. In the remaining 19 minutes 48 seconds,
1,110 clicks in six-click groups had strong peaks on both microphones.
In 278 their winners differed by at least 0.30 ms. In **31 of those 278**
each had a second peak near the other's winner, at least 80% as strong
as its own winner. **25** persisted in the longer window across eight
files. Moving the target delays by half a millisecond gave 0/107 and
0/226. Pairing neighboring clicks instead gave at most 1.73% under
[five further comparisons](../experiments/README.md#pulse-lag-in-synchronized-audio).

Does this explain changes between groups of clicks? **Inconclusive.**
Only 12 of 300 groups passed the stability screen on both microphones.
None changed by 0.20 ms on either. One disagreement appeared only in the
longer window. For its fourth click, two peaks less than 0.0006 apart in
strength traded places. Such a close choice can change which groups pass.

This was one deployment, also used for the [direct-path check](../theories/failed/vertical-order.md).
Even a strong waveform match can include echoes or other sources.
We cannot classify these trains as social calls, recover the true interval
inside the whale's head or reconstruct how the earlier pulses were marked.
The example shows how picking one peak can discard a shared alternative.

## Could a reflection change the measured gap?

In a separate [Norway array](../SOURCES.md#s09-whalesonic), the first
arrival gave a way to predict when an inverted copy might reach four
microphones. On the one qualifying date the prediction matched all four
in 41.8% of trials vs 10.7% with unchanged spacing and 28.3% with
shuffled windows. We needed three dates. The [test was inconclusive](../experiments/pulse-path.md).

The strongest warning came from checking the time resolution. On December 1
all three lower sensors showed exactly the expected 50 µs increase.
[Allowing peaks between recorded samples](../experiments/pulse-path.md#can-one-gap-fit-all-four-sensors)
also let a common gap fit above the cutoff. In four exploratory examples
on earlier recordings the common gap still fell short. These differences
were small and the sources unassigned. They cannot establish that an echo
caused the earlier disagreement off Dominica.

The next decisive check is to mark pulses blind on synchronized waveforms
of these same calls, distinguish direct arrivals from echoes and localize
the caller independently. Receiver-specific measurements could still matter
to a listener. The two-tag check limits what we can infer about the source.

[Matching plan](../experiments/pulse-turn-5s-plan.md#independent-measurement-challenge-before-linking-views) ·
[Replay and row locators](../experiments/README.md#pulse-spacing-and-turns) ·
[Five-second forecast](../theories/failed/pulse-turn-5s.md)
