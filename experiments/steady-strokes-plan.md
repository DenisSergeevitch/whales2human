# Does renewed buzzing forecast steadier tail strokes on a different tag?

22 December 2026 · @storozhukkk with OpenAI Codex · exploratory transfer
from [T-483](../theories/failed/stroke-range.md) under [T01](../theories/current/dive-intention.md).

All four overlapping training fits in #483 pointed to **less** variation,
contrary to the original prediction. Perhaps a new burst of rapid feeding
clicks on A marks a patch where B settles into steady swimming. B's previous
activity and shared dive conditions could explain the entire signal.
I read #483, [#495](../theories/failed/stroke-transfer.md),
[#1154's plan](buzz-maneuver-plan.md), prior uses, open PRs and input
metadata. The deployments, stroke outcomes in related tests and the 2019
result are known. I have not scored this range transfer. No claim of
untouched data, new individuals or a new population.

## Freeze the split

Use [#1154's per-tag inventory](buzz-maneuver-plan.md#what-is-already-known)
(first and last minute starts, same 15 views) and [#179's reader](repeated_buzz.py)
at f63f0c417. Verify each SHA-256 before decoding. Keep each block below
intact across midnight, directions, duplicate sensors and related excerpts
including S101B, S299R and S429C. No partial or unknown date assigned
to another split. No other records used.

| Role | Deployment blocks and tag suffixes | Coverage rule |
| --- | --- | --- |
| Fit only · [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) | 2019 Aug 29–30 241a/b, Sep 1–3 244a/245a, Sep 12–13 255b/c, Sep 16–17 259a/b | Supplementary_data.Rdata, fitBool_baseline as in #483, potentially including post-exposure minutes |
| Transfer · [S148M](../SOURCES.md#s148m-norwegian-minute-records) | 2005 Jul 18–19 199a/b/c, 2017 Jul 1–2 182a/b and Jul 5–6 186a/b | Manuscript_mtab_etab.Rd, 2005 all, 2017 require entire used bins through 22:18 UTC Jul 1 or 04:12 Jul 6 respectively |

Use both directions per pair, 199a→b→c→a once per B minute.
Join released minute clocks (the common 2005 time offset cancels).
Use separate wearers per [S95T](../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../SOURCES.md#s101t-paired-tag-times) and
[S164F](../SOURCES.md#s164f-double-deployments), excluding same-animal 248/250.
Use study teams' attributed buzz starts, independent of this forecast.
[#401](../theories/failed/norway-pair-separation.md) found substantial
possible separation, especially on 186. Minute summaries cannot verify
continuous attachment, paths, competing peaks, masking, echoes, filtering,
clock drift, arrival order or hearing. Abstain on all such claims.
[#700](../theories/failed/stroke-clock.md) cautions that detections can
differ across instruments.

## One forecast

At B's minute boundary t with first depth ≥100 m take A's latest minute
ending 30 to <90 s earlier. Require the two preceding A minutes to have
zero recorded starts. X=1 for ≥1 marked start in the chosen minute,
X=0 for explicit zero (ongoing clicks possible). Require five consecutive
covered minutes on each tag, through the cue on A and just before t on B,
with finite first depth, stroke count and start flag. Otherwise abstain.
Y is the range (max minus min) of B's stroke counts across [t,t+180 s).
Report lost follow-up separately by X for missing counts or coverage.

Train once on the 1,482 #483 cases (120 positives). Use its ridge fits
(training means and population SD, free intercept, penalty 20, no clipping).
H uses B's five first depths, differences, strokes, stroke range and start
flags plus current depth and last change. C adds A's corresponding history
excluding X, absolute first-depth separation (B now vs A cue minute start)
and lag. F adds X to C. Expect a negative slope and a lower equal-block
mean squared error for F than both C and H. Report per-block counts,
means, misses, losses, drop-one-block gains and marked-only performance.
For D=F−C, report the linear and quadratic terms of the loss change
for C+wD to distinguish an oversized update from the wrong direction.
Do not select a new weight.

Require ≥10 starts and ≥10 controls per test block or call it inconclusive.
With support, retire if slope ≥0, F fails to beat C overall or on at least
two of three blocks it ties or loses to C. A candidate needs ≥1% lower
error than each baseline overall, positive C−F after any block omission,
on marked cases and on prior-steady B (last three counts span ≤2).
Require fewer than 5% of 1,999 circular shifts of X within direction
and table-clock hour to tie or beat F (seed 483, fixed fits, include zero).
Otherwise inconclusive.

Challenge with the reverse 199 cycle, A clocks ±20 s, a 60 to <120 s
buffer and first eligible nonoverlapping three-minute outcomes per B,
one change at a time with fixed fits. Report changed decisions.
Compare raw pre-cue ranges in the last three complete B bins ending by
A's cue minute start. Check decisions after hiding all later observations.
No changes based on transfer scores.

Run `python -I experiments/steady_strokes.py DATA --details` with the
two pinned files, Python 3.11, numpy 2.2.6, pandas 2.3.3 and rdata 1.1.0.
Emit screens, tag and row locators, forecasts and signed errors for each
scored case. Independently reconstruct inclusion and key scores. Preserve
all results and stop after this transfer and its checks.

## Post-score diagnostic, separate from the frozen decision

After the primary run at 632f0d2ce, F lost overall (2.531094 vs 2.530568
for C and 2.420346 for H), yet beat C on the marked subset of every group.
Check for a general overprediction by C before interpreting that subset.
Keep the 2019 fit fixed. Force X to one or zero for everyone. Compare
the gain over C on real marks with its exact average on displaced marks
under the original direction-hour shifts. Export the hour for this check
and verify all original columns stay identical. No new model selection
or revision of the verdict.
