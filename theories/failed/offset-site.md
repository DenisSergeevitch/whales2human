# Can a local pace correction tell which interior click moved?

T-702 · [#702](https://github.com/DenisSergeevitch/whales2human/pull/702) · [T03](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** On Pacific dates the corrected score reached 65.53% against 62.77% for fractional asymmetry. The 2.76 point lead missed the required three.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/302788a7626a817064ead69767ffc0b74d3d200d/experiments/offset-site-plan.md) · [Code](../../experiments/offset_site.py) · [Replay](../../experiments/README.md#offset-site)

The shift preserves all seven marks. [#586](https://github.com/DenisSergeevitch/whales2human/pull/586) and [#654](https://github.com/DenisSergeevitch/whales2human/pull/654) concern deletions, [#672](https://github.com/DenisSergeevitch/whales2human/pull/672) adds a foreign mark, and [#691](https://github.com/DenisSergeevitch/whales2human/pull/691) tests whether one perturbation per date can change a different contrast. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 incomplete or inconsistent S02 dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## A controlled edit

Once all seven times are available, shift click 3 or 5 by ±8 ms, one change per trial. Test all four possibilities for every row. For each candidate take four consecutive gaps a, b, c, d, with b and c touching it. Pick the larger absolute residual `abs(3*(b-c)-(a-d))` across sites. This removes a linear pace trend. Compare raw `abs(b-c)` and fractional `abs(b-c)/(b+c)`. Award half for a tie. Chance is 50%. Average edits, calls and then dates equally.

Require ≥65% in S02 and ≥3 percentage points over **each** rival, a lead over raw after dropping any one year, and a win over chance and raw in both other panels. All panels meet support in the plan. The 20 ms minimum before editing removed 15, 17 and 3 seven-click rows respectively. One Pacific near-copy also left.

| Panel | Rows / dates | Corrected | Raw | Fractional | Corrected wins / ties / misses |
|---|---:|---:|---:|---:|---:|
| S01 | 306 / 43 | 75.17% | 72.34% | 75.23% | 782 / 4 / 438 |
| S02 | 2,351 / 195 | 65.53% | 62.32% | 62.77% | 6,340 / 30 / 3,034 |
| S03 | 45 / 17 | 57.06% | 53.92% | 50.12% | 100 / 0 / 80 |

Pacific line 24, click 3 delayed by 8 ms, fools the correction alone. An edit can change the other candidate's flank too. Across 20 year omissions the gain over raw was 2.50–3.62 points. Without 7 November 2000 (129 calls), accuracies were 65.48%, 62.20%, 62.65%. Paired date bootstrap limits (10,000 draws, seed 711, central 95%) for the gain over raw were 1.38 to 5.06 points. For the fractional rival they were 0.91 to 4.65 points, a second summary added after the scores. The data allow a three-point effect even though the observed margin failed.

At 4 and 16 ms the Pacific correction scored 56.12% and 76.66%. The corresponding raw scores were 54.33% and 73.73%. Fractional scores were 54.76% and 74.71%. A second implementation selected rows with pandas and SciPy maximum distances, moved absolute timestamps and used a five-mark weighted sum. It matched all three decisions on all 32,424 edits including ties.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. Known synthetic displacements cannot establish the real rate of bad marks or change W01. Check naturally disputed timestamps against blinded independent marks.
