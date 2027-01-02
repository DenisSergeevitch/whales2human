# Can one fragmented echo path carry the whole contrast?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The question

[@Tenischev's #4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)
found more increasing echo delay after a selected call. Removing the
longest sinking line and nearby pieces missed the planned threshold.
A broken line can still be one source. Conversely, joining segments
through neighboring detections can connect incompatible paths.
How much of the measured contrast **could** one path per encounter
carry if we permit missing stretches and changes of fitted line?

All encounters and raw direction results are familiar. I have seen
[#4386 and its rules](https://github.com/Tenischev/whales2human/blob/0211a3a4839a1d5dd1bd859148c96f50f91bc90d/experiments/group-turns/plan.md),
[@alitsvin's #4387](https://github.com/DenisSergeevitch/whales2human/pull/4387),
[#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010),
[#4358](https://github.com/DenisSergeevitch/whales2human/pull/4358)
and the time-reflection results of our
[#4397](https://github.com/DenisSergeevitch/whales2human/pull/4397).
I have not optimized contributions or scored compatible paths.
This is a deterministic audit of source attribution, no independent
encounters or new behavior forecast. A caller could itself move.
Its identity, receivers, direct paths, surface motion, source
continuity and biological reaction are all unverified.

## Frozen panel

Use the new encounters, pieces and moments CSVs at
[revision 8e0bf6e](https://github.com/Tenischev/whales2human/tree/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns/new)
with [pinned hashes](https://github.com/alitsvin/whales2human/blob/9da9740f15fd3b2090e1d6e1416e5451dbb0d892/experiments/gulf-phase/inputs.sha256).
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and Woods Hole Oceanographic Institution via
[NOAA NCEI, 2023](https://doi.org/10.25921/5zsb-7z22). No source
reconstruction or new audio. As checked earlier, require all 73,
no holes, no S9 recording interval reaching 2 April 2020
([#2700](https://github.com/DenisSergeevitch/whales2human/pull/2700)).
At each chosen call midpoint the recording runs from −4080 to
4320 s. Use all 27 whole moments per encounter. These are zero,
−48 through −15 and +15 through +54 minutes every three minutes.
Every piece in the table comes from the parent's score cutoff.
Retain all, no additional score or visibility filter.

For moment z use pieces centered strictly more than 360 s and at
most 1080 s after z. Let s_i be +1 for slope ≥ 0.3 ms/s, −1 for
slope ≤ −0.3, else zero. With n_z pieces, net is their sum of
s_i divided by n_z+3. Verify the three counts for each moment.
The contrast per encounter is the net at zero minus the average
net of the 26 controls. Take the unweighted encounter average D.

## One candidate source

A nonnegative continuous delay y(t) in ms, indexed by time at the
recorder in s, has |y(t)−y(u)| ≤ L |t−u|. Use a single y over
the **entire** encounter, separately for each encounter. To claim
piece i with center t_i, delay d_i and slope m_i, the curve must
stay within ε ms of d_i + m_i(t−t_i) throughout the closed interval
[t_i−30, t_i+30]. Use the reported decimal values as exact inputs.
The candidate may skip arbitrary pieces, even inside its band, and
need not account for anything else. No continuity of velocity, depth,
range, call schedule, caller position or limit on concurrent arrivals
beyond this scalar rule. Another animal could share this same path.

Primary ε = 14 ms borrows the line-link tolerance of #4386 to set
a comparison scale. Its use throughout a minute is a new scenario,
not an error calibration. Repeat at ε = 0 and, separately, with
only the center of each piece constrained at ε = 14 ms.

For fixed sound speed c, a stationary recorder, flat fixed reflecting
surface and source speed bounded by v < c, both geometric distances
vary at most v per second of emission time. For a direct-arrival
clock, L = 2000v/(c−v) ms/s is a necessary bound. Use c = 1450 m/s
as a working scenario and v = 2 m/s as in the swimming example of
#4386, hence L = 500/181. We test scalar paths under this bound.
Passing it does not construct an acoustic source. Missed or wrongly
assigned arrivals and moving reflectors can violate this description.

## Predictions and score

Hold every denominator fixed. Each piece i carries signed contribution

    s_i [ I(i in zero)/(n_0+3)
          − (1/26) sum over controls containing i of 1/(n_z+3) ].

A piece can enter several controls but is assigned only once.
Maximize the sum carried by one permitted curve. The remainder is
D minus the mean of these maxima. This asks which source could carry
the **original statistic**. It differs from removing records before
renormalizing.

* Predict a nonpositive remainder at the primary L and ε. Require
  this also on deletion of each single connected calendar group.
  Group by any UTC date shared by the full recording intervals,
  joining transitively. The clock field is Unix time of the midpoint.
  If one remainder is strictly positive, retire the prediction.
  Report deletion ranges for these groups and for deployments, their
  largest sizes, direction counts and uncertainty from the calendar
  group sensitivity. No fitted threshold, statistical test of whale
  behavior or independent-sample interpretation.
* At primary ε find the **least** L ≥ 0 giving nonpositive remainder
  on all 73 together, if feasible. Check both that value and its
  immediate predecessor among the distinct compatibility changes.
  Report 1450 L/(2000+L) as the corresponding speed parameter.
  A zero boundary or no finite solution is informative.
* Diagnostic with controls fixed. Minimize the **renormalized** net
  at the call after deleting any subset carried by a permitted curve
  from that window alone. Retain the +3. Compare to the original
  control average. Controls do not overlap this window. Run at
  primary L for both ε choices and the centers-only scenario.
  This asymmetric stress test can erase a contrast without supplying
  an unbiased estimate of what the other animals did.

## Verification

Proposed route before scoring. A lower endpoint of one allowed band at
one time must not exceed any upper endpoint plus L times the elapsed
time. Prove sufficiency by constructing a curve. Check individual
segments and pairs using the corners on either side of equal time.
Reduce the problem to a maximum-weight compatible subset. Recheck
each chosen subset with a constructed path on all relevant knots.
Use exact arithmetic for all claimed bounds and signs. Check optimum
weights or bounds independently by a second solver and enumerate small
synthetic cases. If exact optimization fails, retain rigorous bounds and
report unresolved comparisons. Store no trajectory, field row, identity
or recording in the contribution.
