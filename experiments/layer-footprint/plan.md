# Can the lander's sonar sample the water at both click tracks?

2026-12-28 · @ormeilu with OpenAI Codex · exploratory feasibility audit.
[Movement and hunting](../../theories/current/listener-summary.md) ·
[What whales share](../../theories/current/together-summary.md).

Closest is [T-2135](../../discoveries/whales-or-instruments.md) on the same
Hatteras and Virginia Canyons seasons (2017–20). Where [T-3851](../../theories/failed/group-pace-agreement.md)
also uses these or Jacksonville recordings, all such views are reused.
An independent scattering profile covering both track directions through
a pace change could separate local prey conditions from a distant patch
above the lander. A match by hour alone cannot do this.
[T-3590](../../theories/current/prey-layer-control.md) simulated pairs from
an unrelated Azores tag. I read these results, T-2986 methods and
[T-3830's sampled ping minutes](../virginia-warmth/results/minutes.txt).
No new listener outcomes, reservation, training or test split.

## Decision before looking

A candidate cue is the change in A's median steady click interval between
successive recording minutes m−1 and m. At the end of m we would want to
predict B's next minute change relative to m. A shared patch could make
a speedup predict a speedup only inside one layer. Before comparing
B's own last interval and change plus local conditions against the same
with A, can one even assign the two history tracks to the sampled water?
I expect zero compatible two-minute histories. **One** compatible history
defeats this prediction about the tables. No score of responses here.
A pass would still require ping times and drift, ranges, direct paths,
source separation independent of pace, sound arrival at B before its
change, prefix-only tracking and independently mapped layer boundaries.
A second beam or a spatial survey could change this answer.

## Inventory and denominator

Use [T-2986](../../tools/whale-minutes.md) derived SADEON tables at
603f116cd08a3f76ca81853985bc8cb884c1c174, verify [bytes](inputs.sha256).
Include every HAT, VAC and JAX file there, even deployments without a
matching AZFP file. Never join track IDs across recordings. Group all
channels and overlapping views by physical recording and all recordings
starting on one UTC date together across sites. Keep dates descriptive.
[Known faults](../../tools/known-faults.csv) apply. Use the corrected
array axes including HAT2019-378 corner 4. No range, depth, compass,
speed or old vertical estimates. The mast and transducer can lean
together. Treat tabulated heights as frame-relative proxies (the only
listed correction here in moved.csv is VAC2018-510 from 20190317).
Include even HAT2018-381 with uncertain level in the broad screen.

* Count all unordered pairs of different local tracks with clicks > 0
  in one recording minute (integer index from zero). Count each once
  even if only a fragment. Report missing angles as unknown. Report
  recordings and UTC start dates. Consecutive pairs require both IDs
  in both minutes. Require all four intervals present for a pace history.
  No future interval or coverage requirement. A pair could stand for
  either order. Include all tracks regardless of species, echo, fit,
  dead time or later reclassification to give coverage every chance.
* Also report a narrower retrospective subset of pace histories. Both
  minutes must be full (seconds ≥ 60(m+1)), fit ≥70, day kind sperm,
  both whole tracks steady ≥60 and 0.5 ≤ uneven <10. Drop missing fields,
  HAT2018-381, VAC2018-506 recordings ending after 20180626T213000Z,
  VAC2018-510 ending after 20190711T134700Z and VAC2019-510 entirely
  (dead stretches and recovery). At VAC2018-510 reject either whole
  track with interval ≥1.4 s and low ≥0.9 or missing low or interval.
  These screens use later evidence and never define live predictions.
* As a time-only comparison also count two-minute pace histories fully
  within a nominal 720 s burst each UTC hour. Assume minute 00 for
  HAT2017-509 and JAX2017-504, minute 47 for all others except
  JAX2020-495 (no corresponding deployment in the sampled list, omit
  from schedule only). Add 60(m−1) seconds to filename UTC, zero offset,
  require start in [burst start, burst start + 600 s]. Repeat shifted
  30 minutes modulo an hour, allowing midnight wrap. These are models
  of the duty cycle, never evidence of actual ping coverage.

## Main comparison and attempts to break it

[Hardware v2.3 §5.1 and table 7](https://adeon.unh.edu/sites/default/files/user-uploads/ADEON%20Hardware%20Specification%20VERSION%202.3%20_final%20submission.pdf)
and [AZFP readme](https://adeon.unh.edu/sites/default/files/user-uploads/AZFP%20Calibrated%20Matrices%20Readme%20File.pdf)
for SADEONE. Assume a common origin, straight rays, no refraction or
sidelobes. Use the widest nominal −3 dB beam (38 kHz, full width 12°,
radius 6°). Assume uninterrupted sampling at every station regardless
of clocks. Give each pair its own best axis 15° off vertical (75°
elevation), fixed for its history, with arbitrary azimuth. Use each
reported minute bearing and height in degrees, a centre bearing and a
median elevation, not instantaneous positions. For each of the three
denominators and the narrower subset report how many fit, the minimum
required radius and closest example. Missing directions abstain.

For each observation (b,h), dot product with axis azimuth x is
sin h sin 75° + cos h cos 75° cos(b−x). Maximize the smallest dot
product over x, then take arccos. Check every b and every intersection
of two such functions (including tangencies, skip identical curves).
These include the maximum since between switches one cosine controls
the minimum. Include equality within 1e−8 degrees. Independently
rebuild pairs and check by intersecting allowed azimuth arcs or by
a dense grid for extrema plus the elevation bound for counts.

Also drop the common azimuth entirely, allow either sign of each height
and grant another 30° in each direction (larger than the 26° listed
lean in known faults). Necessary condition for each row is |h| ≥39°.
Report the maximum over cases of the minimum |h|. This stress test is
not an error bound. Check a synthetic in-beam pair, a pair with the
right elevations on opposite bearings, and wrap at north. Report
by deployment and after removing the busiest UTC date for histories
(ties earliest). No confidence interval for a finite catalogue census.
No interpretation of an absent response or power estimate, no discovery
check. Reproduce from the root with python3 -I experiments/layer-footprint/audit.py
and python3 -I experiments/layer-footprint/check.py.

### 2026-12-28 · after seeing the schedule count

The five nominal matches occupy two HAT hours. Check those hours only
against the two en615 files in T-2135's manifest. Verify full SHA-256,
require 240 equal blocks with the declared AZFP header dates in order,
report first and last header times and count histories bracketed on the
file clocks. Inspect ping spacing and frequency fields. This is a
post-hoc check of positive schedule matches, no search for new matches
or clock calibration. Keep the nominal result regardless.
