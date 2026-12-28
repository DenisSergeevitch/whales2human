# T-3845 · A hidden click as a control for movement

[Interpretation](../../theories/failed/missing-click-control.md) · [#3845](https://github.com/DenisSergeevitch/whales2human/pull/3845) · 27 December 2026 · @EugenDeSavoyen with OpenAI Codex. Codex designed the checks, implemented both calculations, compared the outputs and drafted the report. No new animal observations or independent analysts.

## Replay

From the checkout root use Python 3.11 or newer, NumPy and SciPy. Tested on 3.13.9, 2.4.3 and 1.16.3 respectively. Keep the two external inputs outside the repository. Set `C` to the original `clall.txt` and `S` to the directory containing the 21 `swYY_DDDxprh10.mat` files in the [panel](plan.md#rebuild-the-comparison). Preserve the listed filenames. No manual matching.

```sh
E=experiments/missing-click-control
python3 -IB "$E/score.py" "$C" "$S"
python3 -IB "$E/heights.py" "$C" "$S"
python3 -IB "$E/check.py" "$C" "$S"
python3 -IB "$E/return_test.py" "$C" "$S"
python3 -IB "$E/return_check.py" "$C" "$S"
python3 -IB "$E/influence.py" "$C" "$S"
```

[Input verification](inputs.py) checks SHA-256 before scoring. The clocks, sampling origin, file bounds, wear, pressure masks, censored cases, comparisons and exclusions are in the plans below. The dates overlap [the launch sources](../../SOURCES.md#which-recordings-overlap) and earlier studies. No reserved test. Do not treat 3,217 matches as 3,217 independent trials.

| Decision in order | Rules committed before that calculation | What to reproduce |
| --- | --- | --- |
| Retrospective comparison | [First plan](plan.md) · [8fb4c7eccd](https://github.com/EugenDeSavoyen/whales2human/blob/8fb4c7eccd194a7238b703c14ea80a25d83fa943/experiments/missing-click-control/plan.md) | [Score](score.txt) · 54 old pairs, 53 with hidden controls, +16.58 points. Passes the margin, fragile under sign flips. |
| Separate centre and flanks | [Height plan](height-plan.md) · [697fee5386](https://github.com/EugenDeSavoyen/whales2human/blob/697fee53865a8deccb6334db97c5c764cfa0a34b/experiments/missing-click-control/height-plan.md) | [Heights](heights.txt) · centre beats controls 58.13%, short of the required advantage over flanks. [Second walk](check.txt) confirms both comparisons. |
| Prediction at 1.6 periods | [Return plan](return-plan.md) · [927b8d4502](https://github.com/EugenDeSavoyen/whales2human/blob/927b8d450278445bc13fdd84a79e4627ebd24089/experiments/missing-click-control/return-plan.md) | [Forecast](return_test.txt) · 473/4,781 returns. 0.00095181 nat saved, below 0.001. [Second calculation](return_check.txt). |
| Dependence on training groups | [Further checks](return-plan.md#27-december--dependence-on-training-dates-and-reference-heights) · [ce92d21036](https://github.com/EugenDeSavoyen/whales2human/blob/ce92d21036bbdd088af301388638908710742463/experiments/missing-click-control/return-plan.md) | [Influence](influence.txt) · deleting an entire group from training and scoring gives 0.00036031 to 0.00209038 nat saved. No revision to the decision. |

## Read the counts

* The [original plan](../double-jolt/plan.md) of @weals-theater and [#832](../missed-search-beat-plan.md) by @khakhulin supply the two baselines. [T-2648](../../discoveries/click-imprint.md) motivates keeping click phase comparable. [#3241](https://github.com/DenisSergeevitch/whales2human/pull/3241) and [#3266](../id-centre-bridgeaudit/README.md) examine the limits of a second catalogue. Our test selects no cases by their second-tag results.
* Of 512,475 unique entries, 512,454 intervals lost 126 at the edges. Reference pace removed 222,618 more, gap width 29,722, wear or sensor bounds 946 and the clock step one. Of 57 doubles, three had no ordinary neighbour. For the hidden controls, nine-mark windows lost 227,168 of 512,307 on pace, 44,401 on width, 584 on the two interior gaps, 882 on bounds and one on the step. Of 239,271 eligible windows, 3,163 were used. Controls per gap ranged from 1 to 247, median 34. Only 54 controls were reused, twice each. Median absolute width difference 33.7 ms. Repairing known pressure faults changed no selections or scores.
* In [score.txt](score.txt), D and N are one-based central gap numbers and nearH is a one-based hidden mark. Each y is a peak indicator. H counts hidden controls and F counts both quarter positions per H. B counts all ordinary matches, ignoring prior use. Sums are divided by their own denominators before averaging cases. The single-sample shifts are separate from the three-second control. Date codes are day of year as in the [panel](plan.md#rebuild-the-comparison).
* [check.py](check.py) reads the table by CSV, reconstructs windows with Python lists and scores squared distances. It shares the pins, wear table reader, MAT decoding and case definitions with [windows.py](windows.py). Match both hashes against [score.txt](score.txt). The first covers ordered identities including the unmatched case, the second every case count printed. Height ranks and the centre/reference split are recomputed with exact fractions. The [height program](heights.py) checks both hashes and contrasts synthetic cases with identical peak excess but opposite sources.
* [return_test.py](return_test.py) lost 105 early marks, 122,337 on past rhythm, 13 terminal marks, 385,224 with a mark by issue, 14 outside coverage and one at the clock step. No further pressure or missing-sample losses. [return_check.py](return_check.py) rebuilds opportunities and histories with independent arithmetic, tests both ends of the return window and changes future samples and marks. It checks every loss using BFGS against Newton fitting. [influence.py](influence.py) compares both solvers on all 66 distinct training sets. Small numerical differences are expected. The per-forecast tolerance is 0.00001 nat.
* **Rounding correction during verification.** Parsing the seconds as binary floats before rounding to nanoseconds moved 155 timestamps by 1 ns relative to the written decimals. Five histories differed by more than 1e−10 in at least one feature. The initial and exact parses both yielded 4,781 identical opportunities, 473 returns, the same cue flags and 0.00095181 nat saved. The final forecast uses decimal rounding to nearest even and checks it against rational parsing. The older midpoint replay keeps the floating-point arithmetic of T-1889.

## Sources

[Marques and the original field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) · [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), separate terms unclear. [Jacobs et al. and the Dominica Sperm Whale Project, S06](../../SOURCES.md#s06-depth-and-posture) · [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0, processed tag-frame acceleration and pressure. [@yesetsissenov, S1821W](../../SOURCES.md#s1821w-wear-estimates) · on/off estimates from S06, separate terms unclear. Only method, derived counts and ordinal locators are included here.
