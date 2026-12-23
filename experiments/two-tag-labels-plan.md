# Plan · Caller labels from arrival time on two simultaneous tags

Frozen before any click was detected in the audio for this question
and before any physics label was compared with a focal flag, a level
or a tool output. Owner: @egbred. Agent: Claude Opus 5.5 wrote this
plan, will implement it and score once. Track ID `[NEW]` until a PR
number exists. Follows [Caller from tag audio](https://github.com/DenisSergeevitch/whales2human/pull/748),
whose wearer labels turned out to be loudness labels.

## Question

Can arrival-time physics on two tags worn at the same time give caller
labels that do not depend on loudness? If so:

1. Are the annotators' `Focal` (wearer) labels right?
2. Does "loudest on this tag = this tag's wearer" hold?
3. How do the caller-from-audio tool and its cues (level, audio IPI,
   spectral centroid) and the table-IPI rule (T-71) score against
   physics labels instead of annotator labels?

This is a measurement of who made a sound. It says nothing about who
heard it.

## Physics

Whale A wears tag a, whale B wears tag b. A click made at source s
reaches tag a at `T + |s − a|/c` and tag b at `T + |s − b|/c` on the
true clock. Each tag adds its own clock, so the recorded difference is

`Δ = t_b − t_a = off(t) + (|s − b| − |s − a|) / c`.

`off(t)` is the clock offset between the two clips and changes slowly
with drift. Write `u = Δ − off(t)`.

- `u > 0` means the source was nearer tag a than tag b in path length;
  `u < 0` nearer tag b. This holds for any source and needs no label.
- By the triangle inequality `|u| ≤ |a − b| / c`. A wearer's own clicks
  are produced in its nose a few metres from its own tag, so they sit
  near the extreme `+` (A) or `−` (B). A third whale lies between,
  unless it is roughly in line beyond one tag.
- If the two whales are close, both extremes approach zero and labels
  become ambiguous. The abstention band below handles this.

So the label-free label is the **side**: a source is on a's side or on
b's side of the perpendicular bisector of the two tags. A focal flag on
tag a for a source on b's side is physically impossible (barring a
geometry where A's head is nearer B's tag than its own, which the
abstention margin is meant to absorb). A source on a's side may still
be a third whale; "own side" is necessary for a wearer, not sufficient.

## Data

[S04](../SOURCES.md#s04-may-recordings), Gubnitsky et al., 20 May 2018:
sw140a clips 2, 3, 15, 16 and all 17 sw140b clips (60 kHz mono FLAC,
byte-identical to the existing manifests) and their first-sheet
worksheets (`Coda size`, `Focal`, `Intensity`, `IPI [ms]`, `ToA`).
Clip start times are not given; clips are aligned only by their content.

- **Which pairs overlap.** Search all 4 × 17 a/b clip pairs (and, as an
  inventory, a/a and b/b pairs) by cross-correlating detected click
  trains over all lags. Known from T-202: a15/b19 (≈ +1.19 s) and
  a16/b21 (≈ −18.28 s). The launch inventory also calls b26 an
  overlapping view; T-202 found no link for it.
- sw143a (23 May) is the only tag that day: no pair. The S07 120 kHz
  stereo block is sw061b only (2 March 2015); 061a/061c and the 2015
  two-tag pairs (090a/b, 091a/b, 119a/b) have no public audio
  ([caller-audio inventory](https://github.com/DenisSergeevitch/whales2human/pull/748)).
  This plan records that inventory; it downloads nothing new.

## Method

### 1 · Clicks (both clips of a pair, no labels)

- Band-pass 2–24 kHz, 4th-order Butterworth, zero phase (as
  `caller_audio.py`). Envelope `|hilbert|`, 0.2 ms moving average.
- Noise per 1 s block = median envelope. Candidate peak: local maximum
  ≥ 8× block noise. Peaks within 10 ms merge into one click cluster
  (multi-pulse structure, P0–P3 at ≈ 3.3 ms).
- **Click time = onset**: the earliest sample in [cluster peak − 12 ms,
  peak] at which the envelope reaches max(6× noise, 0.05× cluster peak).
  This targets the first arrival (P0) on both tags.
- Per click: peak level (dB re full scale, band-passed), clipping flag
  (any raw |sample| ≥ 0.999 within ±5 ms of the peak).

### 2 · Overlap and coarse offset

Click times binned at 5 ms, each bin smoothed ±10 ms, FFT
cross-correlation over all lags. A pair overlaps if the best lag has
≥ 20 coincidences and ≥ 3× the 99.9th percentile of lags more than 5 s
away. Coarse offset `τ0` = best lag.

### 3 · Matching the same click on both tags

- Candidates: a-click i, b-click j with `|t_b − t_a − τ0| ≤ 40 ms`
  (path difference ≤ 60 m).
- Support of a candidate = number of other candidates within ±3 s on
  a's clock whose Δ is within 0.3 ms of its own (the same source moves
  little in 3 s; a wrong pairing has a random Δ in a 80 ms span).
  Accept candidates with support ≥ 3 (≥ 4 consistent clicks).
- Conflicts: each click used once, highest support first.
- **Tracks**: accepted pairs linked when within 3 s and 0.3 ms;
  connected components. **Trains**: pieces of one track with no gap
  over 2 s; at least 4 clicks.
- **Echo screen**: on one tag, a train whose clicks all follow another
  train's clicks by the same lag (0.5–40 ms, ±0.2 ms) with the same
  count is a multipath copy and is dropped.
- **Pulse slip**: if a track splits into two Δ levels separated by the
  local audio IPI (±0.3 ms) for the same clicks, keep the smaller |u|
  (the far tag picked P1 instead of P0). Count these.

### 4 · Clock offset and drift, label-free

- Windows of 20 s, step 5 s, on a's clock. Take the median Δ of each
  train piece in the window. Sort, split at gaps > 0.5 ms; clusters
  with ≥ 8 clicks are supported. If the highest and lowest supported
  clusters differ by ≥ 1.0 ms, the window midpoint is their mean
  (**mode midpoint**). Otherwise the window gives no midpoint.
- `off(t)`: Theil–Sen line through the window midpoints, per clip pair.
  Uncertainty `σ_off(t)`: bootstrap over windows (500 resamples).
- **Label-free checks.** (a) Both clip pairs share the same two tag
  clocks, so their drift slopes (ppm) should agree within uncertainty.
  (b) Residuals of midpoints about the line.
- Sensitivity (reported, not used for the verdict): percentile
  midpoint (mean of the 5th and 95th percentile of click Δ per window)
  and a quadratic fit.

No focal flag, intensity, level or IPI enters steps 1–4.

### 5 · Physics label per unit

Units: (i) **annotated view**: one worksheet row whose marks are matched
to detected clicks on its own tag (onset within 3 ms of `ToA`) that have
an accepted partner on the other tag; needs ≥ 3 such clicks.
(ii) **train**: a detected train (annotated or not). One call heard on
both tags gives two annotated views and one train; counts are reported
per view and per call (train).

`u` = median over the unit's matched clicks of `Δ − off(t)`.
`σ = sqrt(σ_off² + (1.4826·MAD/√n)²)`. **Abstain** when
`|u| < max(3σ, 0.5 ms)` (0.5 ms ≈ 0.75 m of path, a body-geometry
margin). Otherwise side = a if `u > 0`, b if `u < 0`. For an annotated
view on tag X: **own side** if side = X, **other side** otherwise.
Secondary: **extreme band**: `|u| ≥ 0.7 × h(t)`, h(t) the half
separation of the extreme supported clusters in the window.

## Scores (frozen)

All per clip pair and pooled; counts at click, view, call and clip-pair
level; Wilson 95 % intervals (descriptive, units are correlated).

**S1 · Focal flags vs physics.** Table of `Focal` (1/0) × (own side,
other side, abstain) per tag and window. Primary statistic: the
**contradiction rate** `H = #(Focal = 1, other side) / #(Focal = 1, decided)`.

- *Consistent*: H ≤ 5 % with ≥ 20 decided focal views spanning both
  windows.
- *Contradicted*: H ≥ 15 % with the lower Wilson bound > 5 %.
- *Inconclusive*: otherwise, or fewer than 20 decided focal views.

Also reported: own-side rate among `Focal = 0` views, and among focal
own-side views the share in the extreme band.

**S2 · Loudest = wearer.** For trains and annotated views: level
relative to the tag's label-free reference (`f1`, as in
caller-audio: 75th-percentile reference of all its clicks in the
overlap clip). "Loud on X" = `f1 ≥ −3 dB`. Statistic: the contradiction
rate among loud units, `H_L = #(loud on X, other side of X) / #(loud on
X, decided)`, and AUC of `f1` for own side vs other side. Same decision
thresholds as S1 (*holds* ≤ 5 %, *fails* ≥ 15 % with lower bound > 5 %).
Relative level between tags (`f1_a − f1_b`) vs side is reported but is
not a test of the wearer rule (any nearer source is louder).

**S3 · Tool and cues vs physics** (annotated views with a side): the
caller-from-audio tool exactly as frozen there, with the 20 May
predictions from its leave-one-date-out fit (trained on 2015-03-02 and
2018-05-23 only); its decisions (wearer if P ≥ 0.8, other if P ≤ 0.2,
else abstain) against physics own side (positive) / other side
(negative). Also B3 level-only, B2 audio IPI only, B1 table IPI
(T-71), and the `Focal` flag. Report balanced accuracy, hard errors
(says wearer, physics other side) and AUC for each continuous cue
(`f1`, `f2`, `f3`). Per window.

## Controls

- **K1 · Rhythm-preserving decoy match.** Shift all b clicks by
  ±0.73, ±1.71, ±3.29 s and redo steps 3–5. Accepted matches should fall
  by ≥ 90 %; any decoy labels are reported.
- **K2 · Broken link.** Within each window, rotate the sequence of
  physics labels among time-ordered annotated views (all non-zero
  cyclic shifts) and recompute the S1 own-side rate. Preserves label
  counts and calling rhythm; breaks the click-to-label link. Report the
  observed rank.
- **K3 · Wrong offset.** Move `off(t)` by ±h (the median half
  separation) and recompute S1. Shows how much the verdict depends on
  the offset (expected to collapse to one side).
- **K4 · Synthetic.** Two sources with known geometry, drift 30 ppm,
  P0/P1 structure and a weaker far-tag P0: steps 1–5 must recover the
  drift within 5 ppm and the sides with ≥ 95 % accuracy.

## Recount

The decisive counts (S1 and S2 tables) are recounted by a separately
written script that does not reuse the detector: it measures Δ for each
annotated mark by cross-correlating band-passed envelopes on the two
tags (±40 ms around the coarse offset), fits the clock as the
percentile midpoint with a quadratic, and applies the same side rule.
Agreement of labels is reported; disagreements are listed by row
locator.

## Guards

Two windows on one date are not independent encounters; no held-out
date exists. Clipped clicks: results with and without them. Overlapping
sources: units whose clicks scatter (large MAD) abstain via σ. Echoes:
screen above. Sound speed 1500 m/s for path conversions only; labels
use time.

## Strongest rivals

- **Collinear third whale.** A non-tagged whale in line beyond tag a
  sits at a's extreme. Own side cannot separate it from A; only the
  other-side contradictions are decisive. The extreme-band share is
  descriptive.
- **Wrong offset.** If the midpoint is between A and a third whale
  instead of A and B, sides shift. The drift-slope agreement across
  the two clip pairs, the residual scatter and K3 test this.
- **Pulse picks.** A far tag can time P1 instead of P0. This moves u
  outward on both sides and does not change a side, but it biases the
  midpoint if only one side slips. Pulse-slip counts are reported.

## What has already been seen

Wave 0 (`caller-audio`): 22 rhythm links on a15/b19 and a16/b21, their
offsets relative to the window median (−5.15 to +3.14 ms), the louder
tag for each and the focal credits; "louder-tag = earlier-arrival" in
9/9 links of a15/b19 and 6/13 of a16/b21 (nearest-neighbour rule,
no drift model). T-202, T-389 and T-81 report the same 22 links, a
71,443-sample offset for a15/b19, clipping in many loud clicks and the
leading-mark problem. The worksheet focal counts per tag are known. No
click detection beyond annotated marks has been run on these clips. The
22 links are therefore **exploratory** here; everything else (other
annotated rows, unannotated trains, drift) is new measurement on reused
recordings, not a new encounter.

## Stopping rule

Stop with (a) a verdict on S1–S3 that survives K1–K4 and the recount,
(b) a counterexample (e.g., focal views clearly on the other side,
recounted from source locators), or (c) an evidence gap stated
precisely (e.g., too few decided units because the two whales stayed
within the abstention band, or no window with two supported clusters).

## Addendum before scoring (label-free development)

Written after the label-free stages (inventory, matching, clock) were
run and before any physics label was compared with a focal flag, a
level, an intensity or a tool output.

- **Overlap rule changed.** The frozen rule (best lag ≥ 3× the 99.9th
  percentile of far lags) found no overlap at all: the two known pairs
  reach 2.52 (a15/b19, τ0 +1.190 s) and 2.45 (a16/b21, τ0 −18.280 s);
  the best of the other 208 pairs reaches 1.41. The threshold is now
  2.0, which sits in that gap. Only these two pairs overlap; b26
  overlaps no a clip, and no a/a or b/b pair overlaps.
- **Pulse slip** is implemented as: two trains overlapping in time whose
  median u differ by 2.8–3.8 ms; the one with the larger |u| is dropped,
  using a first clock fit, then the clock is refitted.
- **Synthetic control (K4)** passes: drift 29.3 ppm (true 30), sides
  50/50. It also showed that the mode midpoint is biased when the tags
  sit off-axis from the line between the sound sources (1.2 ms there):
  the two extreme clusters are always split correctly, but a third
  source near the midpoint can be mislabelled. This is why only the
  other-side count is decisive.
- **Clock, label-free.** a15/b19: 921 matched click pairs, two
  persistent tracks, drift +19.3 ppm (95 % bootstrap 16–43), midpoint
  residual MAD 0.35 ms, median half separation 2.9 ms. a16/b21: 414
  pairs, mostly short trains, only 9 windows with two clusters, drift
  0 ppm (−87 to +147): the offset is weakly determined there and its
  bootstrap spread enters σ, so more units will abstain. Fitting
  a16/b21 with the a15/b19 drift (same two clocks) is reported as a
  sensitivity, not as the primary.

Information received after the plan was frozen (reviewer R1 via the
coordinator), folded into the reporting without changing any rule:
report how often the louder tag disagrees with the arrival side and
where; compare the tool and level-only at equal abstention (0.2–0.8 on
each model's probability) and with forced decisions; report clipped
views and trains separately (timing here uses the leading-edge onset,
not the peak, so saturation affects level more than time); give
per-file-pair breakdowns.

## After scoring (every attempt kept)

No rule, threshold or unit above was changed to rescue a result.

1. **Attempt 1, the frozen run.** The pulse-slip screen as first
   implemented dropped any two simultaneous trains whose delays differed
   by 2.8–3.8 ms, without checking that they were the same source. It
   removed 265 clicks of the persistent tracks, the a15/b19 drift moved
   to +53.8 ppm (27–120), and the bootstrap offset spread made almost
   every unit abstain: **1 decided annotated view** in both windows. S1,
   S2, S3: inconclusive. Output kept as `attempt1`.
2. **Attempt 2, one change.** The screen only counts candidates (5 and
   3) and keeps all trains, as the plan's own rival analysis says a slip
   moves units outward and does not change a side. Clock as in the
   addendum. Decided annotated views: 8, all in a15/b19; **H = 3/4 focal
   views on the other side**, one window only, so S1 stays
   *inconclusive* by the frozen rule. S2: 4 and 2 decided loud trains
   (inconclusive). S3: 8 decided views, nothing to score (printed for
   completeness). K1: decoys keep 6–13 % of the a15/b19 matches (three
   of six shifts above the 10 % target; regular echolocation trains
   rematch at other shifts) and 0–5 % on a16/b21. K3: moving the offset
   by ±h puts every decided view on one side (0/27 and 21/0), so the
   side labels are set by the offset estimate.
3. **Diagnostics after the score (exploratory).**
   - The two persistent extreme tracks of a15/b19 (u ≈ +2.5 to +2.7 ms
     and −2.9 ms, 52–144 clicks each) are 17–28 dB below each tag's loud
     reference on **both** tags. They are not the wearers' own clicks,
     so the mode midpoint is the midpoint of two other sources and not
     the clock zero. The premise of S1–S3 fails on this date.
   - The three focal-on-a "contradictions" are the three clipped
     both-credited links at 35–45 s. On tag b the detector's onset is
     2.75–2.94 ms earlier than the annotators' marks and the recount's
     leading edge, about one pulse interval: with the recount timing they
     fall on a's side. They are not robust.
   - An offset-free contrast was added: for two calls X and Y in the
     same window, D = u_X − u_Y (the offset cancels; drift is corrected
     with the fitted slope). If X is A's call and Y is B's, D > 0 unless
     the whales are closer than their nose-to-tag distances.
4. **Recount.** The planned envelope cross-correlation recount was
   written and **rejected**: the same call read from the two tags gave
   delays up to 35 ms apart (envelopes differ too much between
   receivers, as T-202 found for spectra). It is kept outside the
   repository. The replacement uses only calls annotated on both tags
   (22 rhythm links) and times each mark by its leading edge on its own
   tag, so no cross-tag matching is involved. It agrees with the
   detector within 0.5 ms on 15 of the 19 links both measure (median
   |difference| 0.04 ms); the four disagreements are the three clipped
   links above (one pulse interval) and one uncredited link (6.7 ms,
   another source).
5. **Information received after the freeze** (reviewer R2): DominicaCodas
   IDN labels cannot be compared here (no 2018 rows); timing controls
   should not land on the same click train, which is what the residual
   a15/b19 decoy matches do.
6. **Inventory recheck (label-free, after scoring).** Delay-consistent
   matching at the best lag of the 16 highest-scoring a/b clip pairs:
   only a15/b19 (921 accepted pairs; decoys 64–117) and a16/b21 (414;
   0–19) stand out. The next candidate, a3/b8 (τ0 +1.26 s, 41 pairs
   against 12–18 for decoys), has scattered delays and no rhythm link
   between its worksheets, so it is not counted as an overlap.
7. **Level reference, corrected after the maintainer's review
   (2026-12-22, post hoc).** Deviation from the plan: S2 above says
   `f1` is relative to the "75th-percentile reference of all its
   clicks in the overlap clip", "as in caller-audio" (whose own
   reference is the top quartile of annotated codas on each tag), but
   `label_pair` set 0 dB at the median of the top quartile
   of matched-train levels on each tag (−31.7 and −25.0 dBFS on a15 and
   b19, −14.9 and −12.6 on a16 and b21). Neither is the wearer's level.
   The plan's wording gives −35.3, −34.2, −32.3 and −26.2 dBFS, while
   the codas credited to each tag's wearer (`Focal` = 1) sit at +0.3,
   −2.1, 0.0 and −0.4 dBFS (median; 23 of 45 have a clipped click). Item 3
   called the frozen reference the tag's "loud reference", and the page
   called it "wearer level". Measured from the credited codas, the long
   a15/b19 tracks are 48.6–55.2 dB below on tag a and 42.2–51.4 dB on
   tag b, not 17–28 dB. The small extreme trains are 34 dB (a, +6.9 and
   +7.2 ms) and 24 dB (b, −11.3 ms) below. S2 was rescored with `f1`
   relative to the credited codas, a post hoc change. Loud decided
   trains: 1 on a (the clipped link at 38.5–39.9 s, other side, 1/1)
   and 0 on b, so S2 is inconclusive against that reference. Under the
   plan's wording, tag a reads 3/11 on the other side, the frozen
   "fails" outcome, and tag b 3/7 (fewer than 10 decided). That is the
   plan's result as written and is recorded. Those three trains are
   that clipped link and two trains 35 and 38 dB below the credited
   codas, so it is not read as evidence against "loudest = wearer".
   The frozen 1/4 and
   0/2 stay in the score output and are superseded. `--stage levels`
   prints all three references and each S2 version. It does not
   change the score stage, whose output is byte-identical. S3 and the
   pulse intervals rest on open #748 and are marked provisional on it.
8. **#748 merged (2026-12-22, wording only).** [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
   was merged on 2026-12-22, and its [replay](README.md#caller-from-tag-audio)
   writes the same `views.csv` (SHA-256 prefix `947bf8b2`) that S3 and the
   pulse intervals read, so they are no longer provisional. Item 7 is kept
   as written; no rule, unit or number changed
   ([#1238](https://github.com/DenisSergeevitch/whales2human/pull/1238)).
