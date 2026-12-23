# Catch-up: do the starts a wearer withholds after another whale's coda come back?

Frozen before any wearer start was related to time since another coda ended beyond the 2 s window that T-465 and T-516 scored. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan and the plans it cites. Track: `[NEW]`. Parents: [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465) and [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) (own-cycle shortage), [T-138](https://github.com/DenisSergeevitch/whales2human/pull/138) (a shortage, then a delayed reply). Related: [#738](https://github.com/DenisSergeevitch/whales2human/pull/738), [#888](https://github.com/DenisSergeevitch/whales2human/pull/888), [#901](https://github.com/DenisSergeevitch/whales2human/pull/901), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737). Analysis: `catch_up.py`. Recount: `catch_up_check.py`.

## Why this test

At the same time since the tag wearer's own last coda ended, the wearer starts a coda less often in the 2 s after another voice's coda ends (T-465 on the 2014–2016 tags, hazard ratio 0.78; T-516 and T-738 on the 2018 tags, 0.68). #901 found that the shortage sits late in the wearer's pause and that timing set before the pause cannot say who produces it. Two accounts remain, and they differ in what happens next.

- **Withheld starts return.** The wearer hears the other coda end, waits, and then starts: a postponement or a delayed reply. Starts missing in the first 2 s reappear soon after, as an excess over the wearer's own cycle, locked to the other coda's end.
- **Withheld starts are lost.** The other whale ends its coda when the wearer is entering a long silence anyway (the caller-timing rival in T-465's limits), or the wearer yields and stays quiet. The shortage continues or fades without an excess.

A caller that times its end to the wearer's quiet spell explains a shortage. To produce a later excess locked to its own end, it would also have to foresee when the wearer restarts, beyond what the wearer's own elapsed time and recent calling already tell the model.

Caller: an annotated other voice (`Focal` = 0) on the wearer's tag. Recipient and behaviour: the tag wearer (`Focal` = 1) starting its next coda. Prediction time: any moment t of a wearer silence interval, using only codas finished or begun by t. Horizon: 60 s. Unit: a wearer silence interval (a case, not an animal). Strongest rival for an excess: the other whale's own rhythm combined with the wearer joining other whales' just-begun codas (#737). If another coda tends to begin 2–4 s after the last one ended and the wearer starts into it, an excess appears 2–4 s after the end. The running-coda and onset covariates are in the model for this reason, and a reported variant counts only time after an end during which no other coda has begun.

## Data

The cohorts of #901, unchanged.

- **S19A cohort.** T-465's code (`own_cycle.py` at commit `82356744`, SHA-256 `d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47`), imported unchanged, on `S19A/dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605…9856`), with tag dates from `S01/DominicaCodas.csv` (`53dd44fb…6b45`), both in `catch-up.sha256`. T-465's post hoc duplicate rule (`censor_flags=True`): 1,002 intervals, 959 wearer starts, 14 dates, 20 tags with cases.
- **S04 cohort.** T-738's code (`own_cycle_2018.py` at commit `b9d73c0a`, SHA-256 `75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c`), imported unchanged, on the S04 first worksheets checked against its manifests. 244 intervals, 234 wearer starts, 19 clips, 2 dates.
- **Pooled cohort.** Both together; every tag keeps its own baseline.
- **Already seen.**
  - T-465's results on S19A, including a cue-age split inside the 2 s window: O/E_own 1.47 in the first 0.25 s after an end, a shortage after that. The T-516, T-738, #888 and #901 results on both cohorts, including #901's split by elapsed time since the wearer's own end.
  - T-138's result on the overlapping S01 recordings and on 2018 dates, without an own-cycle control: other voices start less often than chance for about 2 s after a coda and more often 2.5–3.5 s after it. We read only its summary. The band edges below follow it, so this test is **exploratory with respect to encounters**. Nobody has reported an own-cycle hazard more than 2 s after another coda's end.
  - For this plan we checked only that the cohorts rebuild to the counts above.

## Covariates at time t of interval j (origin E_j, the end of the wearer's coda)

Exact times in T-465's units. Only complete other-voice rows enter, in observed and rotated data alike.

- **τ(t)** = t − x*, where x* is the latest end of a complete other row with E_j < x* ≤ t. If there is none, τ is undefined and all four band indicators are 0.
- **Bands** (mutually exclusive): **b0** = 1 if 0 ≤ τ ≤ 0.25 s; **b1** = 1 if 0.25 < τ ≤ 2 s; **b2** = 1 if 2 < τ ≤ 4 s; **b3** = 1 if 4 < τ ≤ 8 s.
- **zb** = 1 if some complete other row has its end in (t − 2, t] and at or before E_j. With b0 and b1 this recovers T-465's cue: z = max(b0, b1, zb).
- **a** and **w**: T-465's other-activity and own-activity covariates, unchanged.
- **run** = 1 if some complete other row has start ≤ t < end. **on** = 1 if some complete other row starts in (t − 1, t]. Both as in #901.

x = (b0, b1, b2, b3, zb, a, w, run, on).

## Model

T-465's stratified proportional hazards: one free baseline per tag over elapsed time since the wearer's own last end, Breslow risk sets, ridge λ = 1, Newton fit (T-465's weighted `fit_w` on merged rows).

- **Primary:** x as above on the pooled cohort.
- **Expected counts without the bands.** For each event n with risk set R_n, let w_j = exp(Σ_k β̂_k x_jk) over the non-band covariates (zb, a, w, run, on) at the fitted values. E*_k = Σ_n Σ_{j∈R_n} w_j x_jk / Σ_{j∈R_n} w_j. O_k is the number of events with band k at the event.
- **Catch-up fraction** C = (O_b2 − E*_b2) / (E*_b1 − O_b1): the share of the starts missing in (0.25, 2] s that reappear in (2, 4] s. Defined only when E*_b1 > O_b1. C_8 replaces the numerator with the sum over b2 and b3.
- **Rotation null:** 499 rotations from T-465's `rotation_shifts` on the merged per-tag contexts (tags in sorted order, `random.Random(20261221)`), as in #901. Each complete other row moves as a block. Band indicators, zb, a, run and on are recomputed from the rotated rows; w is unchanged. The model is refitted on every rotation. p_lower(b1) = (1 + #{β_b1,r ≤ β_b1})/500; p_upper(b2) = (1 + #{β_b2,r ≥ β_b2})/500.
- **Uncertainty:** delete-one-date jackknife with T-465's formula for every coefficient and for C (16 dates pooled). On S04 alone, delete-one-clip with rebuilt risk sets, as in T-738.

## Decision (pooled primary)

Let **shortage** mean β_b1 < 0 with p_lower(b1) ≤ 0.05.

1. **Evidence gap** if there are fewer than 100 events, or the pooled E_rot of b1 or of b2 is below 40.
2. **No shortage to recover in this model** if there is no shortage.
3. **Withheld starts return** if all of these hold:
   - shortage;
   - β_b2 > 0 with p_upper(b2) ≤ 0.05;
   - C ≥ 0.5;
   - β_b2 stays positive when the date with most events is removed and the model refitted;
   - β_b2 is positive on S04 alone, if S04's E_rot of b2 is at least 10.
4. **Withheld starts are lost** if all of these hold:
   - shortage;
   - p_upper(b2) > 0.05;
   - C ≤ 0.25, and the upper end of C's date-jackknife interval is below 0.5. If removing a date leaves no deficit in b1, the interval is undefined and this verdict cannot be reached.
5. Otherwise, **inconclusive**.

A verdict of "return" would favour a wearer whose timing follows the other coda's end. It would not identify the caller, the mechanism or what the wearer heard. A verdict of "lost" would leave both the caller-timing rival and a yielding wearer open.

## Reported, not decisive

- T-465's model (z, a, w) on each cohort, to check the inputs (S19A 0.776, S04 0.676).
- O_k, E*_k, E_rot and HR with date jackknife for b0–b3; C and C_8.
- The primary on each cohort alone (S19A date jackknife, S04 clip jackknife).
- The primary without run and on.
- **Quiet-since bands.** The band indicators count only if no complete other row has started in (x*, t]. This removes time after an end when another coda has already begun, the joining rival above. β_b1, β_b2 and C.
- **Previous-gap strata.** One baseline per tag × tercile of the wearer's previous gap (from the end of its previous coda to the start of the coda that opens the interval; terciles over pooled retained intervals that have one; intervals without one form their own level), as in T-465's review and #888. β_b1, β_b2 and C.
- **Caller check.** Other codas within 0.10 ms of the wearer's pulse-interval signature are ignored when finding x* and zb, as in #901 (signature: median coda IPI of the tag's wearer rows outside the case's activity cluster on S19A or its clip on S04, at least 10 rows). β_b1, β_b2 and C.
- **Profile.** The four bands replaced by 16 bins of τ, 0.5 s wide from 0 to 8 s (the first closed at 0), same other covariates. HR per bin with date jackknife. Descriptive only.

## Gate before scoring

Printed and committed before any model is fitted: cohort sizes and exclusion reasons; for each band, E_rot per cohort and pooled, with the evidence floor; and the number of risk-set rows with each band, outcome-free.

## Self-tests (`--test`)

- τ and the bands follow their window edges; an end at or before E_j sets zb and no band; a later end replaces an earlier one; rotated rows move as blocks.
- **Three synthetic worlds** with the same wearer rhythm (4-click codas, gaps 1 s + Exp(3 s)) and other codas at random times, scored by the primary model:
  - **null world:** the wearer ignores the others. |β_b1| and |β_b2| must stay below 0.25.
  - **postponement world:** a wearer start that would fall 0.25–2 s after the latest other end in its pause is moved to that end plus a uniform 2–4 s, repeated if another end intervenes. β_b1 < 0, β_b2 > 0 and C ≥ 0.5 must hold.
  - **caller-timing world:** wearer gaps ignore the others; an other coda is placed to end 0.5–2 s into each wearer gap longer than 6 s, with probability 0.7, and nowhere else. β_b1 < 0 and C ≤ 0.25 must hold.

If a world fails, the world or the threshold is revised and committed before any real data are scored, and the revision is reported.

## Independent check

A separate agent receives this plan, T-465's frozen plan and result page, T-738's frozen plan and #901's plan, but no scorer. It may reuse the earlier blind recounts: T-465's `own_cycle_check.py` at `82356744`, T-738's `own_cycle_2018_check.py` at `b9d73c0a` and #901's `who_adjusts_check.py`. Counts must match exactly; β, E*, C and E_rot within 1e-6; rotations with the same seed and order.

## Limits

- **Reused recordings.** Every coda has been used before, and the band edges follow T-138's summary of overlapping recordings. A new test, not a replication.
- **What a later excess can and cannot show.** It would show the wearer's timing following the other coda's end beyond its own cycle. A caller that foresees the wearer's restart, a third voice, or a shared beat could also produce one.
- **Unidentified voices.** Other voices are not identified; some may be the wearer's own codas (the caller check addresses this).
- **Weight of one tag.** sw061b dominates S19A.
- **Hazards, not counts.** C compares expected counts given who is still silent. A pure delay of every withheld start gives C a little below 1, because postponed starts add time at risk. The postponement world shows the size of this effect.
