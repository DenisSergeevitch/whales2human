# Can the nearest distinct direction predict a change in click pace?

23 Dec 2026 02:57 UTC. Acquisition in progress. No paired paces
examined. Local, exploratory on #1857 development files only.
[Source notes](data.md). Related questions: #1171 compared beat,
following and convergence in Hawaii. #1255 reports little synchrony
of detrended pace on ADEON; #1545 notes poorly resolved propagation
for fast responses. #1858 shows single-channel attribution decays
over 5–60 seconds. This test asks whether one of *two competing
directions* better predicts a third's subsequent change, controlling
scene rhythm. These are regular search clicks, not social codas.
Only receiver times. No propagation model, range, source identity,
claim about hearing or causal transfer. Nearby *angles* can be
far apart in space. A common change in prey, dive stage, measurement
quality or direction mixing is plausible.

## Reconstruction and eligibility

Use manifest in #1857 at c40e0cf23139af78eca6f34fe0b5c036086f491b.
As in extract.py per #1152, #1524, #1545, #1857. NOAA FLAC MD5,
4 channels, 16 kHz same instrument. No combining files. Process only
its dev list. Retrospectively eligible recordings have two overlapping
echo=no spans at least 60 s in common, as in data.md. Use #1857
echo=no tracks. Reject clipped peaks per #1152. Filter repeats
<=30 ms after predecessor after directional chaining and before
any forecast (#1171). Whole-file detection quality, track length,
spectrum and echo decisions can see later samples. This is a
conditional analysis of supplied chains. No feature uses a file-wide
pace estimate. Also check with no whole-track cuts in selected files.

Group dates at same site into encounters by chains of <=2 calendar
days using ALL listed station dates (including metadata only, as
in #1857). Sites BLE and SAV. Give each encounter equal weight,
also report station, recorder, day, event and deletion of largest
event. No individual exclusions possible. No pooling sites as
independent animals.

Clock t=60,80,100,... seconds with t+22 <= file duration. At t+.25
allow for detector look-ahead (local peaks ±8 ms and 128-sample
direction window; .25 s is a conservative frame allowance). For each
track take windows [t−40,t−20), [t−20,t), and future [t+2,t+22).
Only gaps with both endpoints in that window. Among gaps in [.30,2]
seconds inclusive take the median m, then median p of gaps in
[.75m,1.25m] also in the original range. Require at least 10 retained
gaps and >=.60 of *all* gaps retained. Pace log(p). Variability median
absolute deviation of retained log gaps. Direction normalized component
median of all clicks in window; require median angular error <=2 degrees.
Also store median dB level, median spectral ratio mid/high, retained
fraction, click count. Angle by arccosine of clipped dot, degrees.

A B C each qualify in both past windows. Primary B is any eligible
target. Require angular drift of each track between the two <=10°.
With B fixed, eligible peers have separation >=20° from B in both
windows. Choose A nearest by recent direction, ties lower published
train index. Choose C farthest by recent separation to B, ties lower
index, among remaining peers separated by >=20° from A both windows.
Require separation to B at least 10° larger than A's in recent window.
If no C record the A B opportunity but do not score it as a triple.
Select all using history alone. A and C need no future marks. B
future failure is missing, never interpreted as stopping. Response
Y = future log pace B − recent log pace B. Input change X = recent
minus earlier log pace. Expect a positive slope on X(A)−X(C).
Convergence, an earlier change in B and shared activity are rivals.

## Locked comparison

In leave-one-encounter-out folds, fit ridge least squares to Y with
an unpenalized intercept, training means and population std (sd
below 1e−8 replaced by 1), row weights total one per encounter
renormalized to overall mean one, penalty 10 times sum squared
standardized slopes. Within encounter each forecast weighs equally.
Controls:
- Hold pace (Y=0).
- Own: recent B log pace and change, and recent and change of
  variability, fraction, number of clicks, level, spectral ratio
  and elevation (asin z in degrees); B drift and t/file duration.
- Scene S adds number of eligible histories including B, mean
  across other eligible histories of recent log pace and X, and
  A and C individually for recent log pace, fraction, level,
  spectral ratio, absolute angular distance to B and drift. Include
  (X(A)+X(C))/2. No separate signed changes yet.
- J holds S logits (continuous prediction) fixed. Add beta times
  X(A)−X(C) without intercept, beta = weighted slope of training
  residuals on contrast with penalty .05 times its weighted sum of
  squares (divide unpenalized slope by 1.05; zero if no variation).
  K and L use X(A) or X(C) alone with same update.

Primary mean absolute error. Also RMS. Expect J better than S, hold,
own and L, K better than L, positive slopes in all folds and positive
J gain on both sites, after every encounter deletion and in a
chronological check trained on 2018, testing 2019 onwards when both
have support (exclude encounters straddling split). Require J gain
greater than 975/999 random exchanges of A and C changes (one common
sign per file, refit only offset, same sign across folds; files
sorted, default_rng(1857)). Also one sign per encounter. They preserve
unordered inputs but the other covariates can distinguish A and C, so
treat as stress tests. Also check X(A) from t−60 to t−20 instead of
t−40 to t on common eligibility. A positive result needs time locality.

Before scoring report historical choices and missing targets per
event, X variation, effective sample concentrations and worst cases.
Require >=10 encounters with >=10 disjoint forecasts (greedy in time,
one B at a time per file, t difference >=62 s), both sites >=3 such
encounters, largest encounter <40% raw cases. If insufficient, estimate
detection in simulations at beta .1 holding histories fixed. Even
passing these screens is not independent confirmation.

## Checks

- Rerun requiring nearest separation >=30° and in another check
  recent level >=20 dB for A B C. Omit tilt-uncertain BLE3 as
  another sensitivity. Exclude triples with either A-B, A-C, B-C
  having at least 20% of sparser past clicks in one 5 ms sliding
  lag band within ±3 s over the past 40 s (zero drift in addition
  to #1857 full-screen drift check).
- Test whether the contrast helps predict missing B outcome by
  identical linear probability regression on all choices. Show
  all-pair sample with just two directions separately as descriptive.
- Cross-check history by rebuilding tracks incrementally from truncated
  click lists without minimum track length, spectrum and echo filters.
  Require >=18 past clicks and >=6 dB median spectral ratio on that
  track through t only. Track selection can be rechecked with a
  strictly past echo screen. Compare in preselected recordings.
- Independent reconstruction from .npz by a second implementation.
  Document any rule needing clarification before affected scores.
