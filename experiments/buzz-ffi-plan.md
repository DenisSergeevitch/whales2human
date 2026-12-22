# Do turns between Norwegian minute readings change the answer?

T-300 · @lazarevtill with OpenAI Codex · 21 December 2026 UTC

**Exploratory.** We know the four endpoint scores and the third-tag
sensitivity. Keenable located the 3S3 Appendix B plots (FFI report
21/00688, Kvadsheim et al.). We have seen the axes, line densities
and 255d sensor problem. No scores yet on these curves. They show
wearer activity, without aligned pulse trains on the receiver.
[Direct arrivals](buzz-slowing-plan.md#what-would-qualify) still
require audio on both. Test an emission proxy only.

1. Recover original vector vertices on the black depth line and its
   magenta clicking overlay from the baseline panels. Use axis grid
   lines with printed ticks. Do not interpolate. Check UTC against
   S160W first depths for each wearer using nearest vertices within
   3 s. Require ≥30 checks, median absolute error ≤5 m, 90th
   percentile ≤15 m per panel or abstain. Check each companion as a
   decoy. Never tune a clock on turns. Independently check axes and
   peaks. Exclude d because its pressure failed. Describe where its
   trace breaks. Keep a/b double deployments out as before.
2. Revisit **all 1,726** original S160W transfer decisions. Keep A's
   completed minute flag and lag from the [original model](buzz-level-plan.md).
   B's panels are pp. 184,197 (241a/b), 220,222 (244a), 232 (245a),
   300,313 (255b/c), 333,335 (259b). No baseline panel found for 259a.
   Require a single passing panel spanning [t−240,t+60], no gap
   over 3 s, last vertex at or before each boundary. Reapply the
   [travel and continuous turn rules](buzz-turn-plan.md#freeze-the-direction-before-the-turn).
   Report turns against net reversals and small endpoints, by recipient
   and cue, also before requiring pre-cue travel. Record abstentions
   and all qualifying locators. A missing graph or failed gate is
   never a non-turn. Coverage can itself depend on clicking.
3. Among eligible rows use [the same slowing comparison](buzz-slowing-plan.md#if-there-is-no-qualified-sample)
   including travel and pace at t−180 and t. Same recipient, baseline,
   no companion matching covariates as in the calf comparison. Rank
   smaller recent pace fraction at .60, then increase odds for the
   marked side 1.5 times. Show greedy matches and maximum informative
   counts even allowing hindsight. Require 10 informative pairs,
   two recipients and two dates. Below that inconclusive. Otherwise
   nonpositive date-averaged Brier saving defeats the update. An
   encouraging signal requires ≥.01 saving, each date deletion positive
   and beating 95% of 1,999 joint within-date circular shifts (seed 321).
   Never treat these spent dates as independent confirmation.
4. Challenge loss of coverage with a separate ≤6.1 s gap analysis
   (black trace gaps reach about six seconds). Repeat both caps with
   only black vertices, then moving graph times ±3 s, never the marks.
   As a ceiling drop the pre-cue travel gate and all matching rules,
   counting all turns. Check whether apparent reversals pass a 20 m
   retreat or lose the final motion requirement. Earlier slowing or
   shared prey can explain an association. This is a plot reanalysis,
   never a recovery of the original pressure sensor files.

## After scoring the four dates

[First plan](https://github.com/lazarevtill/whales2human/commit/216c6fefe994847c94b1e95a9f56ef8cd3dbfc41).
The 3 s analysis gave 31 turns in 499 decisions, five informative
matches and a ceiling of seven. The 6.1 s comparison gave 35 in 820
and seven informative matches. Can a forecast use the unmatched
minutes without relying on that selective coverage?

- Hold out each entire 2019 date in turn. Use the original history
  models, fixed penalty and odds multiplier. Add absolute 15 s / 60 s
  progress at t and signed progress over the final 15 s at t−180
  (metres / 10, positive along current travel), plus signed full
  minute change there (/100) to both histories. Fit the observed
  turn label, never the net proxy. Score equal recipient means within
  date and date means equally. Compare own history, both histories
  and both plus the mark. Require 20 turns, two dates with marked
  turns, and both classes in training. Worse than either history
  defeats that forecast with support. A candidate needs .001 saving
  over each, positive after deleting each date, better than 95% of
  1,999 within-hour rotations and agreement for the black line alone
  at 6.1 s. Report per-date losses, misses, and repeat with prior
  travel required. Selection depends on continued clicking, so any
  gain on the 3 s sample alone is suspect.
- As an earlier-period check, try pages 94/110 and 132/148 against
  S148M, using S101T baseline cutoffs as the initial zero on these
  relative axes. If that fails, find the offset using only the first
  half of each curve by minimum absolute error over ±2 h at integer
  seconds, ≥60 matching minutes and ≥80% coverage of the half.
  Require second half ≥30 matches, median ≤5 m, 90th percentile
  ≤15 m and next best offset >60 s away at least 10 m worse on
  the first half. Stop on unresolved clocks. Keep 2017 separate,
  use all four 2019 dates as training and the same scoring rule if
  eligible. Never call previously examined encounters replication.
- Independently extract curves, check turn labels and solve forecast
  equations separately. Report disagreements. Preserve earlier scores.

## Does the companion history hide the value of the mark?

After seeing that own history wins on every 2019 test date, try
adding the mark directly to the own-history forecast. Refit expected
mark probability using own history alone, same split, eligibility,
penalty, weights, thresholds and timing control. No new tuning.
For the original two-history score, also give an impossible advantage.
After observing each outcome let an oracle assign whichever binary
flag gives the lower loss, or skip the update entirely. Keep fitted
probabilities and cases fixed. If this lower bound cannot beat own
history, changing the lag or relabelling starts alone cannot rescue
that score. This says nothing about other weights or changing the
eligible set. Retain both versions, including failures.

## Is the timing of a particular start needed?

On the same 499 decisions, adding just the mark to B saved .00730,
yet 442/1,999 rotations equalled or beat it and 2017 reversed the gain.
Replace that flag by the mean over A's four completed bins immediately
**before** the cue (the existing history feature). This keeps prior
activity and drops the newest information. Also calculate the exact
expected log loss across uniform within-recipient UTC-hour rotations
and replace the flag by the hourly mean as a retrospective diagnostic.
The latter includes future flags, so it is never a forecast. Hold q,
histories, coefficients, splits and eligible minutes fixed. Show dates
and both coverage rules. Do not select another window or fit.
