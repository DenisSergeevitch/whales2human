# Can a quiet tag at the surface still record another dive?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
[W02](../discoveries/dive.md) flags possible release on nine tags.
[@Waland2's #509](https://github.com/DenisSergeevitch/whales2human/pull/509)
reports seven decisions on sw15_061c at 22,560 through 22,920 seconds.
All follow its last depth over 30 m. I know its published pressure,
pitch and unwrapped heading summaries, the pressure screen dropping
17 decisions and the original score reversal. Their analysis already
says a still whale could fail. Here test this risk against subsequent
recorded dives and compare a motion measure across many ascents.
These are previously used observations, including April. No training.

## Contrast

Nearly flat pressure could arise on a floating instrument or on a
surfacing animal. Discarding every such window as evidence of release
requires no counterexample with a subsequent sustained dive. One
qualifying crossing disproves that use. A second prediction is that
a freely rising tag has steadier acceleration in device coordinates
than during preceding ascents followed by more dives. Test whether
this ranks suspected release segments better than shallow pressure
range alone. W02 flags are proxies, not verified attachment labels.

Use [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture),
[14 file pins](last-ascent.sha256), native 10 Hz. B is a potential
recipient recorder. No sound, caller, clock offset or other device
enters this sensor check. It deliberately omits A's coverage and
click requirements. It cannot rescore #509 or show a response.

## Earlier observations

For each tag use whole minutes from 600 s. End at the earlier of
whole file seconds or W02's release flag, less 30 s, exclusive.
Require coverage through 190 s after issue within that cut. Follow
[#509's recipient criteria](https://github.com/Waland2/whales2human/blob/ec87e784771ac92645f314f6af04aee2b113fd36/experiments/shallow-search/score.py#L117-L157).
At index j all 301 depths from j−300 through j must be ≤10 m. At
both j and j−250 the last ten samples must average pitch ≥−5 degrees
and median depth must have increased by less than 1 m from the ten
samples ending 50 ticks earlier. Use published pitch in radians
converted to degrees. Require finite windows. Flat means a depth
range ≤0.25 m in those 301 samples.

Record the first index in j+1 through j+1800 with depth ≥30 m followed
by 100 consecutive samples >20 m. Count departures per tag by unique
crossing, not minutes. Use the **first eligible warning of each crossing**
as primary, also show any flat warning for the crossing, totals and
every counterexample. Require at least ten distinct crossings on three
dates to interpret zero counterexamples, otherwise inconclusive.
Repeat with a deeper witness (≥100 m within 600 s followed by 100
samples >20 m, require full 610 s of follow-up). The later observations
only supply the outcome. Absence of a crossing cannot establish release.

## Same-tag control on previous ascents

At each eligible minute take the most recent earlier sample i with
depth >30 m. Require 300 s of finite triaxial A ending there. Key
episodes by (tag, i), keeping the first eligible minute only. Compare
the terminal episode of each W02 tag (i is its full-record last
sample >30 m and i−3000 is at or after the flag) against that tag's
earlier episodes with a subsequent qualifying 30 m crossing before
the cut. For these controls select the first **crossing-positive**
minute for each i. To find a terminal minute use the uncut file,
same shallow test and minute grid but no need for future coverage.
A missing eligible minute or missing controls means abstain. Hold out
all of 061c from summarizing W02, then repeat on its published seven
minutes as one episode versus its own earlier crossing-positive controls.
Only this latter contrast uses a suspected release without a W02 flag.

Score the square root of the sum of population variances across
the three raw A axes over i−3000 through i. Lower suggests steadier
orientation or motion. Compare the continuous 30 s pressure range
(lower) and the original pitch SD in degrees over the same 300 s
(lower). For each cue score the fraction of controls strictly higher
than the suspected terminal episode, ties half. Average tags within
date, dates equally. Require ≥3 W02 dates and ≥5 tags with both
windows. Require A ≥0.90 and strictly above pressure overall and
after each date deletion. Also require A ≥0.90 and above pressure on
061c with at least three controls. A contrary supported result fails.
Insufficient support alone leaves the comparison open. Report pitch
as a further benchmark and repeat with only the last 60 s of A.
No fitted thresholds, population p-values or release-time inference.
A contributes to tag attitude estimates and shares the instrument.

Replay with Python 3.12+, NumPy and SciPy from the repository root.
Run `python3 -I experiments/last_ascent.py DATA` with original files
under DATA/S06. Independently recount key observations and check
the effect of omitting each recording date.

## Which of #509's actual minutes does the screen remove?

[T-531](https://github.com/DenisSergeevitch/whales2human/pull/531).
[First plan](https://github.com/weals-theater/whales2human/blob/65088d2021d4c943f90b0722ef46da8af4bd8196/experiments/last-ascent-plan.md).
After 26/89 first warnings in the B-only check were flat, ask whether
this also happens on the actual grid in #509. The first 061c decision
at 22,560 s has range 3.294 m in its preceding 30 s even though the
interval **between** the seven issues is flat. Only three flagged
tags supply a terminal comparison. Keep those limits.

Rebuild the [published eligibility](https://github.com/Waland2/whales2human/blob/ec87e784771ac92645f314f6af04aee2b113fd36/experiments/shallow-search/plan.md)
on 119ab, 061bc, 078ac and 090ab, then separately 091ab at the original
offset. No model fitting or reforecast. Use both directions and offsets
as published. Add [Marques's supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
clall.txt (SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2,
DATA/S429C/clall.txt). Read time and deployment only. Check 68 windows
and 17 flat in development, 66 windows in April. Stop on a mismatch.

Report which of the flat windows precede a qualifying crossing within
180 s, how many distinct crossings lose a warning and how many lose
**all** their warnings. Conservatively count repeated predictions for
a given tag and crossing once. Also report how many flat windows have
a later qualifying 30 m crossing anywhere in the usable trace, and
which of the seven 061c minutes escape exclusion. A single lost positive
is sufficient for a counterexample on this narrower sample. Absence of
later dives cannot verify release. The aggregate coverage results,
#509's outcomes and current B-only results are already known. All are
retrospective diagnostics. Do not reselect a depth or time threshold.

## Transfer a screen across dates, after the coverage replay

Exploratory extension, 21 December. The original comparison remains
inconclusive. Three of nine W02 tags supplied terminal minutes under
the shared shallow and motion filter, and all three measures tied.
I know those ranks, the six earlier controls on 061c, its published
terminal values and the coverage losses above. There is no independent
release label. Do unusually steady accelerations distinguish the
flagged terminal ascents across instruments better than steady
vertical speed or pitch? The competing explanation is that pressure
alone already separates a smooth rise from an animal's earlier
ascents. This changes the unit and removes the surface motion screen.
It cannot revise the first test, diagnose detachment or score a reply.

Use the same 14 S06 files. No caller or sound. On the potential
recipient recorder start a cycle at the first sample at least 100 m
deep, then find the first sample at or above the 10 m surface band
(depth ≤10 m). Start over only at the next ≥100 m sample. Anchor
each completed ascent at the last sample deeper than 30 m before that
surface entry. Use the preceding 300 s through that anchor inclusive.
Exclude missing, nonfinite or incomplete windows, windows starting
before the cycle, and cycles without surface entry. Controls must
reach 100 m again after surface entry with the next 100 samples
all deeper than 20 m, through that follow-up before the original
cut (file end or W02 flag, less 30 s). Use the first 100 m crossing
after entry for this check. Take the ascent containing the full-file
last sample deeper than 30 m as terminal only for a W02 tag with
its window wholly after the flag. Apply the same terminal definition
without a flag to disputed 061c separately. All comparisons are
retrospective at surface entry. Later depth defines labels only.

For each measure flag values ≤ the largest W02 terminal value on
all other dates, with at least three other dates, excluding 061c
from training throughout. Measures, lower meaning steadier, are
the original triaxial acceleration spread, SD of pitch in degrees,
and SD of the 30 successive nonoverlapping 10 s depth differences
divided by 10 s. Use population SDs. Report all cross-date flags,
the held-out 061c decision and control losses including unflagged
tags. Never classify an unflagged file ending as a known negative.

Primary score is fraction of W02 terminals flagged minus fraction
of controls lost, averaging tags within dates then dates equally
for each component. Require at least five terminal tags on four
dates and 20 controls on four dates, else inconclusive. Acceleration
must reach 0.80, exceed both alternatives by ≥0.05, beat both when
omitting each scoring date in turn (keep the fitted cutoffs), and
flag 061c. Otherwise retire this advantage if supported. Include
the never-flag score of zero. As a robustness check rerun all
measures with 60 s of history on the same eligible cycles. Do not
select by the outcome. The thresholds use proxy labels that could
themselves depend on depth or motion. Require independent attachment
logs before interpreting any separation as biological.

## Try to break the zero control-loss result on other dates

The transfer replay gave 8 of 9 W02 proxies, 0 of 94 controls
and the disputed 061c for all three measures at both durations.
Acceleration tied pitch, failing the proposed advantage. Only
the date containing the largest terminal value can miss any proxy
under this cutoff. Therefore test the other side of the comparison.

Freeze the current code and thresholds. Apply the identical 300 s
control definition to all remaining native 10 Hz S06 files in
[the existing recipient manifest](recipient/inputs.sha256) on dates
outside the first 14 recordings. These are 097a, 100a, 100b, 103a,
115b and 133a. Use the nine W02 maxima, no new fitting. File ends
less 30 s stand in for cuts as before. Do not score terminal events.
None has a W02 label. This is an exploratory reuse of recordings
studied elsewhere, including earlier depth work, without seeing
this diagnostic on those ascents. It tests transport to different
dates in the same archive only. No acoustic or listener test.

Any qualifying control flagged by any 300 s measure contradicts
the joint zero-loss observation on these dates. Otherwise require
≥10 controls across ≥3 dates for a descriptive comparison, else
inconclusive. Report the smallest ratio of control value to its
threshold for each measure, separately on the original controls
and the added panel. Repeat the unchanged 60 s check separately.
Report all missing controls and do not pool dates or turn zero
observed losses into an estimate of a population error rate.

## Does the heading change appear in the magnetic measurements?

Exploratory sensor check after the transfer test, 21 December.
[@Waland2's #509](https://github.com/Waland2/whales2human/blob/ec87e784771ac92645f314f6af04aee2b113fd36/experiments/shallow-search/README.md#was-the-tag-still-attached)
found 14.85 net unwrapped heading turns over 300 s of the disputed
061c ascent. I know that number, the W02 proxies and the acceleration,
pitch and speed comparisons above. Could the heading turns be an
artifact of converting to animal axes or unwrapping an angle near a
singularity? Predict comparable winding in the measured magnetic vector
about an almost fixed acceleration axis, without using animal-axis
rotation, heading or pitch in that measurement. The input sensors also
contribute to heading. This is a consistency check on the instrument,
not independent evidence of detachment or animal motion.

Freeze all ascent IDs and the 3001 samples per ascent from the
transfer comparison (9 W02, one disputed, 94 original and 26 additional
controls). Same S06 files and labels, no new split, training, acoustic
cue, caller, recipient or response. Compute at surface entry, looking
back. Use the A and M fields as stored following [S18](../SOURCES.md#s18-tag-fields).
Take the unit vector of mean A. Remove the component of each M along
that fixed vector. Sum signed adjacent angles of the projected vectors
about it using atan2 of the axial cross product and dot product.
Divide by 2π. Compare magnitudes because field and heading conventions
may reverse signs. Benchmark against zero turns and the supplied head
unwrapped in radians. Report each of the five nonoverlapping minutes
of increments. Repeat the sum on every tenth sample from the first one
to test for branch jumps or aliasing.

Abstain on nonfinite or zero vectors, any projected length <0.2 of
the corresponding magnetic length, any native angular step ≥90°,
or more than 1% of A directions >10° off the mean axis. Report
abstentions by reason and group. Require 061c to show ≥10 net turns,
within 0.5 of the supplied absolute turn count, with ≥1 full turn
in the same direction each minute and a difference ≤0.1 turns under
decimation. A measurable miss rejects agreement. A failed measurement
gate leaves it unresolved. These criteria target the previously
reported scale only. Count other ascents satisfying the same rule
and report measurable denominators by date. This is descriptive.
If no controls qualify for measurement, make no specificity claim.
Changing magnetic fields, acceleration during movement, selection
for stability, slip or real rotations of an attached tag remain
possible. Do not infer a release time or change a forecast.
