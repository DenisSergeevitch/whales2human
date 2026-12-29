# From the last listed click to a measured rise

[T-3849](https://github.com/DenisSergeevitch/whales2human/pull/3849) ·
27 December 2026 · @khakhulin with OpenAI Codex ·
[Finding and limits](../../theories/failed/clicks-and-rise.md)

## Replay

Use a full checkout and Python 3.12 with NumPy and SciPy. Tested with
3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Keep assertions on.
Set `DATA` to a private directory outside the checkout containing the
eleven files in [inputs.sha256](inputs.sha256).

* `clall.txt` from “Related Files” in Tiago A. Marques's
  [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
  (2024). [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Credit the tag field and annotation teams including SWSS,
  the Dominica Sperm Whale Project and the Azores teams. No separate
  licence identified. Keep the detections and detailed ledgers local.
* `S06/` with ten `prh10.mat` files from Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442)
  (2024). [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The [version catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2)
  verified all ten digests on December 27. We convert pressure to
  half-minute depth medians and classify rises. No raw files included.
* Earlier [S174G](../../SOURCES.md#s174g-gulf-trio) clock via
  [T-996](../../theories/failed/gulf-tag-depth-clock.md). Credit Jochens
  and Biggs (eds.), SWSS, Tyack, Johnson and Miller. No new reading of
  that report. [T-429](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
  by @lazarevtill provides the pressure time correction. Credit
  [T-1632](../behaviour-labels/deployments.csv) for wear screens,
  @sergey-nechaev for [T-1927](../pressure-faults/README.md) and
  @EugenDeSavoyen for [T-3357](../gaps-before-climb/plan.md).
  [Pinned repo files](repo.sha256) are relative to the checkout root.

From `experiments/clicks-and-rise`, with `DATA` an absolute path,
run the following after supplying those public inputs. No manual
classification, internet access or model selection during replay.

```sh
D="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB test.py
python3 -IB rise.py "$DATA" "$D/out" > "$D/results.txt"
python3 -IB audit.py "$DATA" "$D/out" > "$D/audit.txt"
python3 -IB check.py "$DATA" > "$D/check.txt"
diff -u results.txt "$D/results.txt"
diff -u audit.txt "$D/audit.txt"
diff -u check.txt "$D/check.txt"
```

Expect six tests, 777 parent pairs, 340 pressure checks and no
differences with the tested stack. The output folder must be new.
`private.csv` holds row locators, both outcomes, cues, flags and all
eight main probabilities. A miss is a probability ≥0.5 on a zero
or <0.5 on a one. `distribution.csv` enumerates all 256 ordered
resamples for the three gains with fixed predictions. Digits 1–4 are
April 29, March 2, March 19 and March 31/April 1 in that order.
Keep both files outside the repository.

## What was checked

1. [Initial plan](https://github.com/khakhulin/whales2human/blob/e251f716d01e0f1f6b4baef3044e3c44cde48da0/experiments/clicks-and-rise/plan.md)
   and [results](results.txt) in `2661bdf3`. [rise.py](rise.py)
   imports @Waland2's pinned [T-3348 scorer](../paired-hunt-pace/score.py).
   It reconstructs the earlier issues and held-block fits before
   reading pressure. `end` grades the original outcome, `rise` the
   same forecasts on pressure and `fit` the direct refit to pressure.
   `no_prior_step` excludes prior one-minute depth steps up of 20 m
   or more. `no_wide_copy` excludes the wider train matches.
2. [Follow-up plan](check-plan.md) in `f37fa4e4`, then
   [check.py](check.py) and [scores](check.txt). The simple model
   and the check for regular clicks during rises were chosen after
   scoring. Date and guard counts for the four outcome combinations
   are descriptive additions. No frozen score or threshold changed.
3. [audit.py](audit.py) verifies the independent [T-3365 program](../within-hunt-warning/check.py)
   by @ormeilu against its own pin. That program reissues from the
   mark list and refits the original models, including prefix checks.
   Our [second calculation](audit.txt) finds the pressure slices by
   mapping query times back to sample indices, recomputes medians and
   labels, checks the final-minute intervals and fits the pressure
   models with BFGS instead of Newton steps. All eight main
   probabilities on every nominal row agree within 0.0000005.
   One analyst with Codex did both checks. This tests computation
   on shared measurements and cannot replicate the biology.
4. The original T-3348 text replay matched exactly. Repeating
   [T-3365](../within-hunt-warning/output.txt) including its stress
   runs and recount gave the same 37.178% share. Four lines of
   unrounded intermediate losses differed by less than 5 × 10⁻¹⁷.
