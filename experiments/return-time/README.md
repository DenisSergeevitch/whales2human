# Replay the time remaining at depth

[T-5837](../../theories/failed/return-time.md) · [Plan before scoring](https://github.com/maximlafe/whales2human/blob/1f0c71daf0447f821c7afe4d513bde6d5f583173/experiments/return-time/PLAN.md) · [#5837](https://github.com/DenisSergeevitch/whales2human/pull/5837)

## Inputs

Use the [T-5012 data layout and clock table](../quiet-before-ascent/method.md#pressure-starts-and-clocks). The loader checks all 17 tags. Only the seven event pairs contribute forecasts. These are the same deployments used in that analysis.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Tiago A. Marques, [cue-rate supplement, revision f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), 2024. Credit the field and annotation teams, including the Dominica Sperm Whale Project. Save the original Related Files `clall.txt` outside the repository. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Local analysis, separate redistribution terms unclear. Use tag and listed times, with exact repeats removed.
- [S06](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [Mendeley Data v2](https://data.mendeley.com/datasets/msvscjgtfp/2), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use [these pins](../behaviour-labels/inputs.sha256) for 17 pressure files totalling 784,982,272 bytes under `S06/`. Summarize complete seconds from 10 Hz pressure.
- [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632), [pressure faults](../pressure-faults/README.md) from @sergey-nechaev and [missing dives](../click-gaps/README.md#what-the-missing-dives-do-to-merged-results) from @Danikanik following @gulldan and @yesetsissenov. Reuse @astandrik's [T-5012 loader](../quiet-before-ascent/tags.py), including its inward 30 s wear margin and padded fault exclusions. Reject five-minute histories intersecting the two missing dives on 119b. The affected 078c does not enter the event panel.

## Run

From the repository root in Bash, tested with Python 3.12.3, NumPy 2.6.0 and SciPy 1.17.1. Set the directory containing `clall.txt` and `S06`. The [existing downloader](../gaps-before-climb/fetch_pressure.py) can supply the pressure files. All scoring is offline. No manual annotation. Temporary arrays stay outside the checkout.

```bash
set -eo pipefail
data="../inputs"
d=experiments/return-time
python3 -I -B "$d/score.py" "$data" | diff -u "$d/results.txt" -
python3 -I -B "$d/verify.py" "$data" | diff -u "$d/verify.txt" -
python3 -I -B "$d/detail.py" "$data" | diff -u "$d/detail.txt" -
python3 -I -B "$d/prefix.py" "$data" | diff -u "$d/prefix.txt" -
```

Expect empty diffs. The [primary transcript](results.txt) reports the four mean absolute errors, saving over both histories and number of negative standardized slopes. Per date, `seen` counts B spells with at least one crossing within the horizon and `returned` counts decision minutes with such a crossing. Counts can overlap across diagnostics. The raw grid starts at B second 60. History failures include lack of overlap. Retain the same weights across all forecasts in a given split.

The [second calculation](verify.py) reconstructs contiguous depth intervals, features, click windows and all targets from the same pressure and mark arrays. It fits an explicit intercept and penalty rows with least squares. The primary method solves centered normal equations. [Agreement](verify.txt) to 0.0000001 s covers all 21 fits on training dates and their predictions on omitted dates. A backwards scan also checks final climb order for long gaps. One analyst, shared input loader, no independent animals added.

## After the planned score

[Diagnostics](detail.txt) separate the contribution of forecasts with and without a crossing by 900 s, and by elapsed gap. Each contribution uses its original weight. The B-only comparison still requires the same A-based selection. For shorter caps, keep the 900 s coverage mask, cap the target again, refit and clip at the new cap. At 300 s all targets coincide. No update to the planned decision.

For gaps ≥30 s, group repeated decisions by A recorder and exact last mark. Use [T-5012's final climb](../quiet-before-ascent/departure.py), the longest final stretch of ≥60 s through the first shallow crossing with at least 5 m gained in every sliding ten seconds. Compare A's onset with its last mark and B's onset with each decision. A final rise uses subsequent pressure only in this retrospective check. A separate ten-second gain immediately before an A mark ends at the preceding whole second.

## Can future readings change the inputs?

[Additional prefix check](prefix.py) after scoring. For each of the 651 decisions, replace each tag's subsequent pressure with 1 m and all later marks with one mark a microsecond after its own cutoff. Rebuild the tag features and eligibility from these changed series. This takes longer than the primary replay. [All 651 targets changed](prefix.txt) to a one-second wait. Every tested decision still qualified with identical prediction inputs. This tests the code after the series are loaded. It preserves pressure availability, leaves the original wear estimates fixed and cannot rule out retrospective selection in the source annotations.
