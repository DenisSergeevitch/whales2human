# T-5793 · Which marked Gulf calls are followed by more sinking echo lines?

2 January 2027 · @weals-theater with OpenAI Codex · [#5793](https://github.com/DenisSergeevitch/whales2human/pull/5793) · [Plan](../../experiments/which-call/plan.md) · [Every date](../../experiments/which-call/result.txt) · [Second fit](../../experiments/which-call/check.txt)

**Knowing the previous sound in more detail did not improve the planned forecast on the second list of calls.** Keeping just the recorder group and a preceding ascent gave mean squared error .04737. Adding eight measures of the previous sound gave .04818. It helped on 29 of 58 dates. Smaller errors are better.

The [#4386 finding](../../discoveries/down-after-a-call.md) is an average across call times compared with other moments. [#4387](../../experiments/gulf-phase/README.md) asks whether marking a call helps a forecast based on the recent sound. Here we reverse the question. At a time **already marked as a call**, is an earlier rise enough, or does detail help identify when the echo lines will sink most?

## The comparison

Use [the two call lists of @solucas1](https://github.com/DenisSergeevitch/whales2human/pull/5746). Each target is the net balance of sinking and rising echo lines 6 to 18 minutes later, divided by the line count plus 12. The history measures are two earlier line balances, two measures of line count, shallow rising lines, loud clicks, earlier click count and noise. The [plan](../../experiments/which-call/plan.md) fixes a linear fit with regularization. Site here means the supplied place label. Each UTC date has the same weight, divided among its marks.

The second panel has **66 first marks on 58 dates**, including nine without enough quiet comparisons for the parent. Two agents accepted them. Excluding old dates at most one calendar day from any second-panel date leaves **109 of 160 earlier-list marks on 89 dates** for fitting. Closest gap 28.31 hours. No test place is unseen in the main fit. These are separate lists assembled retrospectively, not a split at a point in time. All outcomes were available in earlier work including [#5767](https://github.com/DenisSergeevitch/whales2human/pull/5767) and [#5787](https://github.com/DenisSergeevitch/whales2human/pull/5787). No quiet comparisons are used here.

| Rule | Date-weighted error | Equal per call, including fitting |
| --- | ---: | ---: |
| Training mean | .048763 | .049163 |
| Place and ascent | .047366 | .048332 |
| Add eight history measures | .048184 | .047510 |
| Add just the two line balances | .046217 | .045880 |
| Add the other six measures alone | .049537 | .050784 |

The full rule saves .00058 against the constant (date resampling −.00609 to +.00745) and **loses .00082 against place and ascent** (−.00735 to +.00556). Under the fixed decision we retire this rule. That is a decision about the forecast. The uncertainty does not establish worse prediction in other waters.

## Where it moves

- Giving each mark equal weight reverses the comparison to +.00082. A seven-day exclusion leaves just 31 training marks, below the primary floor, and misses place s7. That fit loses .02230 to the reference.
- Leaving out a single test date puts the gain between −.00219 and +.00059. Of eight single-place omissions, only omitting S3m changes the sign to positive. No refitting on omissions.
- After a preceding ascent, 37 marks, the gain is +.00281. Without one, 29 marks, it is −.00447. The two groups share some dates. No subgroup claim.
- In hindsight even the best blend of the main rule into the reference saves only .000309. The slope of test error at zero weight is −.001798 and the quadratic coefficient .002616, giving weight .344. This uses the answers. The two earlier line balances alone are worth fixing in advance for a separate recording series. Neither check rescues the full prediction.

[Normal equations](../../experiments/which-call/forecast.py) and an [augmented least-squares fit](../../experiments/which-call/check.py) by the same agent agree on all 15 printed errors for three training designs. The latter also checks the blend on a grid. The intervals use 30,000 draws of test dates with fixed fitted rules. Repeated animals, selected recordings and detector mistakes remain possible. An approach can also give sinking lines. No listener, dive or effect of calling has been identified.

### Replay

Use Python 3 and NumPy with [call-moments.csv.gz at the pinned revision](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/call-moments.csv.gz) as TABLE. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell and WHOI via NOAA NCEI. No new recordings or redistribution.

```sh
python3 -I experiments/which-call/forecast.py "$TABLE"
python3 -I experiments/which-call/check.py "$TABLE"
```
