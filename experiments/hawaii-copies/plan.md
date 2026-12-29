# Can two directions carry the same seconds of clicking?

Performed by: @weals-theater with OpenAI Codex · 27 December 2026

Exploratory test of a recording mechanism on reused data. This version
precedes alignment, score and injection runs. Codex proposed the design
and will implement two checks. No human listening or biological holdout.

## Why this matters

Two bearings with regular clicks need not represent two animals. One
sequence might reach the array along two paths. Path lengths change as
the ship and whale move. A lag optimized in one interval can also occur
between two unrelated trains. **Can a drifting copy found at the start
predict the actual marks at the end?** Does *any* such map fit both
parts, even with access to both?

[Who clicks](../../discoveries/who-clicks.md) screens for fixed-delay
copies in Norway and compares Hawaiian **codas**. [T-2848](../../theories/current/head-and-direction.md)
published Hawaiian **direction lines** screened for recurrent pulse
spacing to ask about species. [The two-end audit](../../theories/current/paired-pulse-delay.md)
concerns the pulse criterion. Here we take those lines as given, allow
drift, reserve a later window and bound what a different fit could rescue.
The test concerns the selected lines, with anonymous sources and no
recipient, response order or inference from silence.

Rivals include two almost periodic trains, coordinated timing, selection
by the tracker, clipping or masking, fragmented tracks of one emitter
*without* repeated arrival times, missed marks, moving or bent paths
with curvature and changes in which pulse the detector selects.

## Sample fixed without aligning pairs

NOAA Pacific Islands Fisheries Science Center,
[S08](../../SOURCES.md#s08-hawaiian-array), HICEAS 2017 towed array
prepared for DCLDE 2022. Use @crimeacs's
[derived tables](../head-and-direction/) at
`1e6b61647f3e77662b471d4f9e1e9b0abd005917`. Respect NOAA and DCLDE
reuse and attribution guidance. Leave inputs and recordings at source.

| File | SHA-256 |
| --- | --- |
| groups.csv.gz | c9ebd0b4ce106396a4be7139221bd4157808939212054ee4925f482fbcee0bfb |
| whale_clicks.csv.gz | a97aa999d5619a015a1c04a75a5b40d24bd2be7bd5a6a76bc86c15604986c8c3 |

Known before this test are the published 1,718 passing lines, 92,149
marks, parent rule and failures. A support-only check counted 443 files
and 624 eligible pair-minutes before the July exclusion, with 459 outside
July. Several count windows were checked for support. No pair alignment
or timing outcome was computed. The archive has already been used by
this project, including for forecasts on overlapping dates. No new
observations or verified identity labels.

Run `python3 -I tools/known_faults.py S08`. Faulty front phones in some
1706 July files could alter both entry and direction. Quarantine **all**
1706 July files from the main result and count them separately. No raw
levels checked here. Remaining phone health is unverified.

The [detector](../head-and-direction/dirs.py) records peaks on phone 5
of the same 48 kHz resampled minute, a common clock with no inter-recorder
offset. A zero-phase filter and smoothed energy help place the peak.
Peak time is not emission time. Require global separation of at least
12,000 microseconds in the published marks, as imposed by the detector.
Read the table to integer microseconds and stop on any violation.
A selected line can include missed, mixed or incorrectly assigned clicks.

Within each minute take **all** unordered pairs of passing lines, A the
smaller numeric line number. Use the median group direction cosine on
each line. Require a difference of at least 0.025, over three tracker
steps of 0.008, and at least eight marks on **each** line in **each**
of [0,27) and [33,60) seconds. No tuning by strength, tempo or pulse
agreement. Retain all such pairs regardless of later alignment. These
whole-minute screens condition the sample on future data. Only the map
fitted to the first window is a withheld timing prediction within that
sample. This is not an operational real-time source classifier.

## Frozen map and exact ceiling

Map A times x to B arrivals by `x + a + b x` in seconds, with signed lag
at both 0 and 60 seconds either in [0.012,5.9] or in [−5.9,−0.012].
Allow |b| ≤ 0.012, a path difference change up to 18 m/s at 1,500 m/s.
These are study bounds. The shortest allowed lag is the detector limit,
the longest admits several kilometres of extra travel while leaving the
six-second gap longer than any studied lag. They do not exhaust physics.

A hit requires a B peak in the same window within 5 ms inclusive of
the prediction, allowing modest pulse-selection differences. With the
spacing check above and slope at least 0.988, B cannot match two A
times and vice versa. Count **all** marks, including near edges, in
the denominators. A large copy requires in each window at least seven
hits and at least half the smaller count, a deliberately demanding
criterion for a concern about two *substantial* lines. Partial copies
can still matter to other analyses.

1. **Fit** using only [0,27). Maximize the number of hits with exact
   strip boundaries, including intercept, drift and endpoint limits.
   Resolve ties by smallest |b|, then smallest |a|, then b and a. Include
   b=0 explicitly. Refit the winning correspondences by ordinary least
   squares for a central prediction if it respects the limits and
   preserves every winning hit. Otherwise retain the optimizer.
   Verify replacing all later marks cannot change the fitted model.
2. **Predict** [33,60) without adjustment. Count pairs reaching the
   large-copy rule in both windows. Show fixed-lag fits (b=0) too.
3. **Bound**: maximize feasibility with both intervals open. Each
   match is a strip between parallel lines in the (a,b) plane. Any
   simultaneous set of matches has a closed polygon of parameters,
   possibly just a segment or point. Testing the boundary intersections
   including the domain edges is sufficient. Report whether *any*
   admissible map meets both quotas, even one using future observations.
   Include descriptive weaker quotas of five and 30%, then four and
   15%. Never promote these to the primary result. Verify the large-copy
   ceiling independently by a second implementation and small examples.

## Controls and decision

* Keep all physical times and the 12 ms exclusion intact. Shift only
  the fitted prediction by each of ±31, 67, 113, 191, 299 and 421 ms
  in the second window. Compare hits also on a common interior where
  **all** shifted predictions lie inside the second window and outside
  the 12 ms blind zone relative to x. Uneven offsets span fractions of
  a search-click cycle without choosing a single phase. The same-line
  autocorrelation, cross-line censoring and shared time trends remain.
  Edge effects and near-periodic aliasing can differ. These comparisons
  are diagnostics, not exchangeable null draws or p-values.
* For timing positives check two properties unused by the fitter.
  Compare the pulse spacings of each line's highest head score among
  slow groups (median gap ≥0.2 s, first in file on ties), within 0.2 ms.
  The parent selected within-line repeatability, so this comparison
  is conditional. Also check equal signs and strictly smaller absolute
  median direction cosine for the later path. For a horizontal array,
  stationary endpoints and a level specular mirror the along-array
  displacement is common and the longer ray divides it by a larger
  length. Motion, tilt and errors can break that ordering. Neither cue
  identifies an animal. Report them separately.
* Predict at least one primary timing success in each of at least two
  non-July dates, with more qualifying minutes overall than for **any**
  fixed phase shift. Otherwise retire that prediction. Count pairs,
  unique files and dates and repeat after omitting each date. Shared
  lines, nearby files and cruises are dependent. No claim about rates
  in unseen encounters. Secondary results cannot rescue a failed test.

## What could this study detect?

No absent response is tested. Measure sensitivity to a constructed
timing copy using the first eligible pair by numeric IDs per non-July
minute. Retain A and replace B by copies with (a,b) = (0.120,0.0005)
and (3,−0.002), each once with no jitter or loss and once with uniform
±700 microsecond jitter and independent 20% loss, seed 2848. Drop
out-of-minute copies, those within 12 ms of any retained A or previously
kept B mark, and report losses of eligibility. Leave the pair's labels
fixed. Refit from scratch. Count large-copy feasibility and held
successes per inserted case and per eligible case. If fewer than 80%
of eligible clean implants pass the held test at either lag, call its
negative result insensitive there. Also plant a curved delay by adding
`0.00005 x²` to the short clean case to expose the affine limit.
None of this measures end-to-end sensitivity of the acoustic detector.

Next test any flagged times on raw waveforms with blind independent
arrival picks, array depth, tow motion, pulse shape, possible bottom
and surface paths and a separate receiver. A negative ceiling excludes
only the stated coverage on these published peaks.
