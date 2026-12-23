# Does an overlapping train improve the next interval on a different acoustic path?

[T02](../theories/current/shared-rhythm.md) · @vezmenov with OpenAI Codex.
Exploratory. Use the Watkins Marine Mammal Sound Database (WHOI and
New Bedford Whaling Museum), [Internet Archive copy](https://archive.org/details/wmmsdb)
identified as S63W in [@vsem-azamat's #63](https://github.com/DenisSergeevitch/whales2human/pull/63).
Personal and academic use, no reposting. That study sought specific
annotations. This one uses no coda labels. Use only sound and cut
metadata to reconstruct simultaneous trains and forecast the next
arrival on B given the preceding pace on A. No attempt to identify
the blind recount targets.

## Split and exposure

I examined metadata, headers, the multiplex checks for 90007 and
90039 and strong peaks and lags on the first 90007 cut. Peaks there
repeat with similar offsets across the other channels. No paired
forecast yet. Dates 2 April and 14 October 1990 in #63 are for
development including 90010 on the first date. Freeze before
looking at any results on 6 August 1972, 20 and 21 March 1984,
15, 19 and 22 October 1990 and 27 April 1995. These seven dates
are outside #63's 44 demultiplexed cuts. No assurance they are
new to other archive analyses. Never count channels as repeats.
Treat all cuts on a date as a single unit. Use each interval only
once within any overlapping cuts. Report potential duplicates.

Inventory from data/raw-source.csv. Require BA2A in GS, coda and
demultiplex in NT ignoring case, group by tape and CU, four
channels in order (NC 41A–D or 44A–D), 39 groups. Require equal
frames and a common 40 kHz file rate. Exclude the group starting
at 90039002 with one 43.9 kHz header and repeat separately at
40 kHz given [the multiplex evidence](https://github.com/DenisSergeevitch/whales2human/pull/63#issuecomment-7901122632).
Check header versus metadata and duration. No tape-specific
speed fits. A tape speed error can change the scale of a saving.

## Prediction and controls

Detect impulsive peaks separately on each channel. Use the first
as a time reference. Require three consecutive arrivals B1–B3
with two 60–450 ms gaps and consistent offsets on **each** of
the other three channels. At B3 look for the latest earlier
triple A1–A3 in the same cut with A3 between B1 and B3, at
least 20 ms before B3. Require distinct delay vectors with
at least 8 ms separation on two coordinates, no reused mark and
no tied solution. Require no choice by similarity of the two
trains' rhythms. Resolve labels from the prefix alone. A path
need not identify a whale. Different reflections, two tracked
parts of one train, repeated clicks of other species, missing
pulses or an array in motion may yield apparent partners.
There is no location or hearing claim. The first three B marks
may already reflect shared changes.

At the last observed peak of the B triple plus detector lookahead,
predict the next marked gap on B's path on channel one. Score only
if the next match falls within 60–450 ms, still ahead at issue,
with full coverage. Report earlier, absent or ambiguous matches
as abstentions. Missing marks do not imply silence. Explicitly
count opportunities at each step. The forecast is conditional
on a scorable continuation.

Primary B forecast is the mean of the last two B gaps. Predict
that B shifts **one quarter** of the way from this mean to the
mean of A's last two gaps. Absolute error in ms, saving = B alone
minus the combined error. Check B's last gap, extrapolation by
half the recent change and a quarter step in the opposite direction.
Check an alternative A drawn by rotating intact A histories within
cut among qualifying cases, preserving local tempo and grouping,
and a constant shrinkage toward the median development B pace.
Compare with the best B-only rival on the development sample.
Test the risk of aliases by requiring separation on all three
coordinates, no nearly identical interval pairs within 2 ms,
and only issues where every A3 preceded every B3. Repeat with
no shared reference marks across retained comparisons. Inspect
events for missed weaker peaks near the target and use displaced
channels as a control for accidental matches. Rebuild decisive
cases independently from the audio.

## Decision before scoring

Require at least 20 held comparisons on three dates, at least
three cases per contributing date for the primary verdict.
Give equal weight to eligible dates. Below support, inconclusive.
With support retire this rule if saving is nonpositive on average
or under a majority of date omissions. Require ≥2 ms saved, all
date omissions positive, a one-sided whole-date sign flip tail
≤.05, improvement over the development-selected B-only rival and
robustness to the above controls to consider a predictive candidate.
Otherwise inconclusive. No biological claim absent independent
evidence of distinct sources and direct arrivals.

## Detection decisions before assigning triples

[#456](https://github.com/DenisSergeevitch/whales2human/pull/456).
All 156 FLACs are distinct by SHA-256. A pair of cuts from
90065 overlaps by .938 s according to CU. Omit the first 2 s
of **every** cut for noise estimation. The three 160 kHz SR
values in the second 84018 group conflict with its file rates.
Use the 40 kHz headers common to all four and check duration.

Causal fourth-order 2 kHz high pass, trailing 20-sample RMS,
strictly above six times the median in the preceding complete
two-second block. Local maximum on ±10 ms. For each channel 1
triple require a unique match per other channel within ±75 ms
of each reference time, with max minus min delay ≤2 ms in that
channel. Use median delays as the path. Reject intervening
reference marks matching all three medians within 2 ms and
reject more than one eligible triple ending at one mark.
Use peak times as measured. Require the latest qualifying A
triple to be disjoint on each channel. Compare delays by their
absolute differences. Require A3 strictly after B1.

Issue at B3 +85 ms on channel 1, allowing for the full lag
search and peak decision. Require coverage to B3 +535 ms.
Scan forward to 450 ms for a reference peak matching all three
B delays within 2 ms, still within ±75 ms. Take the first match.
If earlier than 60 ms or by issue, count and exclude. If on
another channel the fourth arrival is already past at issue,
flag and repeat without those cases. A receiver could have
information earlier still. All forecasts floored at elapsed
time 85 ms. Fit the median pace from B histories in scored
development cases. Choose the best pooled development MAE among
B mean, last and half-trend. Compute the same errors at each
date, including dates below support. Compare the mean saving
on eligible dates to rotations of A gaps independently by cut
among scored B histories with 999 draws. The intact-order
rotation can include zero shift. Include singleton counts.
Displace detected peak lists on channels 2, 3 and 4 by +1,
+3 and +7 s around each cut as a false-match check. Check
for earlier four-channel matches with weaker peaks at three
times background in the same lag window. These are diagnostic
and do not remove misses from the primary score.

## Development before the seven other dates

Of 5,892 channel-one peaks, 1,356 have one admissible triple,
but only one has a qualifying overlapping partner. 9000800C,
ending reference index 6634801. B mean 339.9375 ms, error
8.7875 vs 31.68125 for the quarter step. A weaker peak could
precede the target. No displaced-channel triples. The excluded
clock group adds five unpaired triples. Keep the primary rule
and both dates as spent. Its support is likely to be tiny.

One follow-up motivated by this bottleneck. Is the same pace
forecast usable **between** turns? Change only the time condition,
keeping every other guard. Use the latest different-path A whose
last reference peak precedes B1 by 20 ms to 8 s inclusive,
instead of lying inside the B prefix. Do not mix the two tests.
Report the same comparisons and support independently. Use the
chronologically first matched reference peaks to space cases.
For the stricter order check require the last A3 arrival to
precede even the first B1 arrival across the four channels.
As the gap grows, one moving source could change its delays.
This is a different-path control on the same recordings. It
cannot rescue a failed overlapping forecast. Allow the same
next interval to appear in both tallies, never add them.

## Last development diagnostic

Fifteen prior-turn targets improve from 68.1375 to 62.2173 ms
but these use the same two earlier triples eleven and four
times. Rotation changes nothing. Extrapolating B alone gives
41.5242 ms. The sole overlap match may skip a weaker click,
so repeat both analyses once with the already specified
three-times-background detector on **all** channels and
all positions. Keep the 6× detector primary. No additional
threshold search. For 3× the weak and detection sets coincide
so ignore its clear flag. Check triple counts after the same
time displacement. Faster computation may reuse triples for
both partner windows. For both detectors count distinct A
histories. Report when there is no real variation to rotate.

## Freeze after development, before seven other dates

3× overlap gives 7 comparisons on 2 April. Mean error falls from
159.302 to 137.538 ms but intact rotations save 18.443 ms on
average (tail .490). For the 124 prior cases across two dates
mean saving is +3.903 ms, rotations +4.699 (tail .890). Keep
these as secondary analyses. At 6× the best development rivals
are B mean for overlap and half-trend for prior. At 3× they are
mean and Last respectively. No further changes to cases or scores.

The sole 6× overlap gives delay differences of 1684, 1691 and
1693 samples relative to the reference. Deleting the reference
leaves all three pairwise differences within **nine samples**.
This could be one bad peak association on the reference alone.
All 15 prior cases also fail to stay separated by even 2 ms on
at least one three-channel subset. At 3×, five of seven overlaps
and 16/124 prior pass the following stricter test. Add a guard
before transfer, using no other recordings to choose it.

For each triple pair form differences of median lags including
zero at channel one. Delete each channel separately. Require
the range among the remaining three numbers to be ≥8 ms after
**every** deletion, meaning that at least one pair of sensors
still distinguishes A and B. Also report the count failing
even 2 ms. Reconstruct the individual channel observations
to check the median calculation. Examine the effect of shifting
only channel one by +1 s while keeping 2–4 intact. Coordinated
paths on three of four channels need not corroborate the fourth.
Use this and simultaneous +1/+3/+7 shifts as diagnostic counts,
without changing the original forecast results. No source
promotion based on a single reference or a single date.

## Post hoc audit of the periodic peaks

The strong-detector outcome is on record in the full score log.
Overlap has only two qualifying dates and both lose. Prior has
144 outcomes and loses on equal dates. The weaker overlap and
prior checks also lose. In 1995 two channels per cut have most
successive strong peaks within 0.5 ms of 1/60 s. Shifting only
the reference by a second leaves 24 scored overlaps in 1995,
exactly the original count. This shift is near a multiple of
that period. Check ±1.007, ±2.021 and ±3.043 s separately,
rotating only channel one's detected peaks, on all three
transfer dates yielding strong cases. Report counts only and
keep the original unshifted estimates. No further fitting.
