# Three 19 March cases carry most of the ascent gain after filtering ongoing rises

The historical four-second ascent advantage still appears after removing six ongoing rises. Restricting the comparison to movements represented in training leaves **16 cases with zero measured upward travel**. All forecasts give zero there. The [planned](plan.md) advantage fails the joint screen. These cases offer no test of accuracy on an actual climb.

## What changed

We reused [@loglapa's original panel](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py). Forecast 2729 combines prior movement on both tags with the contrast between B's last two inter-click gaps adjusted for earlier calls. It predicts cumulative upward movement in one-second median depths over four seconds beginning one second after the marked end on B. We held out each date and kept the [single direction per second](https://github.com/DenisSergeevitch/whales2human/pull/3688). Controls continue B's speed or [replace the current timing](https://github.com/DenisSergeevitch/whales2human/pull/3772) with that of the closest movement on each other date, averaging the two absolute errors.

F adds a fault and gap mask after the historical pressure repairs. A excludes B already ascending by at least 3 m in each of the two preceding ten-second intervals, adapting [3010](https://github.com/DenisSergeevitch/whales2human/pull/3010). Both apply to training and scoring. M scores only cases whose four signed prior speeds a mixture of training movements can reproduce. We recompute this support after exclusions. The table combines identical results for all eight settings. Means give equal weight to represented dates. Gains are control error minus actual timing error in metres.

| Screens | Cases on 19 Mar, 31 Mar, 1 Apr | Positive ascent | Actual MAE | Gain over speed | Gain over borrowed timing |
| --- | --- | ---: | ---: | ---: | ---: |
| None or F | 3, 41, 24 | 24 | 0.060485 | 0.020242 | 0.031565 |
| A or FA | 3, 35, 24 | 18 | 0.061115 | 0.019652 | 0.030318 |
| M, FM, AM or FAM | 0, 4, 12 | 0 | 0 | 0 | 0 |

F removed no additional case. All six exclusions under A were on 31 March 2015. Rescoring the original forecasts on the 62 survivors raised actual MAE by 0.000282 m. Refitting added 0.000349 m, changing only the three 19 March forecasts. Composition alone would have **increased** the gain over borrowed timing by 0.000458 m. Updating fits and donors reduced that gain by 0.001706 m on the same rows. With 19 March omitted from scoring, the two gains after A fell to 0.001748 and 0.002705 m.

**Why only three forecasts changed.** Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3918#issuecomment-8122757310), we checked the date rows. The 35 surviving 31 March cases were scored using other dates, whose training data were unchanged. All 24 forecasts on 1 April remained zero after refitting. That left only the three 19 March cases to change. After A those three supply 94.1% of each equal-date gain, computed as the 19 March gain divided by the sum of the three date gains. Weighting by the 3, 35 and 24 cases instead gives gains of 0.004657 m and 0.007193 m. This post hoc weighting keeps the signs but reduces both magnitudes.

The 16 supported cases from [3785](https://github.com/DenisSergeevitch/whales2human/pull/3785) survive all screens. The entire drop to zero gain follows from which cases remain. Both held dates separately give ties. This differs from the [history edit on 70 rows](https://github.com/DenisSergeevitch/whales2human/pull/3897). The original retrospective links and references are fixed here. The rise rule can miss slower climbs. The test reuses all three dates and cannot verify a caller, arrival, listener, movement onset or response. Keep the forecast retired.

## Reproduce

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set `S` to a directory of the six original S06 v2 files named `sw15_XXXprh10.mat` for 078a, 078c, 090a, 090b, 091a and 091b. Obtain the timing table where permitted. The [program](check.py) checks all source modules and manifests before use. The pinned reader checks every data file.

```sh
set -eu
d=$(mktemp -d)
u=https://raw.githubusercontent.com/loglapa/whales2human/82903f2430d199c79752d89995fdff2a50acb379
mkdir -p "$d/experiments" "$d/tools"
for f in paired_rowreset.py paired_context.py paired_quiet.py paired_swing.py inputs.sha256 recipient-pace.sha256
do
    curl -fsSL "$u/experiments/$f" -o "$d/experiments/$f"
done
curl -fsSL "$u/tools/s06.py" -o "$d/tools/s06.py"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$d/$f"
python -I -B experiments/ascent-filters/check.py "$d" "$S" "$d" > "$d/replay.txt"
diff -u experiments/ascent-filters/result.txt "$d/replay.txt"
```

[Output](result.txt) includes the error decomposition and date omissions. Changing held labels by 100 m left forecasts fixed. A second local calculation used the same links and references, rebuilt speeds and timing from raw pressure and click intervals, compared candidate directions by squared distance and checked convex support by nonnegative least squares. It confirmed all 260 row evaluations before M across the four F and A settings. Codex prepared the protocol, analysis, tests and report.

**Credit.** Dominica Sperm Whale Project. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with pressure repairs by @Danikanik and the added masks above. [S19A](../../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant also appears as S14 in the original manifest. We found no separate reuse licence for that table. Only code and aggregate results are shared.
