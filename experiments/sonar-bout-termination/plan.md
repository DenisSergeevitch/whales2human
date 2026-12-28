# Does a marked sonar onset forecast a tagged whale ending its active feeding bout?

**Pre-score plan; exploratory reanalysis of already examined recordings.** This uses no independent holdout, and all 2019 sonar sessions were previously examined in T-478/#478. The closest result, [T-478](../../theories/failed/sonar-rate.md), compared total buzz minutes during sonar sessions with a past-only five-minute rate; that analysis did not detect reduced buzz rate and its placebo exposed a state-matching problem. This test changes the outcome and the control: a fixed-time bout-termination transition versus pauses from the same tag with matched past-only state. [T-89/#89](../../theories/failed/positive-control.md) and [#449](../../LOG.md) likewise asked about buzz-free periods but used different eligibility and baseline rules. [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926) and [#1920](https://github.com/DenisSergeevitch/whales2human/pull/1920) concern hunt duration versus click counts and searching clicks versus movement, respectively, not this marked-event risk set.

## Frozen question and forecast

At the first minute of a marked 1–2 kHz sonar exposure on one tag, among episodes with buzzes in at least one of the previous five complete minutes, does a sustained break in that whale's active foraging bout begin more often within the next ten minutes than at comparable unexposed moments in that same tag's own record? The event is the source-vessel sonar exposure; the recipient/outcome is the tagged whale's `BUZZ_pres` foraging-buzz presence. Prediction time is minute 0; no post-onset information enters eligibility or matching. The binary outcome is a run of five consecutive, observed, one-minute rows with `BUZZ_pres = 0` whose first row falls at minute +0 through +9. A missing buzz annotation, missing minute, or non-60-second step breaks a run and is not silence. The 14-minute follow-up (ten possible start minutes plus four more rows to verify a five-minute run) must be continuously observed.

The strongest rival is the whale's own bout state and pause tendency: exposure may happen when a bout is already likely to end. Each actual episode is compared with eligible pseudo-onsets from the same tag's pre-exposure `Baseline` period (T-478 definition), requiring the same exact count of buzz-present minutes in the five prior complete rows (1–5), the same `state` value on the immediately prior row, and clock time within ±60 minutes (circular 24-hour difference). Controls need five complete preceding rows and 14 complete subsequent baseline rows; no later exposure/control time is used. Keep every eligible control in an episode's matched set; the control risk is its mean outcome. The event score is its outcome minus that mean. No candidate control is drawn from after the tag's first exposure. Eligibility is entirely pre-onset except the stated coverage requirement for observing the forecast horizon; outcomes never choose the risk set.

## Sample, units, and decision

Use only the 26 `SON` episodes included as scorable in T-478's primary analysis; exclude its one abstaining episode and all non-`SON` episodes, unscored episodes, unused source rows, and any newly reserved material. Restrict further to the active-preceding-five-minute rule and require at least one matched control; abstentions remain reported. The unit is one exposure episode. Summarize episode risk differences within each of the nine T-478 experiment groups (the paired-tag/shared-pass group is the inference cluster), then give each eligible experiment equal weight. Repeated sessions and controls stay within their source experiment.

Predicted direction: positive risk difference after actual onset. A supported exploratory pattern requires at least six experiment groups with eligible matched sessions, equal-experiment mean difference ≥0.20 (one additional break per five episodes), one-sided exact sign-flip p≤0.05 over group differences, a 95% experiment-cluster bootstrap lower endpoint above zero (10,000 resamples, seed 0), and positive leave-one-experiment-out means. Any missed effect/precision criterion is not supported; fewer than six groups or no within-tag matched support is inconclusive. Report every eligible and excluded episode, the group table, all event/control misses, and leave-one-group-out values. The comparator controls own history but cannot rule out time-varying vessel approach, prey availability, exposure intensity, or correlated social conditions; this is a forecast association, not evidence that sonar caused the break.

## Inputs, reuse, and replay

Use Wensveen et al. S160W `Supplementary_data.Rdata`, SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`, parsed with `rdata` 1.1.0 only; no source R code is run. Fields are `datetime`, `ind`, `BUZZ_pres`, `state`, `TS`, `NS`, `SEL_max_incr`, and the two fit masks. Preserve the tag-to-experiment grouping in `experiments/sonar-rate/rate.py`. The article is CC BY 4.0; the ledger records no separate dataset/repository license, so any public result will contain derived counts and source-row locators only, with no redistributed table. This is the same already examined population and sample as #478 and is exploratory, not replication. Existing checksums/results are known; no new outcome has been calculated for this plan.

Planned scorer and independent recount, after Draft clearance:

```powershell
python -I experiments/sonar-bout-termination/score.py "$D/S160W/Supplementary_data.Rdata"
python -I experiments/sonar-bout-termination/check.py "$D/S160W/Supplementary_data.Rdata"
```

### Dated amendment before scoring · 2026-12-23

The pinned input is unchanged, but the available isolated parser is `rdata` 1.0.0, not the planned 1.1.0. The scorer and recount will both use 1.0.0; this is a recorded environment deviation, not a source-version change. Before computing any outcome, verify that its `datetime` values preserve the original POSIXct epoch-second clock and one-minute ordering used by the T-478 parser (rounding to whole seconds). If the conversion differs or cannot be confirmed, stop and report the clock gap.

The pre-score clock check passed: `rdata` 1.0.0 returns the R `POSIXct` column as numeric epoch seconds (first values 1567067631.2, 1567067691.2), matching the T-478 `round(datetime)` conversion (1567067631, 1567067691); their difference is exactly 60 seconds. The first 1,000 adjacent source rows also advance by 60 rounded seconds. No exposure outcome was read for this check.

### Dated implementation correction before outcome scoring · 2026-12-23

A first structural run returned no exposure episodes because my draft parser incorrectly treated the authors' `fitBool_exposures` sample mask as a row-level exposure label when forming pre-exposure baseline minutes. T-478 defines baseline as `fitBool_baseline` with `TS`, `SEL_max_incr`, and `NS` all false, before the first marked session; it does not exclude rows simply because the exposure fit mask is true. I will use that already-published mapping. The failed run emitted no episode or outcome scores; no test rule or threshold changed.

### Dated scoring correction · 2026-12-23

The independent row-based recount found one event omitted by the first scorer because its coverage guard mistakenly required 14 further minutes after the end of the full sonar episode instead of after the predeclared forecast time at episode onset. The plan requires continuous coverage only from onset through minute +13. The initial scorer result is withdrawn; the frozen eligibility and outcome rules are unchanged. I corrected the guard to onset +13 before recomputing, and retain the earlier output for audit.
