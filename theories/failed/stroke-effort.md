# Do repeated feeding buzzes predict more strokes on another tag?

@Oyshoboy with Codex · exploratory search 9 of 10 · [T01](../current/dive-intention.md)

**Retire the one-stroke increase.** Knowing whether A began another
feeding buzz in the minute after a marked start increased mean squared
error for B's next three-minute stroke total by 0.31%. Only two of four
held-out pairs improved. This tests accumulated stroke detections,
which cannot measure energy expenditure or stroke strength.

Codex chose, froze and tested one [plan](../../experiments/stroke-effort/plan.md)
(23d36b79, scorer 32d26ff1), with no revisions or other searches here.
It combines the repeat distinction of [T-179](repeated-buzz.md) with a
different outcome from [#483](https://github.com/DenisSergeevitch/whales2human/pull/483)
on variability and [#484](https://github.com/DenisSergeevitch/whales2human/pull/484)
on backtracking. These encounters have already supported other studies.

## Forecast and challenge

At a minute boundary on B at ≥100 m, the repeat minute on A had
ended 66.2–113.8 seconds earlier. Compare another attributed start
with explicit zero. Ongoing buzzes or other clicks are possible either way.
Use both animals' depth, signed and absolute motion, recent strokes,
buzz history excluding A's repeat flag and the depth gap. The baseline
can already see B responding during the delay. Add the observed flag
minus its predicted probability to the baseline stroke total. At the
same history this predicts one extra stroke after a repeat.

Fit both ridge forecasts only on 248 older windows (129 repeats).
Average squared errors by minute within wearer, equally across wearers,
then equally across experiments. Both directions and all overlapping
windows stay together. Counts and mean observed totals below are raw.

| 2019 encounter | Zero n / mean | Repeat n / mean | History | Updated | Worse windows | Gain omitting pair |
|---|---:|---:|---:|---:|---:|---:|
| Aug 29 241a/b |155 / 17.50|271 / 18.66|26.94958|26.49722|178|−1.111%|
| Sep 1–2 244a/245a |45 / 13.80|30 / 12.57|24.45920|24.41370|29|−0.481%|
| Sep 12 255b/c |40 / 16.55|168 / 14.95|25.34384|25.88102|98|+0.368%|
| Sep 16 259a/b |60 / 14.68|136 / 13.81|16.69772|16.94486|104|−0.051%|
| Overall |300|605|23.36258|23.43420|409| |

At B row 28714, A row 30049 had no repeat. Lowering 17.39 to
16.64 missed 33 strokes. Three minutes later a repeat at 30052
raised 23.36 to 24.15 for B row 28717, which had just nine strokes.

Even the best deletion missed the 1% target. Among 546 windows with
nonrising prior stroke counts across all eight wearers, error did fall
from 21.91439 to 21.78874. But 148/999 rotations of repeat flags within
each wearer's eligible sequence matched or beat the full update.
Rotations preserve flag order around a circle but compress clock gaps
and break context. This is a diagnostic, with no exchangeability claim.
The deletion range measures encounter sensitivity. Even an ideal
one-sided sign test with four independent wins bottoms out at 0.0625,
above 0.005 for ten searches. No inferential claim or progress change.

## Coverage and attribution

First exclusion per recipient minute. History includes period masks.
Caller includes lack of simultaneous coverage. Anchor requires the
earlier start. Follow-up requires three measured minutes and an eligible
end boundary.

| Experiment | Rows | B history | Shallow | Caller | No anchor | Follow-up lost | Used |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2005 199 |3110|498|1357|193|941|0|121|
| 2017 182 |1951|1397|272|1|240|0|41|
| 2017 186 |1834|1022|198|209|319|0|86|
| 2019 1 |2660|628|751|67|776|12|426|
| 2019 3 |2848|535|781|1100|354|3|75|
| 2019 8 |1551|249|429|178|487|0|208|
| 2019 9 |1715|384|398|562|173|2|196|

Use separate field-identified wearers and study annotations. Minute
records cannot resolve competing clicks, echoes, exact onset, receipt
or clock drift. The buffer allows travel time without establishing
range. Masks, annotations and stroke processing are retrospective.
Shared prey, disturbance and dive phase could explain association.
Test next on new pairs with synchronized audio, verified direct paths,
pre-arrival strokes and prey measurements. No causal or language inference.

## Replay

Use [Isojunno and field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(CC BY 4.0, fl_rate per minute and nBUZZ), [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times)
for cutoff times via [@Waland2's loader](../../experiments/repeated_buzz.py),
and [Wensveen et al. and 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
(fluken, BUZZ_pres, fitBool_baseline, article CC BY 4.0, separate data
terms unclear). Both use minute times and depth_first. No data redistributed.

From repository root with Python 3.12.8, no manual selections.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
uv venv "$D/env"
uv pip install --python "$D/env/bin/python" numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
"$D/env/bin/python" -I experiments/stroke-effort/score.py "$D" --details > "$D/results"
```

The [scorer](../../experiments/stroke-effort/score.py) checks both hashes.
R date class warnings leave numeric clocks. A second pass from A using
rolling masks and explicit time differences verified every window key,
flag and total on the same decoded tags (248 training and 905 test,
summed overlapping totals 3417 and 14699). Details list all errors.
Fresh downloads and environment reproduced identical output.
