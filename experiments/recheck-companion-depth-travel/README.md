# Companion depth did not improve the next-hour GPS forecast

On **81 near cases**, adding the companion's recent pressure history raised median absolute error from **0.260 to 0.293 m/s**. The block-weighted mean error saving was **−0.009 m/s** (95% stability interval −0.032 to +0.013). The fitted contrast was **+0.175 m/s** for a companion spending at least 15 of the past 20 minutes at ≥200 m, opposite the planned decrease of at least 0.10 m/s. Under the [registered rule](plan.md#comparators-and-decision), the forecast did not show the proposed improvement. The coefficient interval summarizes fitted contrasts across these blocks. It omits refitting uncertainty and does not establish faster travel.

On the **66 cases** with a same-block control, the real window saved **0.005 m/s** and the older window on the same tag saved **0.012 m/s**. The real-minus-control saving was −0.007 m/s (−0.030 to +0.015). Twenty-seven profiles changed the binary cue. This control preserved the receiver's history, measured positions and outcome coverage. A persistent feeding phase or local current could still explain both cues.

## Coverage by sensor

Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0 1.0. Both files match the [frozen digests](plan.md#records-and-forecast-issuance). The two reused 2007 deployments form one conservative inference group. [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929), [#3243](https://github.com/DenisSergeevitch/whales2human/pull/3243), [#1656](https://github.com/DenisSergeevitch/whales2human/pull/1656), [#2544](https://github.com/DenisSergeevitch/whales2human/pull/2544), [#2430](https://github.com/DenisSergeevitch/whales2human/pull/2430) and [#3068](https://github.com/DenisSergeevitch/whales2human/pull/3068) provided earlier results. The new result was scored locally after plan registration and before a public draft. All results are exploratory.

| Stage | March | April | Total |
| --- | ---: | ---: | ---: |
| Quality B GPS fixes | 318 | 1,153 | 1,471 |
| B fixes with previous step | 285 | 1,003 | 1,288 |
| Spaced B anchors | 82 | 221 | 303 |
| Outcome GPS fix in the horizon, all anchors | 59 | 185 | 244 |
| Complete B pressure histories, all anchors | 81 | 221 | 302 |
| Closest A had a past fix, all anchors | 80 | 220 | 300 |
| Complete A pressure among those with a past A fix | 80 | 220 | 300 |
| Near A and both pressure histories | 76 | 34 | 110 |
| Near A, both pressure histories and endpoint GPS | 54 | 27 | 81 |

The spatial screen also placed 136 anchors at 3–20 km, 54 beyond 20 km and three without an A fix. Ninety-four GPS rows failed the satellite screen. There were four pressure discontinuities and no duplicate or nonfinite pressure samples within the windows. On near anchors the endpoint was present for 22/30 high-depth cues and 59/80 low-depth cues. All 29 near outcomes lost after issuance lacked a GPS endpoint. The near endpoint was a median 57.6 min after issuance, and A's latest GPS fix was a median 8.8 min old (up to 50.2 min) on scored cases. Those locations apply at the fix times.

## Accuracy and sensitivity

Savings are paired block-weighted mean absolute error reductions. Reported errors and savings use m/s. Blocks describe within-archive stability, and the block intervals condition on the predictions already fitted. Positive savings favor adding the pressure cue.

| Comparison | Scored rows | Median GPS baseline error | Median augmented error | Saving | Cue coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| Near companion, with B pressure in baseline | 81 | 0.260 | 0.293 | −0.009 | +0.175 |
| Near with an older pressure window available | 66 | 0.288 | 0.282 | +0.005 | +0.229 |
| Farther companion, with B pressure in baseline | 117 | 0.284 | 0.286 | −0.001 | +0.057 |
| Calibration, add B's own pressure to its GPS history | 243 | 0.231 | 0.219 | +0.007 | |
| Near, pressure clock of A −120 s | 81 | 0.260 | 0.284 | −0.009 | +0.030 |
| Near, pressure clock of A +120 s | 81 | 0.260 | 0.299 | −0.006 | +0.097 |
| Near, omit the pair flagged for clock uncertainty | 69 | 0.310 | 0.310 | −0.013 | +0.192 |

The near model beat its baseline on 37 rows and lost on 44. The mean saving was −0.009 m/s in March and −0.010 m/s in April, and ranged from −0.012 to −0.006 after dropping each receiver. Removing the largest block gave −0.011 m/s. Neither clock shift changed the set of scored near cases, but the earlier shift changed six cues and the later shift changed 12. The slope's numerical size depends on the clock. On the larger calibration, adding B's own pressure gave a small saving with a stability interval of −0.003 to +0.016 m/s. Removing the most influential receiver moved the calibration saving to −0.003 m/s.

Pressure and GPS came from separate sensing channels. The archive leaves prey, drift and underwater proximity unobserved. GPS has 59 missing endpoints on the 303 issued GPS anchors, and the score applies only to endpoints observed. The results do not assign a signal, a sender or a listener. A future test would need independent deployments with denser simultaneous tracks and measurements of shared feeding conditions.

## Replay

Use Python 3.11 or newer with NumPy (replayed on Python 3.11.9 and NumPy 1.26.4) and the two pinned files in `INPUT_DIR`. No external services or manual classifications are required.

```sh
python -I -X utf8 experiments/recheck-companion-depth-travel/score.py INPUT_DIR
python -I -X utf8 experiments/recheck-companion-depth-travel/check.py INPUT_DIR
```

Both implementations check the input digests. The scorer tests truncation at all 303 anchors and inserts altered samples at and after the cutoff on an eligible anchor per receiver and deployment and uses sorted pressure arrays, haversine distance and the ridge normal equations. The checker rebuilds all rows from the raw files with timestamp-keyed pressure lookups, unit-vector distances and a separate least-squares formulation. It agrees on the cases, paired predictions and principal summaries for all seven comparisons. To recover the complete private miss list, add `--cases CASES.json` to both runs and select the rows under `fits.near` where `abs(y - real) > abs(y - base)`; unsupported or censored opportunities are in `coverage_rows`. The scorer writes the ledger and the checker verifies it. Keep that file private.
