# A third buoy checks the beat and exposes a one-step mismatch

T-4664 · [#4664](https://github.com/DenisSergeevitch/whales2human/pull/4664) · @Serouce with OpenAI Codex · 29 December 2026 · exploratory measurement audit

**Use the other recorder to choose where to inspect a gap. Check travel
time before trusting the link.** On eleven four-minute excerpts in
northern Norway, the [Blake rule](https://github.com/DenisSergeevitch/whales2human/pull/4624)
pointed to a coherent pulse in **38 of 41** selected detector gaps.
The best alternative found **23**. A third buoy could adjudicate just
two of those hits and halfway also matched both. In eight further
excerpts the score was **9 of 12 vs 7**, too few for a separate
verdict. One additional gap had a D match. The ordinary detector
[recovered that pulse](#the-same-pulse-crosses-the-gate) when its
noise window shifted by half a second. Automatic repair of click
lists remains untested.

[Plan and decisions](../../experiments/third-buoy/plan.md) ·
[Data, code and checks](../../experiments/third-buoy/) ·
[Listener guide](listener-summary.md)

## How a wrong link can pass twice

At 144.448 s into the Dec 19 excerpt, buoy A has an ordinary mark.
Two separately unique links use that very mark. The next bounding
mark on A differs by 185 samples between them, so they have different
bracket keys. The two candidate middles on B are consecutive members
of one accepted sequence, **763.125 ms apart**.

| B sample paired with A sample 2,311,168 | A–B delay | Buoy separation | Largest direct delay at 1,468 m/s |
|---:|---:|---:|---:|
| 2,312,191 | 63.94 ms | 132.48 m | 90.25 ms |
| 2,324,401 | 827.06 ms | 132.58 m | 90.31 ms |

For one emission, the difference of straight-line distances to two
sensors cannot exceed their separation. The second row would require
a difference of **1,214 m**. Even the four outside delays, 815.06 to
820.88 ms, violate the bound by over a kilometre. Yet each is within
6 ms of the anchor delay. This wrong match survives in **both**
transfer directions. It illustrates the competing rhythms in
[@alitsvin's delay test](../../experiments/id-buoycontest/README.md)
with measured times and positions.

Take the wrong link from A to B. Projecting A gives B sample 2,324,291.
The third buoy D, matched on flanks alone, projects to 2,324,293.
They agree to **0.125 ms**. Both use the same wrong B bracket and
miss the measured B mark by more than 6 ms. Two close estimates can
share the same error. The earlier B mark passes the spacing check.
That fact alone cannot identify the sound.

[All three rows](../../experiments/third-buoy/visible.csv) share D
sample 2,313,589. [Recheck the bound](../../experiments/third-buoy/separation.py)
using [S09](../../SOURCES.md#s09-whalesonic) tracks. The nominal model
assumes straight paths and a common speed. Sensor motion, timing error
and refraction matter near the boundary. Different paths, different
sources and an index error remain distinct possibilities.

## Real gaps on new instruments

Jörg Rychen and colleagues' [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140)
recorders drift, have closer microphones than Blake, and supply
calibrated pressure at 100 kHz. We kept the 16 kHz timing test after
a fixed rate and geometry conversion. We used every fully instrumented
non-calibration excerpt in [#2110's panel](../../experiments/s09_wideband_fetch.py)
without a reported fault in the interval. No shared audio with Blake.
Other teams have used these dates. No training, reserved animals or
claims about a particular species.

One buoy supplies five marks. Match the four outside times on a second
buoy. If there is no ordinary mark in the middle in the same direction,
use the first buoy's fraction of the interval to predict where to search.
Each method gets ±4 ms. Three aligned channels choose a peak and the
fourth must agree. This is a retrospective check after the sequence
continues. A peak could be an echo or another source.

Among A, B and C we found 1,563 witness sequences, each tried on two
targets. Of 954 candidate links, 630 were unique within a direction.
Dropping 96 repeated target brackets leaves 534. Abstain on 113 crowded
middles, keep 380 with one ordinary mark for comparison and inspect the
41 gaps. Shifting the witness search by −5 or +5 s left only 10 or 11
links after the same collapse. Day here means UTC recording date.

| Date | Gaps | Projection | Local tempo | Halfway | Mirror | Single D marks in gaps | Visible controls with one D mark |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec 18 | 8 | 8 | 5 | 5 | 3 | 1 | 24 |
| Dec 19 | 2 | 2 | 1 | 0 | 0 | 0 | 10 |
| Dec 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Dec 28 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Dec 29 | 15 | 12 | 7 | 6 | 1 | 1 | 15 |
| Jan 1 | 3 | 3 | 3 | 2 | 1 | 0 | 0 |
| Jan 2 | 3 | 3 | 2 | 1 | 1 | 0 | 4 |
| Jan 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Jan 5 | 5 | 5 | 2 | 2 | 1 | 0 | 0 |
| Jan 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Jan 11 | 5 | 5 | 3 | 2 | 1 | 0 | 0 |
| **Total** | **41** | **38** | **23** | **18** | **8** | **2** | **53** |

**Transfer passed.** Gain 36.6 percentage points over the best pooled
alternative, 16 wins, 24 ties and one loss against local tempo. Deleting
each date left 33.3–39.5 points. The descriptive 95% resampling ranges
were 27.0–47.2 points by date and 27.3–48.0 grouping adjacent dates.
Only seven dates contributed gaps. Days can share animals and conditions.
All three misses were on Dec 29. At C sample 3,176,623 the aligned power
was only 3.29 times background and the weakest side correlation 0.053.
All three alternatives hit. [Case table](../../experiments/third-buoy/gaps.csv).

* A, B, C targets gave 16/16, 11/12 and 11/13 vs 10, 6 and 7 hits
  from local tempo. On the 24 gaps where the two windows for projection
  and halfway were disjoint the four methods in table order gave
  22, 13, 6 and 0. Probing 120 ms early or late gave 2 and 1 of 41.
  Reversing the direction gave zero.
* Keeping every witness gave 41 vs 25 hits in 44 views. No retained
  searches for the projected time overlapped on the same target.
  Requiring no ordinary mark in any direction near any main prediction
  left 31 vs 18 hits in 34 gaps. Moving the noise boundary recovered
  none. Shortening detector spacing recovered nine. The other 32 gaps
  still gave 29 vs 17.
* Only **one of the 38 hits** had its entire search below or at the
  detector's original power threshold. A detector gap need not be
  quiet. The test uses different power and agreement criteria.

## What the third buoy actually verified

We [locked the A/B/C results](https://github.com/Serouce/whales2human/commit/dd91545e7078b77f7fb5f8f43a795b0ebc0da0cd)
before extracting D marks. The D pass had only D audio and the four
outside times at the target. One ordinary D mark between the flanks
supplies an independent time, mapped back by the same fraction rule.

**Gap check inconclusive.** D had no four-flank link for 36 of 41
gaps. Among five links, two had no middle mark, one had several and
two had one. Neither shifted search linked any. Both single cases were
B to A, on Dec 18 and Dec 29. The prediction was 0 and 0.125 ms from
the D estimate. The selected A peak was 0.125 and 0.0625 ms away.
Halfway also passed both 4 ms tests. The intervals were too regular
to separate the methods. Only **2 of 38** hits got this extra check,
far below the required 20. [All outcomes](../../experiments/third-buoy/matches.csv).

**Visible positive control passed, chosen after those two ties.**
We knew 379 of 380 visible cases passed the projected waveform test
and 365 had an ordinary mark near the projection. We then
[specified](https://github.com/Serouce/whales2human/commit/ca040134b6be2830ad5306a082bfe7e11d07e935)
a separate check using the visible cases regardless of those outcomes.
Keep the existence of the T mark, withhold its time when matching,
then ask whether the prediction agrees with **both** ordinary times.

D yielded 70 unique links vs 2 and 1 shifted. Of the 380 cases, 306
lacked a link, four were ambiguous, one had no D middle, 16 had several
and 53 had one on four dates. Against D alone the prediction scored
52/53 vs 14 for local tempo. Against both it scored **50/53 vs 11**
for local tempo, 9 halfway and 9 mirrored. On disjoint windows it won
19/19 vs 4. Removing a date left 68.4–76.7 points of gain. Whole-date
resampling gave 54.5–79.3 points, adjacent groups 50–78.9. Reuse matters.
The 53 cases contain just **27 distinct D marks**, giving 25 vs 6
when each counts once. A visible mark on three buoys is a much easier
case than an apparent gap.

The distance check on the visible controls came **after** these scores.
With 20 m allowance the two reversed links in the Dec 19 example were
the only visible flags among 380. None of the 41 gaps was flagged.
Without the allowance two gap pairs exceeded the nominal bound by
under 0.4 m, and two of five triples exceeded it by up to 5.8 m.
Keeping only physically admissible flanks leaves 50 vs 10 joint timing
matches in 51 visible cases. The remaining miss is instructive.
At C sample 2,678,484 the projection and mapped D time agreed exactly,
but the C mark came 12.375 ms later. The distance check cannot resolve
all paths.

## Eight further excerpts

The two D comparisons triggered the [fixed supplement](../../experiments/third-buoy/plan.md).
We used eight disjoint four-minute intervals from @meowfield's
[#1469](../../experiments/s09-3of4-pace-slices.tsv). Six dates repeat.
The closest starts are 12 minutes apart. Animals and conditions may
repeat. We [locked the new pairs](https://github.com/Serouce/whales2human/commit/9dd18a3343c5f769793be23c0702449a3c23b924)
before running D with just the four target flanks. No pooling.

The 631 sequences produced 130 links, 122 unique within a direction,
115 after collapsing the witnesses. The two shifted searches left three
and zero. Of the 115, 25 were crowded and 78 had one ordinary mark.
The projection found a pulse in 77 of those 78 and predicted the mark
within 4 ms in 73. That left just 12 [gaps](../../experiments/third-buoy/supplement/gaps.csv).

| Date | Gaps | Projection | Local tempo | Halfway | Mirror | Single D marks in gaps | Visible controls with one D mark |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec 7 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Dec 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Dec 24 | 1 | 0 | 0 | 0 | 0 | 0 | 2 |
| Dec 29 | 6 | 4 | 4 | 3 | 3 | 0 | 0 |
| Jan 2 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| Jan 4 | 2 | 2 | 1 | 1 | 1 | 1 | 2 |
| Jan 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Jan 11 | 2 | 2 | 1 | 1 | 1 | 0 | 0 |
| **Total** | **12** | **9** | **7** | **5** | **5** | **1** | **10** |

**Transfer inconclusive.** The margin shrank to 16.7 points, four
wins, six ties and two losses against local tempo. Removing one date
left 10–33.3 points. Whole-date resampling gave 0–45.5 points. No
adjacent dates here. Just nine file directions and 12 gaps against
minima of ten and 40. A, B and C contributed 4/5, 1/2 and 4/5 hits
vs 4, 2 and 1. The advantage fails on two targets.

* On disjoint searches the score was 7 vs 5 in ten. Moving 120 ms
  either way gave two hits each in 12. Reversing direction gave none.
  Keeping every witness gave 11 vs 9 in 15. No retained projected
  windows overlapped. Requiring clear windows left 8 vs 6 in 11.
* Both hits wholly below the power gate reappeared with shifted
  noise boundaries. Two other hits reappeared with shorter spacing.
  **The remaining eight gave 5 vs 6.** The entire net lead came from
  gaps sensitive to the detector settings. On Dec 24 the probe failed
  even with power 620 times background. Its weakest side correlation
  was negative.

**Third buoy inconclusive.** Eleven gaps had no D link. One had
a single D mark. Neither shift had a link. Removing Jan 4 removes
the only comparison. The [visible control](../../experiments/third-buoy/supplement/visible.csv)
also fell short of 20 cases on four dates. Of 78, 66 had no link,
two had crowded D middles and ten on three dates had one. No shifted
links. The joint score was 10/10 vs 3 for local tempo and zero for
halfway and mirror. It was 7 vs 3 on disjoint windows and 5 vs 1
counting each D mark once. Dropping a date left 62.5–75 points,
resampling gave 50–100. The gap mark on D appears in two of these
controls. The Dec 18 gap mark also appears twice among the main
controls.

### The same pulse crosses the gate

On Jan 4 the retained A sequence predicted C sample **2,195,326**.
The unused second witness B predicted **2,195,327**. Both probes
picked **2,195,327**. The D mark projected to **2,195,329**, just
0.125 ms from the peak. Local tempo missed the D time by 8.31 ms,
halfway by 9.81 and mirror by 19.38. Only the projection passed the
4 ms timing test. All six pairwise delays fit the nominal spacing
at all five times. Even here both 120 ms probes found other pulses.
A waveform hit alone does not select the beat.

We [inspected this case](../../experiments/third-buoy/case.py) after
scoring. On the unchanged C waveform the ordinary four-channel power
peaked at **14.979** times the background from seconds 137–138,
just below the 15-fold gate. Starting the noise window half a second
earlier gave **16.333**. The resulting 12.13 dB also cleared the
11.8 dB cut. The ordinary detector then marked the exact same sample.
One apparent pause depends on where a software window begins. This
case was selected because D linked. It gives no frequency estimate.

### A second way for two estimates to agree

In the Dec 29 supplement, B and C predicted A samples 2,950,950
and 2,950,949. Both probes missed. The surrounding times exceed the
direct-path bound by up to **1,604 m** for A–B and **1,414 m** for
A–C. All three alternatives found pulses there. This was the only
flagged retained gap. A visible pair on Dec 24 also exceeded the
allowance. Neither had a D link. Keeping only admissible flanks gives
9 vs 6 in 11 gaps and the same 10 vs 3 visible joint matches. Those
diagnostics leave the published scores and decisions unchanged.

### Can one point explain four arrivals?

In two of the three gaps with a single D mark we also had a second
witness. After inspecting the Jan 4 example we checked the **actual
arrival times** on all four buoys at once, including the measured
target peak. An admissible delay for each pair is necessary but
insufficient. [Joint check and independent arithmetic](../../experiments/third-buoy/README.md#can-the-four-times-come-from-one-point).

Neither middle had an exact common point in the nominal straight-path
model. Neither did any of their eight flanking sets. But the discrepancies
were small. At a fitted point the worst error among the six delays
was **0.24 ms** on Dec 18 and **0.55 ms** on Jan 4. Even the flanks
were within 0.50 ms at their own fitted points. We adjusted no arrival
time. This gives examples of approximate consistency, with no error
model to separate geometry, propagation and picking errors. There
is no test here that one animal produced the sequence.

## What to try next

On new synchronized encounters, reject impossible travel times **before**
resolving competing links. Get independent judgments of actual omissions,
returns and verified pauses, blind to all projections. Measure false
insertions as well as hits before changing any mark used to score a
[listener's pause](listener-summary.md).
