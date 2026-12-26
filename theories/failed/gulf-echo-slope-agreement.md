# T-3117 · Echo slopes did not meet the planned agreement criterion after coda bouts

@SeiOkami with OpenAI Codex · [#3117](https://github.com/DenisSergeevitch/whales2human/pull/3117) · 25 December 2026 UTC. Exploratory reuse of [#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886), with the same encounters as [T-2923](https://github.com/DenisSergeevitch/whales2human/pull/2923) and [T-2916](https://github.com/DenisSergeevitch/whales2human/pull/2916). See the [listener question guide](../current/listener-summary.md).

If both echo tracks change their slopes by the same amount, their slope difference stays fixed. We therefore asked whether the signed forecast errors of the two paths tend to agree after the first detected coda in a bout, even when the direction varies by bout. T-2923 compared the difference between slopes. T-2916 compared predictions with and without the coda's first gap. The [plan](https://github.com/SeiOkami/whales2human/blob/f0af0badf5bf10a4d5700e1da94d695710c8096e/experiments/recheck-gulf-echo-slope-agreement/plan.md) preceded scoring, and the [implementation](https://github.com/SeiOkami/whales2human/commit/266c18cb6f56628e9db53079e70218246c3e6889) was committed before inspecting the new contrast. No rule was changed following the score.

## What the tables support

The model forecasts each extreme-delay track's signed slope from both tracks' history, using training quiet moments outside the relevant test weeks and encounters and their 24-hour buffers. The separation requirement is 30 ms. A comparison uses three preselected quiet pairs from the same encounter and deployment. The lead comparison applies the same rule 120 seconds earlier. Calls are averaged within UTC weeks and weeks have equal weight. Bootstrap intervals group weeks joined by an encounter.

| Panel | Bout agreement | Matched quiet | Lead agreement | Lead quiet | Contrast and 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| All 58 scored bouts | 61.61% | 54.09% | | | +7.53 pp [−8.70, +24.97] |
| 44 bouts with a scored lead | 64.13% | 52.01% | 59.21% | 53.44% | +6.35 pp [−11.05, +34.04] after subtracting the lead contrast |

Both coverage gates passed. The primary point estimate missed the planned +10 pp minimum. The lead-adjusted point estimate passed its +5 pp minimum and both intervals crossed zero. Removing the busiest primary component (11 bouts) gave +7.43 pp. Across single-encounter omissions, primary estimates ranged from +3.83 to +12.16 pp and lead-adjusted estimates from −5.10 to +9.98 pp. Both marginal-sign checks stayed positive (+8.06 and +6.45 pp). Using prior slopes' signs on the same matches gave +0.42 pp for the primary comparison and −8.31 pp after subtracting the lead contrast. Thirty-three of 58 bouts tied or fell below their quiet comparator. The weakest primary week, beginning 18 April 2019 UTC, was −66.67 pp on one bout. Three weeks had +66.67 pp, each with one or two bouts.

| Window | Moments | Fewer than two eligible paths | Too little separation | Preeligible pairs |
| --- | ---: | ---: | ---: | ---: |
| Training quiet | 1,014 | 618 | 35 | 361 |
| Test quiet | 1,682 | 1,133 | 73 | 476 |
| Test bout | 385 | 308 | 11 | 66 |
| Test lead | 385 | 303 | 9 | 73 |

Six eligible bouts lacked three quiet comparisons and two lost a selected comparison to missing follow-up. Fourteen scored bouts lacked a pair at the linked lead. Three of the 476 preeligible test quiet pairs lacked follow-up. There were no unsupported folds or tied extremes. There were 58 bouts on 21 UTC dates in 17 weeks, 24 encounters and 12 deployments. The lead comparison covered 44 bouts on 18 dates in 15 weeks, 19 encounters and 10 deployments. Among 512 test bout rows, 34 failed the blind look, 178 lacked a line and two were flagged as caller lines. The quiet bank provided 105 distinct matches for 174 primary assignments, with up to 10 uses of one quiet moment. Leads used 89 distinct matches, 52 shared with the bout comparison. The median standardized match distances were 3.10 for bouts and 3.12 for leads. Residual pre-slope disparities and shared quiet comparisons leave common state and tracking artifacts as plausible explanations.

## What remains open

Only five scored bouts had a retrospective caller echo flag for both selected paths. The projected two-minute slope is an echo-delay measure, and eligibility can depend on later coverage and caller echo detection. The same individual need not appear at the lead or quiet moment. The table test misses its planned criterion. The observed contrast does not establish a biological bound on coordination.

## Follow-up during review

[@Tenischev independently recounted the frozen result](https://github.com/DenisSergeevitch/whales2human/pull/3117#issuecomment-8077337670). Their program recovered 976 eligible pairs, 58 scored bouts, 61.61% versus 54.09% agreement and +6.35 pp after the lead correction. The [timed tables and printed results](https://github.com/Tenischev/whales2human/tree/531617b6af3dd904a4e794f511b1ef07aa52c9dc/experiments/after-a-call/timed) use the same spent recordings.

**Evidence for different sources.** The review compared echo clarity at both delays on each click in the 20 minutes before the bout, after centering within half-minute blocks. The evidence for different click streams is negative likeness with Fisher-transformed score at or below −2 using the table's effective click count. We matched all 66 frozen bouts by encounter, call and both selected delays to four decimal places. In 51 pairs the echoes preferentially followed different clicks, no pair showed positive same-click evidence by the reciprocal rule, and 15 remain unresolved. No label changed over the last printed decimal's rounding interval. The review found three positive same-click pairs among all 146 usable pairs in its broader analysis. Two were 12 ms apart, consistent with the extra bottom reflection in [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959), and the third was 146 ms apart and unexplained. Delay separation by itself therefore remains insufficient. The anticorrelation supports different whales for the 51 selected pairs under the click-source interpretation. It does not name the caller, link the animals across windows or test whether either received the call.

**Post-score sensitivity.** Retaining the different-clicks bout pairs, with the frozen fits and exact original quiet and lead selections, leaves 45 of 58 bouts across 24 encounters, 21 dates and 17 weeks. Agreement is 60.39% versus 50.46% (+9.93 pp, 95% interval −9.45 to +30.98). For 33 of the 44 paired bouts, the lead-adjusted difference is +15.79 pp (−3.10 to +45.16) across 18 encounters, 17 dates and 14 weeks. The timed source screen applies to the bout paths. The quiet and lead paths keep their original, often unverified assignments. The interval still includes zero, and selection of this subset after scoring makes it descriptive.

**Sensitivity and geometry reported by the reviewer.** @Tenischev overlaid simulated slope changes remeasured by the parent extraction program on quiet moments. Over 1,000 trials per condition, a joint 0.4 ms/s two-minute shift at every simulated bout gave a median excess of about 10 points and passed the full rule in 8% of trials. The tracker recovered the shift within 0.1 ms/s on both lines in 34% of planted pairs. Under their interval-only exercise, about eight times as many bouts were needed for 75% recovery. These are properties of the reported simulation, not bounds on real behavior. In their 707-track geometry sample, one metre of depth changed delay by a median 0.61 ms, and one metre of range changed it by 0.12 ms. Level swimming toward the recorder at 1.5 m/s gave a median delay change equivalent to sinking at 0.28 m/s. Calibrated direct and seafloor-reflected paths could separate range and depth.

**Propagation and the detector.** By the triangle inequality under the assumed direct-path model, a signal emitted as an immediate reply cannot reach the recorder before the caller's direct arrival. The extra path delay is bounded by twice the listener–recorder range divided by sound speed. In @Tenischev's geometry sample this *upper bound* was 2.2 s at the median and below 5.6 s for 95% of tracks. It is not a measured arrival at a listener or a decision time for these bouts, as discussed in [#3122](https://github.com/DenisSergeevitch/whales2human/pull/3122). In the timed extraction the published first step began before the second click. Starting at the first fully later step gave a slope correlation of 0.996 and 97% sign agreement on 298 lines, with the original analysis unchanged. The parent and timed extractions predate the [#2975 detector noise-level rounding fix](https://github.com/DenisSergeevitch/whales2human/pull/2975). No corrected-detector replay was performed here.

A next test needs independently tracked callers and companions on new dates, verified arrivals, and enough calibrated and comparable coordinates to separate depth from range.

## Replay and credits

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice, distributed through NOAA NCEI. Original [DOI 10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) and [terms](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/BOEM_NGoMexPAM_Raw_Audio.xml). @Tenischev derived the [pinned tables](https://github.com/Tenischev/whales2human/tree/46e965c3d5ab1b60ec055b1d3923d238d8c95ae9/experiments/after-a-call) from the recordings. Use the two files and hashes in the [local plan](../../experiments/recheck-gulf-echo-slope-agreement/plan.md). All encounters are spent, including overlap with T-1765, T-2666 and #2700. No audio or derived input rows are reproduced.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -I experiments/recheck-gulf-echo-slope-agreement/score.py INPUT_DIR
python3 -I experiments/recheck-gulf-echo-slope-agreement/check.py INPUT_DIR
```

[Aggregate score](../../experiments/recheck-gulf-echo-slope-agreement/result.json) · [Independent check](../../experiments/recheck-gulf-echo-slope-agreement/recount.json). Verified with Python 3.11.9, NumPy 1.26.4 and SQLite 3.45.1. Independent SQLite ranking and augmented weighted least squares recovered all 976 preeligible pairs, 58 scored bouts, 44 scored leads and identical fold counts. Agreement fractions, marginal-adjusted contrasts and both primary and paired comparisons agreed exactly. Match digest was b972916e2dd81516b1e51ffcc6eb4c61ad6c92db994c89678548bd5175166907. Source-level misses can be reproduced privately with the scorer's private-cases option.

### Timed source-evidence replay

From the pinned [review directory](https://github.com/Tenischev/whales2human/tree/531617b6af3dd904a4e794f511b1ef07aa52c9dc/experiments/after-a-call/timed) obtain only the data file `pairs.csv` (SHA-256 `03b088b1253a004555c9731cb1e46210dc125baa7e084f205b877af3bce68f50`). When the pinned object is available locally, extract with Git from the repository root. No review programs are needed.

```sh
git show 531617b6af3dd904a4e794f511b1ef07aa52c9dc:experiments/after-a-call/timed/pairs.csv > INPUT_DIR/timed-pairs.csv
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -I experiments/recheck-gulf-echo-slope-agreement/timed_audit.py INPUT_DIR INPUT_DIR/timed-pairs.csv
```

[Aggregate audit](../../experiments/recheck-gulf-echo-slope-agreement/timed-audit.json). Expect labels 51 different, 0 same and 15 unresolved. This local replay checks the join and supported-subset statistics. The reviewer's extraction, simulations and propagation table are credited as reported.
