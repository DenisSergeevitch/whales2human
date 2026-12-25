# Who adjusts: does the wearer hold back after codas that began before its own coda ended?

Frozen before any wearer start was related to whether another coda began before or after the wearer's own coda ended. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan and the plans it cites. Track: `[NEW]`, the "who adjusts" test proposed in [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465)'s next-test section. Related: [#516](https://github.com/DenisSergeevitch/whales2human/pull/516), [#738](https://github.com/DenisSergeevitch/whales2human/pull/738), [#888](https://github.com/DenisSergeevitch/whales2human/pull/888), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737). Analysis: `who_adjusts.py`. Recount: `who_adjusts_check.py`.

## Why this test

At the same time since the tag wearer's own last coda ended, the wearer starts a coda less often in the 2 s after another voice's coda ends. This holds on the 2014–2016 [S19A](../SOURCES.md#s19a-retagged-deployment) tags (T-465, hazard ratio 0.78, not robust there) and on the 2018 [S04](../SOURCES.md#s04-may-recordings) tags (T-516 and T-738, 0.68, surviving every alternative tried in #888). Timing alone cannot show who produces it.

- **The wearer adjusts.** It hears another coda end and waits.
- **The caller adjusts.** Other whales time their codas to end when the wearer is about to stay quiet. They use what they hear of the wearer's pause, beyond the elapsed time the model already matches.

A coda that began before the wearer's own coda ended had its timing set before the wearer's pause began. A caller cannot have timed such a coda to what the pause does. Under "the caller adjusts", these ends carry no association. Under "the wearer adjusts", they carry the same association as ends of codas that began during the pause.

Caller: an annotated other voice (`Focal` = 0) on the wearer's tag. Recipient and behaviour: the tag wearer (`Focal` = 1) starting its next coda. Prediction time: any moment t of a wearer silence interval, using only codas finished by t. Horizon: 60 s. Unit: a wearer silence interval, a case and not an animal. Strongest rival: the wearer's own calling cycle, which is the model's free baseline.

## Data

- **S19A cohort.** T-465's code (`own_cycle.py` at commit `82356744`, SHA-256 `d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47`), imported unchanged, on `S19A/dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605…9856`), with tag dates from `S01/DominicaCodas.csv` (`53dd44fb…6b45`). It uses the duplicate rule T-465 adopted after review (`censor_flags=True`): 1,002 intervals and 959 wearer starts on 14 dates and 20 tags with cases.
- **S04 cohort.** T-738's code (`own_cycle_2018.py` at commit `b9d73c0a`, SHA-256 `75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c`), imported unchanged, on the S04 worksheets. The same rule gives 244 intervals and 234 wearer starts in 19 clips on 2 dates.
- **Pooled cohort.** Both together. Every tag keeps its own baseline, so pooling adds strata.
- **Already seen.** On S19A:
  - T-465's residual and post hoc diagnostics. Split at 3 s since the wearer's own end, the cue gives hazard ratios of 1.20 before and 0.575 after. The first 0.25 s after an end is an excess (O/E_own 1.47). A running-coda covariate gives 2.37 and moves the cue to 0.885. Removing other codas near the wearer's pulse interval moves it to 0.95.
  - #737's onset cue (another coda began in (t − 1, t]): hazard ratio 2.54, with the shortage cue at 0.77 in the same model.

  On S04: the T-516, T-738 and #888 results. For this plan we checked only that T-465's code reproduces its 1,002 intervals and 959 starts, and that S19A has 2,353 other-voice rows, 12 of unknown end. Nobody has split the cue by when the other coda began.

## Covariates at time t of interval j (origin E_j, the end of the wearer's coda)

Exact times in T-465's units. Only complete other-voice rows enter, in observed and rotated data alike, as in T-465's rotations.

- **z_pre** = 1 if some complete other row with end in (t − 2, t] started at or before E_j.
- **z_post** = 1 if some complete other row with end in (t − 2, t] started after E_j.
- T-465's cue z equals max(z_pre, z_post). **a** and **w** are T-465's other-activity and own-activity covariates, unchanged.
- **run** = 1 if some complete other row has start ≤ t < end. This is the running-coda covariate T-465 named for new tests.
- **on** = 1 if some complete other row starts in (t − 1, t]. This is #737's onset cue. A short coda that began during the pause is still within a second of its onset during part of its cue window. A coda that began before E_j almost never is. Without **on**, the onset excess would load onto z_post alone.

## Model

T-465's stratified proportional hazards: one free baseline per tag over elapsed time since the wearer's own last end, Breslow risk sets, ridge λ = 1, Newton fit (T-465's `fit`; its weighted `fit_w` on merged rows for rotations, which T-465's self-test checks against `fit`).

- **Primary:** x = (z_pre, z_post, a, w, run, on) on the pooled cohort.
- **Band model:** z_pre and z_post each split by elapsed time, at most 3 s versus over 3 s since the wearer's own end (T-465's split). A coda that began before E_j can cue only within about one coda length plus 2 s of E_j, so z_pre lies mostly in the early band. The early band compares the two kinds of ends at the same point in the wearer's cycle.
- **Rotation null:** 499 rotations from T-465's `rotation_shifts` on the merged per-tag contexts (tags in sorted order, `random.Random(20261221)`, clusters with zero span take no draw). Each complete other row moves as a block: its start shifts by the same amount as its end. z_pre, z_post, a, run and on are recomputed from the rotated rows; w is unchanged. p_lower = (1 + #{β_r ≤ β})/500, p_upper = (1 + #{β_r ≥ β})/500, p_two = min(1, 2·min(p_lower, p_upper)).
- **Uncertainty:** delete-one-date jackknife with T-465's formula on the pooled and S19A cohorts. On S04 alone, delete-one-clip with rebuilt risk sets, as in T-738.

## Counts reported for each cohort

O_pre and O_post: events with that cue at the event. E_own_pre and E_own_post: the mean over each risk set. E_rot_pre and E_rot_post: the mean over rotations of the events with that cue in rotated data.

## Decision (pooled primary)

1. **Evidence gap** if there are fewer than 100 events or E_rot_pre < 20.
2. **The wearer adjusts to ends the caller could not time** if all of these hold:
   - p_two(β_pre) ≤ 0.05;
   - β_pre keeps its sign when the date with most events is removed and the model refitted;
   - β_pre keeps its sign on S04 alone, if S04's E_rot_pre is at least 5.

   β_pre < 0 reads "holds back"; β_pre > 0 reads "starts sooner".
3. **Consistent with caller timing** if all of these hold:
   - p_two(β_pre) > 0.05 and the jackknife interval of the pre-committed hazard ratio includes 1;
   - β_post < 0 with p_lower(β_post) ≤ 0.05;
   - the band model's jackknife interval for the early post-committed hazard ratio lies wholly below 1. Holding back then appears after ends the caller could time, in the same part of the wearer's cycle, but not after ends it could not.
4. Otherwise, **not separable with these data**.

**Power, stated in advance.** Ends of codas that began before the wearer finished occur only early in its pause. On S19A, 68 of T-465's 135 cue starts fall in the first 3 s, and the cue there was an excess. If pre-committed ends behave like other early ends, β_pre is likely to be positive. That would show the wearer adjusts its timing to ends it hears, by starting sooner, but it would not attribute the holding back later in the pause, where the residual sits. This design can attribute that later holding back only through long codas that began before the wearer finished, and the band model reports how many there are.

## Reported, not decisive

- T-465's model (z, a, w) on each cohort, to check the inputs (S19A, rule as above: hazard ratio 0.776; S04: 0.676).
- The primary on each cohort alone.
- The primary without run and on.
- The band model.
- A caller check. Other codas within 0.10 ms of the wearer's pulse-interval signature are removed from z_pre and z_post. The signature is the median coda IPI of the tag's wearer rows outside the case's own activity cluster on S19A, and outside the case's own clip on S04, with at least 10 rows. S19A coda IPI is T-465's `coda_ipi`; S04 IPI is the `IPI [ms]` column.

## Gate before scoring

Printed and committed before any model is fitted: cohort sizes and exclusion reasons; E_rot_pre and E_rot_post per cohort and pooled, with the evidence floor; and for retained intervals, outcome-free counts of other codas within the 60 s window from each origin. Those counts split into codas that started at or before E_j and ended after it, codas that ended in (E_j − 2, E_j], and codas that started after E_j, with the number of pre-committed codas that end more than 1 s after E_j (the only ones that reach the late band).

## Self-tests (`--test`)

- A coda that starts at E_j sets z_pre, and one starting just after sets z_post. Under rotation, starts move with ends. run and on follow their window edges.
- **Two synthetic worlds** with the same wearer rhythm, scored by the primary model:
  - **listener world:** the wearer never starts within 2 s after any other end. Both β_pre and β_post must come out negative.
  - **caller world:** wearer gaps ignore the other voices, codas that begin before the wearer's end fall at random, and codas that begin during the pause end only when the wearer will stay quiet for at least 2 more seconds. β_post must come out negative, and |β_pre| must stay below 0.2.

## Independent check

A separate agent receives this plan, T-465's frozen plan and result page and T-738's frozen plan, but no scorer. It may reuse the two earlier blind recounts: T-465's `own_cycle_check.py` at `82356744` and T-738's `own_cycle_2018_check.py` at `b9d73c0a`. Counts must match exactly; β, E_own and E_rot within 1e-6; rotations with the same seed and order.

## Limits

- **Reused recordings.** Every coda here has been used before, so this is a new test, not a replication.
- **Partial test.** Pre-commitment rules out a caller that times its end to what the pause does. It does not rule out a caller that anticipates the pause before the wearer finishes, or a beat that both whales share.
- **Travel time.** Arrival times on the tag lag emission by the travel time. So a few codas that began, as the caller emitted them, before it could hear the wearer's end are classed as post-committed. That dilutes the contrast; it does not create one.
- **Weight of one tag.** sw061b dominates S19A.
- **Unidentified voices.** Other voices are not identified.
