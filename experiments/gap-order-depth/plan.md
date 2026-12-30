# Does a tightening train predict an approach to its depth?

@H1D with OpenAI Codex · 28 December 2026 · exploratory, planned before computing these scores

On the five spent Dominica pairs in [T-2475](../../theories/failed/pressure-bend.md), which tested uneven spacing against a bend in depth, a forecast of *closing on A's present depth* should beat its own gap reversal if **which end of the same train is faster** matters beyond shared dive phase. [Movement and hunting](../../theories/current/listener-summary.md) and [T-1667](../../theories/current/listener-map.md) cover faster clicks over minutes. I saw those results, the 714-case pressure comparison, [T-1706](../../theories/failed/train-braking.md), [T-2454](../../theories/failed/companion-vertical-click-pace.md), source headers, faults, wear estimates, open work and #1062. No fresh observations, reservation or progress check. The uncertainty here is whether getting the direction right could help even if we choose the wrong step size.

## Split and inputs

Both directions on each line. A is the apparent source on one tag, B the other pressure record. Add seconds to the second tag for alignment. Hold out each group in turn, fitting only on the rest. Bind every excerpt, channel, S01/S19A reannotation and simultaneous tag to its group, use only these ten tag streams, no partial dates. Adjacent dates stay together. Repeated individuals remain possible.

| Group | Date | Tags | Add s |
| --- | --- | --- | ---: |
| 1 | 2014-04-29 | sw14_119a/b | 1870.17 |
| 2 | 2015-03-02 | sw15_061b/c | 3833.84 |
| 3 | 2015-03-19 | sw15_078a/b | 1224.22 |
| 4 | 2015-03-31 | sw15_090a/b | 1449.72 |
| 4 | 2015-04-01 | sw15_091a/b | 2011.47 |

Reuse [T-2475's rules](../pressure-bend-plan.md), [T-775's clocks and ridge](../pace_transfer.py) and [T-1153's bins](../click_brake.py) as follows.

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. After header, whitespace row, seconds, tag, depth. Round times to nearest ns ties even. Sort per tag by time, depth, row, retaining duplicates. On first clock start at 0,40,80,… s through the earlier aligned last mark inclusive. At 30 s use three consecutive 10 s bins from block start, closed left and open right. Both tags in every bin need ≥6 marks spanning ≥6 s, finite listed depths and all internal gaps in [0.25,1.5] s. No condition on gaps across edges. Missing marks and variable buzz annotation limit selection, never infer silence.
* Take all cross-tag time differences within ±3 s over the entire 30 s history. Reject if any closed 4 ms band contains ≥4 and ≥20% of the smaller mark count. Separate pressure records and this veto cannot localize clicks, exclude copies, echoes, third whales or establish hearing. Constant clocks estimated retrospectively, no verified drift, propagation or filtering bounds. The cue ends 10 s before decision. Test ±2 s offset errors, abstain on causal order.
* [S06 v2](../../SOURCES.md#s06-depth-and-posture) [hashes](../behaviour-labels/inputs.sha256), p positive down, fs=10, sample zero at zero. Subtract the offset for local time. For 091a reject intervals touching [6432,6443.23] s, subtract 11.23 s thereafter for pressure and wear. At 0,5,…,30 s require the last five samples strictly before each boundary, finite and present, use their median. From first used sample through final boundary stay inside inclusive [on+30,off−30] s per [S1821W](../../SOURCES.md#s1821w-wear-estimates) [table](../behaviour-labels/deployments.csv), LF SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee. Treat every sample in the closed ranges of [T-1927](../pressure-faults/faults.csv) as missing (including 119b at 1021.2–1021.3 and 2819.8, 078a at 3999.1, 078b at 3524–3527.6). No angles, phase labels, 078c or other [faulty fields](../../tools/known-faults.md). After issue require only B pressure by the same rules over 30,35,40 s. Count losses by cue sign. Verify truncated histories including an extra cutoff mark leave decisions unchanged.

## Forecast

Fix A's target depth a at 30 s. Let d(t) = |a − B(t)|. Predict y = d(30) − d(40) metres. Only B can close this gap. Continuing B's last 10 s gives h = d(30) − |a − (2B(30) − B(20))|. Fit y − h by ridge on pooled training rows with free intercept, sum squared error plus 10 times sum squared slopes. Standardize by training means and population SDs (zero becomes one). Add fitted residual to h without clipping for context forecast f.

Features are d(30), h, d(0) − d(10), d(10) − d(20), d(20) − d(30), then per tag per bin end depth, signed depth change, count, span in seconds, log median gap in seconds, population SD of log gaps, and contrast. Contrast is log median of first floor(n/2) internal gaps minus log median of last floor(n/2), n gaps, dropping any odd middle gap. Use natural logs. Keep only the absolute contrast for A's middle bin. Its withheld sign s (+1 tightening, −1 widening, 0 tie) is the cue. Reversing its gaps keeps every baseline feature, span and count unchanged.

Test f + 0.5s metres against f, h, reversal f − 0.5s and f plus 0.5 times the preceding scored sign in date and direction (circular, control only). Half a metre over ten seconds asks for a small 5 cm/s correction. Compare MSE with equal directions within date, dates within group, groups overall. Report helpful/harmful/tied cases vs f, date losses, largest miss, and deleting each group from aggregation without refit. Also bound **every** constant nonnegative step w against f. Gain in squared metres is 2w mean[s(y−f)] − w² mean[s²] with those same weights. Maximize at max(0, mean[s(y−f)] / mean[s²]) or zero if no sign. This oracle uses answers and cannot qualify as a forecast.

## What could this study detect?

This tests the utility of a fixed rule on known recordings. It cannot exclude a biological response. Even four independent fair group signs would give only 1/16 for four wins, before dependence from shared training. No holdout spent. Require both directions and ≥40 scored rows per date in primary, as in T-2475. Require ≥1% lower MSE overall against both h and f, beat both controls overall, and improve on f in every group. Separately refit throughout at −2 and +2 s on second offsets and at nominal offsets with veto ≥3 and ≥10% instead. Require both directions on every date and positive overall gain vs f in each. Missing support is inconclusive, otherwise a missed gate retires this forecast. The oracle separates a poor step from a poor direction. Withhold any listener interpretation even on success.

Run Python 3.12 with NumPy, pandas and SciPy from repo root, `python3 -I experiments/gap-order-depth/score.py "$D/clall.txt" "$D/S06"`. Include a local option to print every miss, verify the key count and gain independently, publish aggregates only.
