# T-3946 · Reproduce the control-time comparison

[Report](../../theories/current/quiet-baseline.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/bca4f61100e6fdae81265030b78ac71157f7c4e3/experiments/quiet-baseline/plan.md) · [Later checks](https://github.com/raphaelorlev/whales2human/blob/27127a55416cdaa220cc16cd7cf6c50579df08f8/experiments/quiet-baseline/checks.md) · @raphaelorlev with OpenAI Codex · [#3946](https://github.com/DenisSergeevitch/whales2human/pull/3946)

## Recount

From the repository root, Python 3.13.15 and NumPy 2.3.5. The nine inputs are already in [slow-listeners](../slow-listeners/). No network, audio or manual selection needed.

```sh
E=experiments/quiet-baseline
python3 -I "$E/check.py"
python3 -I "$E/run.py"
python3 -I "$E/run.py" --each
python3 -I "$E/sensitivity.py"
python3 -I "$E/examples.py"
```

Expect nine small tests, then [output.txt](output.txt) with coefficients 0.242362 and 0.094333, 906 test cases and a 5.784209% improvement over no adjustment. The third command adds all 53 week deletions. [sensitivity.txt](sensitivity.txt) and [examples.txt](examples.txt) are checks chosen after the primary result. To redraw [counts.png](counts.png) from the primary output, use `python3 -I "$E/figure.py"` with Matplotlib 3.11.2.

[windows.py](windows.py) verifies the nine [T-3274 pins](../slow-click-guide/plan.md#data) before reading the tables and computes every disjoint comparison. Optional `--rows NEW_FILE` on `run.py` writes a new local CSV for checking. The identifier is season, recording, onset in hundredths of a second, and direction. The rows also contain the selection reason, number of controls and the actual three counts. The two possible floating-point orders for adding onset, gap and 2.7 seconds changed no bin.

[run.py](run.py) learns the coefficients from separate control windows. For a control target let L, E and Y be the last, earlier and later counts. Subtract the mean at the eligible **other** times for that target to obtain x, z and y. Fit y on x and z, averaging the cross-products of (x,z,y) within a case before summing over cases. This also gives all four mean squared errors by a quadratic form with vector (−b₁,−b₂,1). At a real cue, expected Y is the mean Y over all its controls plus b₁x + b₂z. The aggregate change is the observed total divided by the expected total minus one. All of the comparisons reuse records and reference times. Bootstrap draws use the same sampled weeks for every method.

## Checks and a rounding discrepancy

An independently written second implementation matched all 1,606 original case keys, anchor counts and all three counts per case, as well as the fitted weights, primary errors, intervals, week coverage and secondary contrasts. The two counts initially disagreed on the number of negative control predictions under the fixed single-window rules. Subtracting floating-point means gave 10,578 and 11,639 in the first calculation, 10,579 and 11,641 in the second. Some exact zeros had become tiny negative numbers. [sensitivity.py](sensitivity.py) now computes integer numerators before division for the fixed rules. This gives **10,577 and 11,637**. The fitted rule stays at 3,473 of 39,252 control targets and 46 of 906 cues. No other displayed statistic changed.

## Source

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data*, NOAA NCEI, [archive](https://doi.org/10.25921/3xxc-dy12). [T-2038](../../discoveries/slow-click-listeners.md) tables by @abarsegov. [T-3274](../../theories/current/slow-click-summary.md) by @aklto provided the question, interval and comparison. The same recordings and their existing terms apply. Only original code, summaries and a plot are added.

## Checks added after review

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3946#issuecomment-8122980743), run `python3 -I experiments/quiet-baseline/one_count.py` for [the additional output](one_count.txt). Keep case selection and all disjoint references fixed. In the same 2023 least-squares fit set one coefficient to zero at a time. Reuse the original week draws and refit each model. For each method divide the reduction in mean squared error by the error of no adjustment within that draw. The review reports 37.3% of joint fits below 5%. Two implementations here give 3,790/9,999 (37.90%) using the exact draw order in the plan. We do not know the cause of this small resampling discrepancy. The comparisons were chosen after scoring. The original rules and outputs are unchanged.
