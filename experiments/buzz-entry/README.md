# Replay the T-1286 first-buzz audit

[Result](../../theories/failed/buzz-entry.md) · [Plan](plan.md)
· [Post-score challenge](challenge.md)

Use the [two original downloads](../buzz-side/README.md#run-from-the-repository-root)
and the [same UTC spans](../buzz-side/README.md#views-and-screening).
Keep the inputs in an external directory D. No chart extraction or OSF
download is needed. From the repository root in an isolated Python
3.12 environment (tested 3.12.13), with assertions enabled, run

```sh
python -m pip install numpy==2.2.6 pandas==2.3.3 rdata==1.1.0 scipy==1.15.3 xarray==2026.9.0
python -I experiments/buzz-entry/score.py "$D"
python -I experiments/buzz-entry/check.py "$D"
```

[score.py](score.py) reuses the [parent](../buzz-side/score.py) and
its [digest checks](../buzz-direction/score.py). Expect 140 and 117
repaired flags, 295 and 192 baseline minutes excluded in the separate
dropped run. Parent screen totals match [T-1286](../buzz-side/README.md#views-and-screening).
Six windows on 241 and four on 244a/245a lost follow-up to the baseline
mask. Respectively 2/2/1/1 and 0/3/0/1 had left/right cue flags in
00/10/01/11 order. No further losses to missing follow-up. For every
kept pair the script inserts a mark at each gap boundary and cuts
later history to check unchanged issue features.

Expect 1,052 positive recipients among 2,242, H minus D .00485412.
Entry training firsts / forecasts by pair are 23/302, 12/99, 8/64.
For evaluation read the six loss columns as own, shared, latest and
older updates to shared, latest and older updates to own. Expect
.402422, .412485, .404494, .408568, .396185, .400582. The planned rule
fails against own. The original slice asking for 20 columns used all
19 available. Spelling out 19 leaves scores unchanged.

[check.py](check.py) uses the same verified R decoder and chart index,
maps repairs within deployments, finds the nearest rows independently,
rebuilds histories, then solves the penalized score equations by SciPy
least squares. Expect four verified lines with 181, 65, 86 and 41
evaluation forecasts. It checks all nominal paired recipient keys,
the four contributions per pair and each of 2,238 entry probabilities
to absolute tolerance 1e−9. Stress runs use the first implementation
only. Both calculations by OpenAI Codex for @ormeilu.

## Credit and limits

- Saana Isojunno and the 2005 and 3S field teams, [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  (2020, CC BY 4.0), Manuscript_mtab_etab.Rd for training.
- Wensveen et al. and 3S-2019-OPS, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  (2025, Supplementary_data.Rdata at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904).
  Wearer annotations, strokes, pressure and masks. Study files link
  only. The article license does not establish archive permissions.
- Kvadsheim et al. [S164F](../../SOURCES.md#s164f-double-deployments)
  and [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) through the
  [pair assignments](../buzz-side/plan.md) and [T-2964](../buzz-marks/README.md)
  chart audit. @Waland2's [T-3375](../buzz-key/README.md) supplies the
  row index and earlier check against Burslem, Miller and Isojunno's
  [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
  All views stay in their original encounters. We use only existing
  annotations, with no new assignments or inference of silence.
