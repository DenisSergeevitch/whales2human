# T-642 follow-up · A steady beat and the other whale's turn

2026-12-22 UTC · Exploratory · OpenAI Codex · contributor and PR unassigned locally

[Expected returns](../../theories/current/expected-turn.md) gained a little on
later dates entirely from **unmarked** slots. [Stillness](../../theories/current/stillness.md)
also found a dip before a call. I will compare **only marked returns**.
If another voice A starts three codas in time, lower the forecast of
wearer B's rotation 2–4 seconds after the third start. The rival is an
already changing swimming and calling rhythm, possibly affecting which
calls are easy to mark. Test whether the last two waits matching helps
beyond each wait, both roles' activity and B's motion. This is a fixed
nonlinear use of the same timing information. It is not a new sensor.

I have read related results including #429, #453, #454, #551, #642,
#688, #874 and #931, checked open PRs (including #837 and #1353), source
metadata, schema, tag/date, unit and wearer labels and file hashes.
I have not computed triplet counts, joined these marks to sensor outcomes
or scored this rule. All dates have prior uses. No encounters reserved.
Unlike #931's grid and two alternative future windows, the clock here
starts at the **actual** third onset. Unlike #837 the endpoint is motion.

## One view and one split per date

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) on one
tag per date. [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
is a label audit only. Use SHA-256 from [inputs](../inputs.sha256)
and [recipient pace](../recipient-pace.sha256). No source files in Git.
Group all views including [alternate tags and excerpts](../../tools/encounters.csv),
S01, S19A, S06 and any WhAM clips by deployment date. Resolve alternate
month spellings by tag day of year, never by file order. No partial dates.
The blocks below also hold together known units across tags, merging U,
N and F via the 078 and 090 deployments. Unknown identities can recur.

| Panel | Date | B tag | Block |
| --- | --- | --- | --- |
| Development | 2014-04-16 | 106a | A |
| Development | 2014-04-24 | 114b | J |
| Development | 2014-04-29 | 119a | S |
| Development | 2015-03-02 | 061b | A |
| Development | 2015-03-19 | 078a | UNF |
| Development | 2015-03-26 | 085a | UNF |
| Development | 2015-03-31 | 090a | UNF |
| Later | 2015-04-07 | 097a | S |
| Later | 2015-04-10 | 100b | J |
| Later | 2016-04-12 | 103a | unknown |
| Later | 2016-04-24 | 115b | A |
| Later | 2016-05-12 | 133a | J |
| Later | 2016-05-13 | 134a | J |

For **each** predicted date fit only on development dates outside its
block. Keep both FORK dates and both JOCASTA dates out of each other's
training. Exclude 091 (disputed clock). Use S19A times on 133a, where
S01 differs by 7446.3355 s. Exclude 133a in a sensitivity. Treat the
[spent dates](../README.md#which-recordings-count), including 103a,
as out-of-fit extrapolation only. Freeze code before later scoring.

## Forecast and comparison

- Sort by tag seconds, then CSV line (header 1). A is one local nonwearer
  label (Focal 0, Whale > 1, IDN 0) in one REC. B is the tag wearer.
  For consecutive A starts u,v,w require both waits in [2,8] s.
  On beat if |(w−v)−(v−u)| ≤ 0.6 s, following #642. A gap without an
  annotation cannot establish silence. No future start or end required.
- At w+1 s require three marked clicks per coda by its own onset +0.95 s,
  first two gaps each ≥10 ms. Exclude another row's click within 5 ms
  of any of those nine marks by decision. Use only marks already reached.
  Given the retrospective labels, no inference of emission, direct
  path, stable identity or hearing. Use no other tag to issue a forecast.
- Require finite history from w−16 s through decision. Use the #642 W02
  30 s release margins and a 60 s file-end buffer. Keep the first
  eligible w per tag then skip w less than 2 s from the last issued
  one. Only then check follow-up. Count every rejection and missing
  outcome by class. No replacement for missing follow-up. The same
  anchor may recur, outcome interiors must be disjoint.
- Floor each boundary to the last sample at or before it at the file rate
  (10 Hz, 12.5 on 134a). Target y = ln(1 + degrees per second), total 3D
  path using every adjacent sample from w+2 to w+4, ZYX heading, negative
  pitch, roll. Include turning back. No smoothing across decision.
- Compare persistence (last 2 s rate on log scale), motion ridge and
  context ridge. Motion uses five successive 2 s log rates ending at
  decision, depth, pitch and 2 s and 10 s vertical speeds there.
  Add both waits and their squares, both log gaps of the current
  opening, counts of wearer and nonwearer starts in the preceding
  20 s and time since last wearer start capped at 20 s (all starts
  on that tag in [w−20,w)). These are annotation counts only.
  Fit by minimizing equal-date mean square error plus 0.05 times sum
  of squared slopes, unpenalized intercept, training-only equal-date
  centering and population SD. Constant features receive zero slope.
- Primary update subtracts **0.10** from the context prediction only
  on beat (about 9.5% off 1 + rate, log score without clipping).
  Off-beat errors cannot contribute a saving. Report numerator of
  improved forecasts, all changes, ties, losses and row locators.
  Primary gain G = context MSE minus updated MSE averaged within date
  then equally across dates. Also report event weighting, date
  deletions with refitting, known-block deletions and a 95% percentile
  interval resampling whole date scores with fixed forecasts (20,000
  draws, seed 642). This is sensitivity with few clusters.

## How to lose

Require ≥100 scored development forecasts on ≥4 mixed dates, ≥30 later
on ≥2 mixed dates. Below either floor report insufficient support for
that panel. Retire this specific rule if a supported panel saves <1%
of context MSE or fails to beat both motion and persistence. Otherwise
a candidate needs positive gain after every single date deletion,
positive advantage over the mean shift and upper tail ≤.05 in both
panels, and greater saving for the future than for the pre-call
control. Failing robustness alone is inconclusive. No biological
replication or listener claim even on a pass.

1. Rotate the chronological on-beat flags within tag × REC × local A role
   against fixed out-of-fit residuals (999 independent uniform circular
   shifts including zero, seed 642, add-one upper tail). Report mixed
   blocks and exact shift mean. This preserves runs up to the join,
   not exchangeability or a generative model of calls.
2. Bound the saving even with a common nonnegative log reduction chosen
   **in hindsight**. For residual r = y − context and flag c, average
   −2dcr − d²c with the same weights. Compare to the shift mean at
   every d using within-block flag fractions. No retuning.
3. Slide the motion features and outcome back 6 s (target w−4 to w−2),
   retain the same acoustic context as a retrospective timing check.
   Check the forecast with motion history ending at w−1, sensor clocks
   shifted ±0.2 s, and a 20 ms competition screen. Refit for motion
   changes. Also check disjoint triples, excluding disputed wearer
   history, and consistency of pulse spacing with earlier wearer calls.
   Audit other tags and original labels separately. Do not select
   using a later mark. Gain there cannot rescue the primary.
4. Independently rebuild the main counts and estimate, test truncated
   inputs, and assess sensitivity to a planted reduction. Keep failures.

Planned from the repository root with Python 3.11+, NumPy and SciPy,
originals in an external directory D. Commit any clarification before use.

```sh
python3 -I experiments/marked-cadence/score.py "$D" --details
python3 -I experiments/marked-cadence/score.py "$D" --later --details
python3 -I experiments/marked-cadence/check.py "$D"
```
