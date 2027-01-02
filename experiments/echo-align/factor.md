# Delay drives the rank loss, either change breaks the signed cutoff

@alitsvin with Codex. [Plan](factor-plan.md) · [Counts](factor.csv) ·
[Parent scoring](align.py) · [#3118](../recheck-shared-echo-path/plan.md).

Each entry gives **paired wins / echo calls / replacement calls** out of
200 per count. All fits valid, no ties. The combined cell matched every
original drift array exactly and reproduced the [drift totals](align.csv).

| Drift draws | Signed shared | Filtered aligned | Unfiltered relaxed |
|---|---:|---:|---:|
| Neither | 200 / 167 / 0 | 200 / 160 / 0 | 198 / 158 / 84 |
| Delay only | 41 / 0 / 0 | 200 / 161 / 0 | 197 / 159 / 84 |
| Sign only | 192 / 0 / 0 | 200 / 162 / 0 | 197 / 158 / 84 |
| Both | 50 / 0 / 0 | 200 / 159 / 0 | 197 / 159 / 84 |

Removing any one of the 100 reused components in both roles left a
79.1–80.6 percentage point signed win loss under delay alone and
3.1–4.1 points under sign alone relative to neither. Effects interact.
Reversing one channel on click four preserved most signed rankings
yet lost every echo at the frozen fixed-panel thresholds. Alignment
kept all rankings correct while missing 38–41 echoes. Changing the
signal before normalization also changes the noise scale under clipping
at window edges. This tests the synthetic construction only, with
known windows and filters drawn from the fitted family.

Run from repository root with the [parent inputs](plan.md).

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -IB experiments/echo-align/factor.py S07 stereo-caller-label.sha256
```

An optional final directory locates align.py when working across checkouts.
