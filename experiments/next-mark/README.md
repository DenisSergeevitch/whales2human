# S429C waiting-time benchmark · v1.0

## Run offline

Requires Python 3.12+ (standard library only; verified with 3.14.9). From this directory, point `INPUT_DIR` at the two existing, unmodified files. The inputs are not bundled. The program opens them read-only and checks both SHA-256 digests before parsing either file. It does not retrieve inputs.

```sh
python3 -EB -m unittest -v
python3 -EB benchmark.py --cues "$INPUT_DIR/clall.txt" --tags "$INPUT_DIR/ListOfTagsUsed.txt" --out replay --forecast example_forecast.py
for f in results/*.csv; do diff "$f" "replay/${f##*/}" || exit 1; done
# The larger derived summary is regenerated, not committed: replay/summary.json
```

`replay` must not exist. Omit `--forecast example_forecast.py` for just the two reference calculations. The bundled [`results/`](results/) are the reference calculations plus the example substitution.

| Input | SHA-256 |
|---|---|
| `clall.txt` | `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` |
| `ListOfTagsUsed.txt` | `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` |

Source: Tiago A. Marques and the original multi-site DTAG field and click annotation teams, [*Estimating sperm whale cue rates to inform passive acoustic density estimation via cue counting*, analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) (25 October 2024 revision). `clall.txt` is listed under “Related Files”; [deployment metadata](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/ListOfTagsUsed.txt) is in the same revision. No separate license was identified for the source cue file; no source rows are redistributed.

## Calculation

Keep decimal seconds exact through selection and binning. `cohort.py` uses 10⁻¹³ s ticks, twice the median interval and integer comparisons at boundaries. Subtracting floating-point timestamps instead can change the first qualifying mark and the numbering of subsequent draws. See the [exploratory plans and stopping rules](plan.md).

- **One cohort.** Match metadata tag names exactly, exclude Dominica and cues without metadata, and sort unique elapsed `sss` per tag. Ignore depth and do not use metadata `nclicks` as the number of listed marks. Take the earliest mark `t` with six preceding consecutive intervals (ending at `t`) in `[0.3, 1.5]` seconds, each within 15% of their median `P`. Repeat no earlier than `t+30 s` using the same rule.
- **Fixed targets.** From the first eight SHA-256 bytes of `clock1|tag|k` as an unsigned big-endian integer divided by `2^64`, obtain `u` (one-based anchor ordinal `k` within tag). For `h ∈ {0, 5, 10}` seconds, let `E=t+h+uP`, `F=1−frac((E−t)/P)`. `Y` is the wait from `E` to the first mark strictly after it, divided by `P` and capped at 1; if no later mark is listed, use 1. No mark between `t` and `E` informs `F`. `Y=1` is not evidence of silence. The windows reuse anchors and are not independent; this benchmark neither selects nor labels natural interruptions.
- **Day gate and weights.** Pool tags by site and deployment calendar date. Keep days with at least 30 anchors overall and at least 8 in each 5 s phase half (`F<0.5` and `F≥0.5`). Require at least 20 eligible days and two sites with at least 6 each, or report only coverage. Score the same eligible anchors and targets for both calculations. Average over anchors within each day, then weight days equally (also when scoring a 5 s half).
- **Point MAE.** Compare `F` with `M=0.5`, `R=1`, and `D`, the median of all other eligible days’ targets at that horizon with equal training weight per anchor. `D` is a retrospective held-day diagnostic; the same `D` is used for both halves of a given day. The point checks in `summary.json` are for `F`, not for the substitute.
- **Distribution loss.** Fit separately by horizon, excluding the entire scored site from training and weighting training anchors equally. Start with the global empirical probabilities. `C` bins `P` at 0.5, 0.7, 0.9 and 1.1 s and relative interval range `(max−min)/P` at 0.10 and 0.20. `U`, `H` and `J` add the quartile of `u`, `F` or the independent hash control (`dummy|tag|k`), respectively, to `C`; `G` uses only the `F` quartile. Lower edges belong to the higher bin and `F=1` to its last quartile. Shrink `C` and `G` with 100 observations from global, and `U/H/J` with 100 from `C`; empty cells inherit their parent. Report mean squared probability error across `Y≤0.1,…,Y≤0.9` and `Y<1`, and separately on the `Y<1` indicator for **all** anchors. Site omission summaries do not refit predictions.

## Substitute a point forecast

Pass `--forecast your_forecast.py` with a single `predict(history)` function. It receives six `history.intervals_s` ending at `t`, `period_s`, `delay_s`, `u`, and `f`. Return one finite number in `[0,1]` in units of `P` for every anchor and horizon. Do not read other observations, use callback order as a feature, or fit on the scored outcomes. The runner collects every custom prediction before constructing targets or fitting the reference models. No outcome, hidden mark, later mark, tag, or date is passed to the callback. This is a data interface, not a Python sandbox; use only trusted code. The function cannot change the evaluated cohort, weights, or the distribution fits through the interface.

Let `w_i=1/(number of days × anchors on day i)` with the count taken in the reported slice. Then the reverse triangle inequality gives:

```text
B = Σ w_i |A_i − F_i|
|MAE(A) − MAE(F)| ≤ B
MAE(A) − MAE(M) ≥ [MAE(F) − MAE(M)] − B
```

`B` uses predictions only. To improve on `M` by at least 0.03 at 5 s, the displacement must be at least `MAE(F)−MAE(M)+0.03 = 0.09568149` here. This is necessary, not sufficient, and covers only that MAE comparison on this cohort.

To check the bound from aggregates, select one horizon and half (e.g. `delay=5, half=all`) in `day-errors.csv`. Divide `abs_a_f_gap`, `abs_f−abs_a`, and `abs_a−abs_m` by `n` on each row, then average the resulting columns over days. They give `B`, observed gain over `F`, and observed excess error over `M`. The example sets `A=(F+0.5)/2` without fitting: at 5 s, `B=0.12468451`, the observed gain over `F` is `0.05224574`, and `A` still exceeds `M` by `0.01343575` (lower bound `−0.05900302`). All displayed numbers are rounded; tests and checks use unrounded values.

## Mixing the two forecasts

Post hoc, at 5 s on all eligible cases, run:

```sh
python3 -EB mixture.py --cues "$INPUT_DIR/clall.txt" --tags "$INPUT_DIR/ListOfTagsUsed.txt"
```

For `A = M + a(F − M)` each error with `F ≠ M` equals `|F − M|` times the distance from `a` to `(Y − M)/(F − M)`. Take a weighted median of those ratios with weights `|F − M| / group size`, clipped to [0,1]. Cases with `F = M` contribute a constant. Repeat within each group for separate weights. This fits the answers, not a held-out forecast. Expect 84 tags, eight cases without a later mark, common weight 0.081405 and minimum mean absolute errors 0.274868 (common) and 0.273939 (separate).

## Replay checks and output

70 candidate days and 41,379 anchors before the day gate; 68 days and 41,356 anchors after it. Both reference continuation rules fail. The two sets of daily reference sums, counts, folds and grouped results matched the archived calculations after relabeling and allowing `1e-12` absolute tolerance (largest numeric difference below `1.2e-16`). The example left all reference daily values unchanged. A replay from a clean copy reproduced the five output files byte for byte with the interpreter above.

| Delay (s) | MAE F | MAE M | MAE R | MAE D | 10-term loss C | 10-term loss H |
|---:|---:|---:|---:|---:|---:|---:|
| 0  | 0.08771019 | 0.25358439 | 0.46099037 | 0.25163786 | 0.17066125 | 0.08522588 |
| 5  | 0.34100617 | 0.27532468 | 0.45767818 | 0.27368174 | 0.18573166 | 0.18563739 |
| 10 | 0.35809270 | 0.28513809 | 0.44153377 | 0.28201578 | 0.19096385 | 0.19103246 |

- `coverage.csv`: counts per generated day label, including exclusions. `Dnnn` and `Rnn` are generated day and region labels, not source identifiers.
- `day-errors.csv`: point absolute-error sums and, when requested, the sum of `|A−F|`. At 5 s, the `all` row and the two half rows are alternative views of the same observations; do not pool all three.
- `day-losses.csv` and `fold-counts.csv`: probability loss sums per day and holdout sizes by horizon and region. `before_cutoff_count` and `target1` are complementary tallies. `summary.json` reports both reference decisions, grouped scores, and the substitution checks.

This is a replay on previously scored observations, not a test on new encounters. The shipped reports contain only aggregates, not dates, tag names, individual event times, or individual forecasts.
