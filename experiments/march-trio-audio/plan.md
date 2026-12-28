# Is the March 2 trio in the released sound? Which clicks matter?

27 December 2026 · [T02](../../theories/current/shared-rhythm.md) ·
@dKosarevsky with Codex · exploratory audit of one previously inspected
event. No training, reserved encounters, recipient, behavior forecast
or inference from silence.

## Before scoring

On 2 March 2015 on sw15_061b, [#3874](https://github.com/DenisSergeevitch/whales2human/pull/3874)
found three recurring pulse spacings at [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV lines 363–365 (header 1). The three spans overlap by 321.7187 ms,
but their interiors do not. We know the marks and medians, including
the uncertain short one, and the six flanks 344/375, 342/366 and
349/367. The independent evidence we want is a stereo waveform
with those fifteen arrivals. If absent, test whether simple surface
copies could account for the intersection and how little regrouping
would make two serial callers possible at this exact event.

The [stereo join](../../theories/current/stereo-caller-label.md) ends
at 219. [#1011](../s07-join-audit/README.md) warns that some crops
do not contain the expected call. [The duplicate](../../theories/current/stereo-bands.md)
and two earlier parent clips, the release inventory, public sensor
availability and the spectral join to the middle series only were
checked before scoring. [#506](../../theories/current/rhythm-return.md)
searched the archive for other patterns. [#3323](../third-coda/paths-plan.md)
bounded reflections at other March 2 windows and [#3366](../../theories/current/single-tag-edits.md)
tested minimum click spacings on March 31. Here measure the actual
coverage for the 15 marks and compare deletion to reassignment of
individual marks while retaining the three recurring pulse profiles.

## Inputs and coverage

Check SHA-256 against [inputs](../inputs.sha256) for S19A and
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure
files sw15_061a/b/cprh10.mat. Check the [attachment table](../behaviour-labels/deployments.csv)
at a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Use the [S07 WhAM](../../SOURCES.md#s07-wham-clips) public release
a2e5d6dd02fc60343e1288c33314e14e8b7aa5be, 1,501 WAVs, SHA-256
of concatenated binary digests in numeric order
69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea.
All matching views of a tag-day count together. No dates assigned
to unlinked clips. Same event [spectral labels](../../SOURCES.md#s58b-spectral-labels)
and [click spectra](../../SOURCES.md#s182c-click-spectra) are coverage
checks only. Join codaNUM2018 to codanum for the nine series, count
clicknum values and verify duration within 1 ms. No phase reconstruction.

Use TsTo plus positive ICI1 onward in seconds to nClicks. Require a
complete gap for each step. Use original click numbering for IPI in
ms. Do not infer identity from Focal or number. Use tag names for
dates, no cross-bout identities or assumed absence of unmarked clicks.
Map WAVs 1204–1422 except 1390 to S19A 2–219 in first REC appearance
order then integer Whale then line as in #914. Recheck 120 kHz stereo
and within two frames of (Duration + 1) seconds. Nominal left edge is
TsTo minus 0.5 s. Find the complete PCM of 1390 in 1366 at a frame
boundary and verify its overlap with 1389. Report the latest mapped
end and how far it is from the event.

## Blind search in waveform time

In each channel separately use a fourth-order Butterworth bandpass
2–18 kHz, SciPy SOS forward and back, absolute amplitude. Find local
peaks at least 2 ms apart (round samples up), at least 12 times
the median absolute filtered sample, excluding zeros. Use every
channel, regardless of presumed date. No comparison across clip
boundaries. Slide the whole 15-mark pattern by a single translation,
without scaling, keeping the predicted first and last mark inside
the clip. Require distinct peaks within 1 ms inclusive, also report
3 ms. Even the closest marks are 15.7 ms apart. Find the maximum
number of hits and the number of files with at least four of five
on **each** row at one position on one channel. Compare reversal
of the full timing pattern, retaining row membership. Report the
best clips and hits per row. A hit is a lead only. Verify timing
on both channels, source recording and original clock independently
before attributing any direction. If no verified match, abstain.

Check detection on the 218 mapped calls at their known crop positions
(first click 0.5 s) with at least 80% of marks on one channel within
1 ms. Compare with all predicted times 30 ms later on identical clips.
Also test the exact 15-mark geometry by adding real click snippets
in memory to the first 40 numbered 120 kHz stereo clips at least
1.7 s long. Use the first three mapped clips in numeric order with
five marks each. Take 1 ms before to 5 ms after each nominal mark
in order, in both channels, center sample rounded to nearest, and
normalize each snippet by its joint absolute maximum. Add each
at the corresponding target mark starting at 0.1 s, scale to 50
then 15 times the median absolute unfiltered background sample
over both channels. Skip zero scales. Count recoveries by the same
translated search at 1 ms, additionally requiring start within 1 ms
of the planted time. Run the same check with nothing added.
These are sensitivity examples, not realistic masking rates.

## Can one reflected path or a boundary error save two voices?

Use [#3323's pressure rule](../third-coda/paths-plan.md). From floor
of the first arrival minus 2 s through ceiling of the last plus 2 s
on b, pad both ends by 1, 10, 30 and 60 s. Assume nearest pressure
sample in range, sample 0 at time zero, 10 Hz inclusive. Require
finite pressure and coverage in the provisional wear interval. Upper
depth z = maximum plus 5.76 m for pressure and interpolation.
With flat surface, homogeneous water, speed at least 1450 m/s and
receiver speed at most 15 m/s, a single surface path adds at most
2z/1435 seconds relative to the direct arrival (mirror the receiver).
Allow 15 ms difference error including two marks at 5 ms plus 5 ms
extra, and 100 ppm clock error. A recorded separation d guarantees
positive direct order only when (d−0.015)/1.0001 exceeds that path
allowance. Call the resulting recorded threshold T. For a common
span use the earliest last minus latest first, with those errors and
one path allowance subtracted. Report all pairwise maximum matches
of distinct marks in different rows within T, and the maximum
disjoint such pairs over all 15 marks. These are generous upper
bounds on direct/echo pairs, allowing a different lag at every
mark. Missing emissions, bottom paths and multiple reflections
are outside this comparison.

Assume one source cannot interleave two intact codas. Report minimum
mark deletions for **any two** rows to become orderable with one
entirely before the other, keeping at least three marks per row.
Require last of earlier minus first of later at most T. This only
removes a timing obstruction. Enumerate retained subsets and orders.
Give all minimum witnesses. Repeat with exact observed times (T=0).
Then keep all 15 marks, assigning five per row anew. Each row must
retain at least three IPIs within 0.05 ms of its fixed #3874 median
(2.6333333, 3.1333333, 2.9083333) and consecutive arrival gaps at
least 15 ms. Try all 756,756 labeled partitions. Minimize marks
changing rows subject to any pair becoming orderable, with and
without the IPI requirement. Also allow row sizes 3–7 preserving 15
in total, same tests. Use #3874's [support caveats](https://github.com/DenisSergeevitch/whales2human/pull/3874).
Print witness assignments and costs. No profile learned here is
independent evidence of identity. Check whether a decisive dropped
mark has an earlier potential direct partner and whether it supports
its assigned profile. Different groupings, copies, and dropping marks
are distinct challenges. Do not add their costs.

For locating missing raw data give integer windows including the
six flanks. Round the union out and pad by 2 s. Apply +4986 s for a,
−3832 and −3833.8352 s for c, taking the union rounded out with 30 s
more on both ends for a and c as in [the clock study](../third-coda/paths-plan.md).
Report provisional coverage. These are search windows, not synchronized
recordings. No contact with authors. Recount key results independently.

## 27 December · Implementation details before scoring

For the waveform scan use float64 sample values, median including
zeros and strictly positive peaks. A mark counts once if its nearest
peak is close enough. The 15 windows never overlap. Take the best
total allowing any distribution across rows, and separately the
best total requiring four per row. Count a file once if either
channel passes. For equal scores retain the earliest translation
among zero and left ends of the feasible peak windows, then the
lower file and channel. Use the same per-mark nearest test on the
mapped crop controls, counting any shifted marks beyond the end
as missed. For injection use sample indices rounded half even,
exclude the right cut, first sort the five-mark donors by file,
and take the best passing score in either channel within ±1 ms
of the planted time. Test background only on identical files.
[S58B](../../SOURCES.md#s58b-spectral-labels) independently supplies
the first and last audio indices of 5269 in its coarticulation CSV
(lines 812–813). Check those timestamps relative to tag-on too.

## 27 December · After scoring

The first reference scan stopped at a blank internal ICI position.
Lines 110, 156 and 182 have zeros followed by positive gaps. Reading
all positive gaps in order supplies exactly nClicks−1 on each.
Show both their inclusion (214/218 known and 52/218 shifted hits)
and exclusion (212/215 and 51/215). None is a target or donor.

No primary waveform hit, nine forward files at 3 ms vs ten reversed.
The independent check also compared the two channels. Reproduce
that diagnostic here. Require a single common translation with
at least four of the same marks per row on both channels at 3 ms.
Try zero and every peak-window left end on either channel. Check
the original crop clock wherever a result has a known join.

The sole one-mark loss or move is 365.1, exactly at the median
of its assigned row, with the preceding mark 108.8588 ms earlier.
Check the minimum losses and moves again holding that mark in place.
For the flexible and fixed sizes, also protect every mark within
0.05 ms of its own center, even when solving without the three-marks
minimum. No timing assumption changes. Express the echo limit also
as the minimum receiver depth that could allow the preceding mark
to be the direct path of 365.1. These post-score challenges test
how much the alternative depends on trusting particular credits.
