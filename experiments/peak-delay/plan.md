# Does a second peak distinguish a delayed cycle from a detection error?

28 December 2026 · @ormeilu with OpenAI Codex for design and checks · exploratory

Closest is [T-132](../../theories/failed/pitch-delay.md) on the same Dominica
dates below, where the longest allowed period could mimic a delay. A
quarter-period delay of the **pending** peak that persists to the next peak
should move both, while losing one detection or inserting a false peak
should usually leave one of those two timestamps inconsistent with delay.

[Movement guide](../../theories/current/listener-summary.md) ·
[T-408](../../theories/failed/pitch-phase.md) forecast a fitted wave,
[T-426](../../theories/current/stroke-pause.md) timed a crossing after the
end, [#427](../../theories/failed/second-sensor.md), [#1800](../../theories/failed/stroke-replay.md)
and [#2998](../recheck-stroke-period/README.md) questioned its physical
meaning. [#3382](../stroke-turnover/README.md) and [#4263](https://github.com/DenisSergeevitch/whales2human/pull/4263)
warn about posture. [#3797](../../theories/failed/pitch-clock.md),
[#3962](https://github.com/DenisSergeevitch/whales2human/pull/3962),
[#4008](https://github.com/DenisSergeevitch/whales2human/pull/4008) and
[#4225](https://github.com/DenisSergeevitch/whales2human/pull/4225) concern
wave fits or rotations. I've read preceding outcomes and coverage, checked
file headers and roles, not scored these extrema. This tests discrete
peak errors on measured backgrounds. No new sample or progress check.

## Inputs and split

Use only two development views free of listed posture drift with earlier
usable calls in #3797. All used for diagnosis, no training or reserved test.
[Manifest](../coda-in-progress/inputs.tsv) paths, byte counts and SHA-256,
including [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues CSV
7228c8e (Sharma et al., DSWP collection and annotation, identical
[Zenodo copy](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0)
and [S06](../../SOURCES.md#s06-depth-and-posture) prh10 MAT v2 (Jacobs
et al., CC BY 4.0). Use originals, publish aggregates only.

| Date | S01 REC prefix | S06 | Wear interval in seconds |
| --- | --- | --- | --- |
| 2014-04-29 | sw119a | sw14_119a | 697–33363 |
| 2015-03-26 | sw085a | sw15_085a | 0–34153 |

[Wear](../behaviour-labels/deployments.csv) by posture, uncertain edges.
Drop 30 s at both ends, require [t−35,t+21] within remainder, finite pitch
and pressure there (native samples). This excludes the first depth fault
and floating tails. No listed posture jumps, axis faults or rate exceptions
on these tags ([faults](../../tools/known-faults.csv)). No other views,
including 119b, S19A or other reannotations as extra encounters. Treat
each date as a whole even across REC suffixes. Social overlap possible.

Grant first S01 mark t = TsTo seconds and local Whale > 1 as an oracle
for a possible A at B's recorder (role convention from [T-37](../../theories/current/entry-motion.md)).
Keep all such rows, including overlaps. No second source verified,
no use of later gaps. Role 1, missing starts, echoes, masks and wrong
labels can confound this. No direct-path or clock calibration, no animal
order claim. Assume sample zero at 0, fs=10 Hz, zero offset and drift.
Also move the motion query ±0.5 s, and −20 s as a pre-call control,
keeping acoustic history at the original time. Published pitch in radians
to degrees, retrospective sensor processing may itself use later data.

## Freeze the rule

Peak at sample i if pitch is strictly above the five preceding and at
least as high as the five following samples, and at least 0.5° above the
minimum of the previous 15. Use only peaks with confirmation (i+5)/10
strictly before t for history. Last four peaks in [t−30,t), intervals each
3–8 s, each within 20% of their median P. Let L be the last peak.
Require phase (t−L)/P in [0.2,0.8] so at least 0.6 s remains and the next
ordinary peak isn't inside the half-second detector lag. Conditioning
on these times replaces a fitted frequency grid. A late confirmation
of a peak before t never counts as a new peak. Tally it separately.
For context take last pressure strictly before t, its change over 5 s
and number of all same-tag starts in [t−10,t) capped at 2.

First score **without selecting on calls** at every 10th whole second
from tag zero (10 s step). Compare the next two peaks at or after t,
through t+20 inclusive, with predictions L+kP, k=1,2. Residual r_k
is (observed−predicted)/P. First-only alarm if 1/8 ≤ r1 ≤ 3/8.
Primary two-peak alarm requires both residuals in this band, nearest
a quarter period rather than zero or half. A missing required peak
gives no alarm and stays in the denominator. The target is a persistent
shift in measured peaks. No peak list can distinguish an unobserved
peak from a physically skipped cycle with the same subsequent times.

On each eligible grid prefix keep all future peak lists, even empty.
Use unchanged, shift every future peak by +P/4, delete the first if any,
or insert one at L+1.25P (a false peak at exactly the target). Sort,
retain ties, truncate at t+20. Also shift by P/8 and repeat P/4 with
first deleted. Modify peak times after detection, not the waveform.
For both alarms report hits over all eligible prefixes in each scenario
and each date. Also give correct paired switches (off unchanged to on
at P/4). Require ≥80% such switches for two peaks with ≤10% alarms
in each unchanged, deleted and inserted panel on **each date**, at least
30 prefixes per date. This is a utility requirement for a large shift
(0.75–2 s), not power to exclude animal effects. Check perfect 5 s
cycles at half phase first. Independently recount from native samples.

## Exploratory field comparison

Even if calibration fails, report support and descriptive errors only.
For each eligible start, match one eligible grid point on the date
10–600 s away inclusive with no listed start in [grid−1,grid], same
capped history count, absolute differences at most 0.15 phase, 1 s P,
30 m depth, 5 m depth change. Minimize sum of these four absolute
differences divided by their respective bounds, then earlier grid time.
Allow reuse, no future screening. For shifts use shifted t for cue
motion and distance, keep the grid fixed. No listed start implies
nothing about actual silence. No learned terms.

Report flow from rows to eligible and matched, unique controls,
r1 median (observed only), missing first and second peaks, pending
confirmations, alarms and paired disagreements per date. Compare
the forecast L+P to L+1.25P by absolute r1 error capped at 1 (missing
costs both 1). Mean saving after calls minus the same saving at matched
controls should be positive, exceed the pre-call contrast, and remain
positive at both clock shifts per date with ≥10 pairs per placement,
plus pass calibration. Otherwise retire this measurement rule or call
support insufficient. Show a miss by CSV line. Dates separately give
the range after dropping either date. Two spent dates cannot exclude
a listener effect. Recount matches and decisions independently and
check history with all samples at and after t changed. Replay with
python3 -I experiments/peak-delay/score.py DATA, where DATA contains
the three files under manifest paths.
