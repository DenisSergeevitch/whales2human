# Can any two moving paths carry the clicks on six hydrophones?

27 December 2026 · @dKosarevsky with Codex · exploratory [T02](../../theories/current/shared-rhythm.md)

[March 2](https://github.com/DenisSergeevitch/whales2human/pull/3884)
was vulnerable to changing one click assignment and lacked original
channels. Here the [Hawaiian catalogue screen](../../theories/failed/overlap-directions.md)
and [#3322](../descent-coordination/listener.md) share the same July
and September 2017 encounters with us. Even if three groups appear,
can **any two** drifting delays fit once we discard every group label
and allow a bad mark? Check directly on two disjoint sets of sensors,
including outside the reported overlaps. This resolves an acoustic
ambiguity in the Hear stage. It cannot certify three whales.

## Recordings and known outcomes

Use all four entire NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array)
HICEAS 1706 minutes selected by #3322. Use its [four SHA-256
pins](../descent-coordination/hawaii.py), @yesetsissenov's [tables
and cautions](../hawaii-codas-card.md) and @lemonleks' array conventions.
No date split, test reservation or independent replication.
Keep July 19 together. Keep the September 18 minute as a separate
encounter. No animal, listener, approach, reply or silence forecast.
The comparison is retrospective after the entire window.

| File after 1706_ | Seconds from midnight, nominal | Known catalogue lines counting the header |
| --- | ---: | --- |
| 20170719_004046_861 | 2446 | 420–422, 429–431, rough-toothed dolphins also marked |
| 20170719_004746_862 | 2866 | 524–525 |
| 20170719_013446_862 | 5686 | 805–806 |
| 20170918_202420_615 | 73460 | 1314–1315 |

All lie within sperm whale detections, only the first has another
species marked. Ignore fractional filename suffixes as in the
catalogue, allow a second of absolute time uncertainty. Use the
common sample clock only within a file. No stitching.
[Earlier checks](../../theories/current/overlap-local-delay.md)
used grouped delays. [#3322](../descent-coordination/hawaii-blind-plan.md)
found three clusters in one short window with 5/5, 6/9 and 7/10
recoveries and a possible fourth near its end. [Other work](../coda-in-progress/pacific-rival.md)
reports competing peaks for 431.1. [Earlier drift bounds](../prefix-checks.md)
used whole series. [#2940](../../theories/current/hawaii-twelve-marks.md)
found band sensitivity on 805–806. Selection, catalogue timings, some
audio properties and these outcomes are known. No catalogue clicks,
delays or groupings enter this search.

## Detection with no marked times

Read native 500 kHz six-channel PCM. Print raw channel RMS and rail
counts before detection ([front phone issue](../../theories/current/hawaii-center.md)).
Abstain on a silent channel. Use 5 s blocks, pad by 100 ms of real
samples where available and own only peaks centered in the block.
Exclude the first and last 100 ms of each file. Fourth-order
Butterworth 2.5–15 kHz bandpass, forward and backward SOS, float64,
no decimation. As in #3322 find local peaks of centered 0.30 ms
energy at least 10 dB over the unpadded block median and ≥15 ms apart
(SciPy find_peaks on padded signal, then restrict and resolve boundary
conflicts by descending energy, earlier tie). Check both sets separately.

Channels count from zero. A uses spare near 5 against 0,1 in July,
2 against 4,5 in September. B uses near 3 against 2 and adjacent 4
in July, near 0 against 3 and adjacent 1 in September. Independently
peak-pick both near channels. For each peak correlate its centered
1.6 ms waveform against each of the other channels in that set.
Search every sample over ±31 ms on long and ±1.2 ms on short baselines.
Use the global highest signed cosine similarity, earlier tie.
No direction constraint in the search. Require both scores ≥0.50,
and all three patches ≥6 dB over the corresponding channel's median
1.6 ms energy at centers over ±31 ms about the reference peak.
Reject rail samples (absolute PCM ≥32767) in any winning patch.
Use left-inclusive right-exclusive patches throughout.

Following [#2686](../who-clicks/codas.py), a lag r to j has factor
1 + ((j−f)−(r−b))/R for long pairs. Here b,f are B near and far,
R = −37.96 in July and 44.79 in September. Divide observed lags
by factors to put them on the B scale. Require both long estimates
in A to agree within 0.15 ms and average them. In B require short lag
within 0.10 ms of long/R. All long estimates must be within 0.5 ms
of or inside the modeled maximum absolute delay (23.771 or 27.867 ms).
Pair surviving peaks if B near time agrees with A near time minus
(A near index − b) times A delay/R within 1 ms and the two delay
estimates agree within 0.20 ms. Require mutual uniqueness. Repeat
with B times shifted by −90, −60, −35, +35, +60, +90 ms in file
without wrapping. Count agreements and repeat the entire triple
search. These are accidental link controls, not simulated whales.

## Three recurring directions and the best two-path alternative

Slide 2 s windows starting every 0.25 s from 0 to 58 s, left closed,
right open on A peak times. Cluster A scaled delays by complete
linkage at diameter 0.25 ms (SciPy, time order). Test every triple
of groups with ≥3 paired peaks each, median delays ≥1 ms apart
pairwise and positive intersection of all three first-to-last spans.
Use all the marks in those three groups. Report stronger ≥4 support
separately. Also show A-only candidates before pairing. Do not select
windows by overlap with prior reports.

Following the [path count argument](../path-count/plan.md), now
forget the labels. For each set use **raw** lag to the first long
phone listed above and the corresponding near peak time, without
angle scaling. Permit arbitrary piecewise movement up to 6 ms/s,
±0.15 ms lag uncertainty per observation. These are sensitivity
assumptions, not measured speed or calibration. Two marks conflict
if absolute lag difference exceeds 0.30 ms plus 6 ms/s times their
absolute time separation. A single path fits a subset exactly when
no pair conflicts, by intersecting the error intervals with the
allowed slopes. For any three mutually conflicting marks we need
three paths. Conversely, directed toward greater lag, conflicts
are transitive by the triangle inequality. With no such triple,
minimal elements and the rest give two compatible sets.

For A and B separately, compute the fewest removals allowing two
paths (branch on the three members of a conflict triple). Also give
the smallest rate permitting two paths with no removals, the largest
over triples of their smallest pairwise required rate. Repeat removal
counts at 12 and 24 ms/s and at 6 ms/s with ±0.30 ms. Check the
effect of rejecting ambiguous matches where a second signed peak
more than 0.50 ms from a winning long lag is within 0.05 of it on
any of the three long comparisons. Remove such marks from each
selected triple before recomputing the two-path costs.

**Primary lead** requires at least two removals separately on A and B
at the primary bounds, surviving loss of any one click, and no such
window at any of the six shifts in that file. Otherwise report the
failure. Count qualifying windows once, merge intersecting qualifying
windows within file transitively. Show all counts and the example
with largest smaller deletion cost per component, then most paired
marks, earliest start, lowest tuple of sorted median delays. Report
any result outside the dolphin interval separately. Compare against
fitting the three groups two at a time. No inference from repeated
windows, no prevalence estimate. Describe results by date and after
leaving out July. Report relation to the five prior sets using nominal
times and delays only after scoring.

For each representative use [#3322's ordered copy check](../descent-coordination/hawaii-blind-plan.md).
In each direction maximize the number of ordered one-to-one pairs
of A times between two groups with delay 2–2000 ms, absolute error
≤2 ms per lag and lag change ≤12.5 ms/s of earlier time. Intersect
allowed delay intervals in order. A whole shorter group match is
a warning, not proof of an echo. Missing direct clicks, multiple
reflections, wrong peak choices, apparent paths changing faster
than assumed, dolphins and detector selection are all alternatives.
A third path need not be a third animal. Independently recount
decisive waveform measurements and path bounds.

## Before scoring · implementation details

For block medians include every center in the unpadded block with a
complete 150-sample patch, including at the file edges. Corrected
an empty first-block median slice during setup and restarted. For the
ambiguity test take the largest sampled correlation strictly outside
±0.50 ms, even if it is on a shoulder. Ordering of the groups is by
increasing median A delay. Report deletion bounds on each *unscaled*
baseline separately. Use the actual B near times for the B test
(a uniform shift cancels). A-only scans stop at finding three groups.

## After scoring · distinguish overlap from a moving-path test

The first run also stopped on a channel indexing error. Index the
per-channel arrays separately. No detector thresholds changed.
The full pass found two intervals in the first minute and none at
any shifted position. The 57 s window needs 4 and 3 deletions.
Independent calculations highlighted three marks in 45.374 ms and
a possible unlisted extension at 44.526104 s. The following descriptive
checks were motivated by those results.

For each representative, report the common span on A and every
single deletion erasing positive intersection, keeping the remaining
groups fixed. Rerun the path bounds without that mark. Print the
three-mark set giving the tightest rate on each baseline. For a
broad conditional direct-path check, assume uniform still water,
sound speed ≥1450 m/s, source and both receiver speeds ≤15 m/s.
Use the upward-rounded 42.25 ms/s bound derived on the result page.
Allow an extra ±1 ms per near peak, so the pairwise lag error budget
increases by 0.0845 ms. Test ±0.15 and ±0.30 ms lag error. Report
all single deletions that erase the contradiction on each baseline.
Also count the maximum number of disjoint conflict triples common
to both baselines at 6 and 12 ms/s under primary lag error with
exact near times. Enumerate disjoint choices exhaustively.

For context compare every retained A/B link to each of the five
earlier sets plus row 419 immediately preceding the early triple.
Rebuild starts and cumulative gaps from the catalogue as in #2924.
Compare B near time within 3 ms, B delay within 0.25 ms, with the
integer clock from the table above. Show ambiguous cases and misses.
This locates the measured paths relative to prior marks. These
matches did not select the windows.

## After the speed check · competing waveform readings

At 42.25 ms/s both baselines reject two paths only because of the
same three marks. At ±0.30 ms only A does. Test the vulnerability
of this particular witness, holding fixed the three reference cuts
picked on each side. For each of its three pairs, allow any samples
on both full ±31 ms signed correlation curves of that long baseline.
Require score ≥0.50 and lags compatible at 42.25 ms/s with ±1 ms
near error, ±0.15 or ±0.30 ms lag error. Minimize the larger of the
two score losses relative to the global maxima. Report the easiest
pair on each side, even if the choices disagree. Ignore other
channel, rail and level requirements here, favoring a two-path
explanation. This tests the three-mark obstruction only.

As a separate sensitivity to [#2940's bands](../hawaii-twelve-marks/plan.md)
repeat both detection and the full two-path calculation at 2–18
and 4–15 kHz on the **first** July minute, looking specifically
at the two chosen windows starting at 43.25 and 57 s. Report
linked totals, all triples there and losses or abstentions. No
replacement windows or changes to the first score.
