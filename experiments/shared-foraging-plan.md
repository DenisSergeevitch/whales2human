# Do recent feeding buzzes predict another whale's next buzz minute?

@vezmenov · exploratory · 2026-12-20

[#89](https://github.com/DenisSergeevitch/whales2human/pull/89)
found one eligible exposure in an external stimulus test. There is
another opportunity in that source. Three sperm whales carried
separate DTAGs at overlapping times in Norway on 18 July 2005.
At a minute boundary on one tag B, does knowing whether other
whales A recently made rapid terminal click series help predict
a marked buzz in B's next minute? Expect positive association,
especially if whales encounter the same feeding opportunities.
The main rival is persistent dive phase or shared changes in prey,
light and incidental sonar. Buzzes are proxies for capture attempts.
Neither success nor acoustic contact follows. See also
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
on short-term vocal timing and [T01](../theories/current/dive-intention.md).

## Prior knowledge and split

Use [Isojunno et al.](https://doi.org/10.1890/15-0040),
[Dryad](https://doi.org/10.5061/dryad.241m4) CC0,
[Zenodo copy](https://zenodo.org/records/5014421)
SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.
[Teloni et al., Table 1](https://doi.org/10.1016/j.jembe.2007.10.010)
gives the three tag-on UTC times. The three IDs match dates and
durations. Treat them as one deployment day through midnight.
No coda launch inputs or previously scored F04 dates.

Seen #89 including pooled exposure outcomes, headers, the first
record, tag counts, timing and exposure windows, coverage of depth,
effort and level fields, training buzz prevalence and the 2008
paper including published dive and buzz totals. No aligned buzz
outcomes or forecasts inspected. Check timing without optimizing
on whale behavior. Use only observed exposure fields as clock
diagnostics. Retain all three whales even where sonar is absent.

Fit only on the **other nine deployments**, in 2005 and 2008–2010.
No overlap by recording day. Retrospective transfer, not a calendar
backtest. No score-driven selection. Use the three 199 tags together
once. Test opportunities are repeated observations, not replications.

## Clock and eligibility

- Seconds from tag-on rounded to seconds plus 13:05:47 for 199a,
  14:43:15 for b and 16:57:12 for c. At B time t predict the
  binary buzz field of [t,t+60). Require ten preceding complete
  minutes on B and on each A before each predictor minute.
  Both A tags must have two consecutive full minutes, the latest
  ending at or before t−60 s and after t−120 s. No overlap with
  target. Score once per B minute. Drop incomplete inputs,
  never interpret a missing row as quiet. No use of state labels
  or same-minute buzz, effort or exposure in features.
- Use current depth at the start of the minute, change from one
  and three minutes earlier, absolute one-minute change,
  indicators for ≥50, ≥200 and ≥600 m, log(1 + previous ODBA),
  mean log(1 + ODBA) in last three minutes, fraction of previous
  ten minutes with a non-Baseline experiment designation,
  indicator of any positive RL in those ten, and prior buzz:
  last one, fractions over three and ten minutes. Missing RL
  makes that ten-minute history unavailable. Fit logistic regression
  with training means and population SDs, leave constants at zero,
  free intercept, sum log loss plus 5 times squared slopes.
  Measure B's prior buzz contribution by refitting without these
  three fields as a sensitivity check on predictability.
- For each A compute the expected buzz probability at each of
  those two earlier minute starts using the **same frozen model**.
  Take z, the mean of the four observed minus predicted indicators.
  Forecast F by adding 0.5 z to B's log odds. The baseline C is
  B's model without that update. This asks if even unexpected
  feeding activity on the other tags helps. Compare adding −0.5 z
  and adding 0.5 times the mean predicted A probability centered
  on training prevalence (shared activity alone). Also apply the
  z update to this shared forecast. Require an improvement in
  both comparisons. No coefficient fit on synchronized records.

## Challenges and decision

- Score Brier error, lower better, equally over recipients then
  over their minutes. Report log loss, target counts, cue vs no
  cue, errors, false alarms at .5, individual and per-hour
  breakdown. Delete each B, donor (average remaining A) and
  UTC hour in turn. Use a separate comparison with only B minutes
  with no buzz in the preceding three to challenge continuation.
  Also require no positive RL on any tag in the preceding ten
  complete minutes and separately shift the A clock by ±60 s
  (nominal eligibility fixed except boundaries). Compare an older
  A signal 10 minutes back, and a time-reversed diagnostic starting
  at least one minute after the target, never a forecast.
- Rotate each donor's full residual series of predictor minutes
  within tag by independently drawn integer offsets including zero
  (999 draws, Python Random seed 94, sorted tag order). Use the
  same shift for a given A across recipients. Keep B and all
  baseline histories fixed. Add-one upper tail on C minus F.
  Circular shifts can break trends and use later outcomes. No
  population-level inference from one day.
- Require ≥300 eligible minutes per B, ≥20 positive outcomes and
  ≥30 cue minutes (any A buzz) per B. Candidate if C minus F
  ≥.001, positive on all three recipients, Brier better than
  shared and opposite, residual helps atop shared, better than
  older and future, positive after each deletion, on quiet,
  sonar-free and shifted comparisons, and tail ≤.05. Adequate
  coverage but nonpositive overall gain fails this update on
  this day. Other misses inconclusive. Another independent
  multi-tag day is required for biological replication. Verify
  timing and forecasts separately. Preserve all failures.

## Data inventory before scoring

Two training records have holes. In sw10_149a seconds since tag-on
jump 44700→49800 (84 missing minutes), sw10_150a 40740→41520
(12 missing). This qualifies the no-gap statement in #89's PR
description. Its eligibility function already checks for individual
missing minutes. Do not bridge either gap. One sw08_152a RL is
missing. All target-tag timestamps are continuous. UTC hours extend
past 23. Compare each alternative time window on its intersection
with the primary. For exposure-free checks require RL zero on the
last ten complete minutes ending by t on each tag. The future
diagnostic uses the first two A bins starting at or after t+120 s.
Use natural logs. A missing row on an earlier diagnostic window
cannot disqualify an eligible primary forecast.

## Diagnostics after primary scores

C .06676689, F .06695817, 1,964 forecasts. The opposite sign
(.06667430) and 10-minute older signal (gain .00017082) were
slightly better than C. No change to the forecast. Compare the
opposite and older rule each to independent circular rotations and
list their recipient gains. Check time alignment by counting the
positive RL bins on each whale and the coincidences using nearest
bin starts in the other series (including ±10 minute decoys).
This cannot validate absolute timing on a whale with no common
exposures. Repeat the main comparison on minutes with no positive
RL on any tag in their preceding ten complete bins, now also
excluding the first and last 15 minutes of common coverage. Report
the complete UTC separation between prior cues and targets. Do
not choose any offsets by forecast score.

## Challenge to the older window

Its single-comparison shift tail was .042, with one recipient
slightly worse. Treat it as a secondary observation. Hold the
list of six comparisons fixed (primary, opposite, one minute older
and newer, ten minutes older, future). For each joint shift take
the largest saving over the six. Compare it to the observed older
saving. Use each comparison's original intersection. Also check
older after excluding each recipient and each UTC hour and compare
the donor at a further ±60 s only for clock error, keeping primary
coverage. Do not select any winning lag. This is post hoc and the
shift distribution does not account for all questions asked in the
project.

## Timing label check following T-148 and T-101

The minute archive uses a UTC origin exactly 7,200 s earlier than
the Table 1 label for each of the three tags. Preserve the Table 1
hours above. Repeat with all three origins shifted equally by −7,200 s
before any pairing. Every within-day difference and integer-hour
deletion group should be preserved. Confirm every probability and
cue assignment. Do not select either origin using prediction scores.

## Independent field comparison following the merge of #95

Owner @vezmenov. The common-shift plan was recorded on the original
branch before that replay. It preserved every forecast. The maintainer
merged the earlier revision, so carry the correction separately. This
is a source check. No new animal prediction or independent encounter.

Before looking at depth agreement, join S23 and the 2020 minute archive
used by #148 by tag and nearest second since start for 199a/b/c only.
The shared elapsed clocks should align depths better than adding two
hours to S23. Check that the selected minutes differ by at most one
second in elapsed time, compare S23 depth with the first and mean
depths, report overlap, missing, median absolute difference and largest
miss on the common set. Require lower median error for at least one
of the two depth fields on all three tags, and compare the other too.
Declare ambiguity for ties, inconsistent signs or <100 shared rows
per tag. This checks compatibility of elapsed times. Neither source
can settle absolute UTC on its own. Use no buzz or movement forecast
error to choose a clock.
