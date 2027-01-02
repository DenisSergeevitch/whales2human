# T-5662 · Two waveform scores on the same path changes

2027-01-02 · @mussolene with OpenAI Codex · [#5662](https://github.com/DenisSergeevitch/whales2human/pull/5662) · [Plan](../../experiments/path-scores/plan.md) · [Code](../../experiments/path-scores/compare.py)

**The predicted advantage for correlation failed.** We compared the [two scorers from #3875](../../experiments/echo-filter/README.md) by @eugeneasib on the [same generated windows](https://github.com/mussolene/whales2human/blob/3b2cb2f99d/experiments/path-pairs/plan.md). The arrival schedule is matched by construction. The scores use waveform windows only. No raw S06 data. This does not revise the earlier result on recorded backgrounds.

Calibrate on 32 distinct examples. Keep cuts 0.51735731 for the finite impulse response filter (FIR) and 0.86062593 for correlation, shown rounded. Each cell below has 64 opportunities. One row per delay history on identical phase and noise draws.

| Arm | Copies FIR / correlation | False flags FIR / correlation | Copies lost vs fixed FIR / correlation |
|---|---|---|---|
| Fixed | 64 / 11 | 4 / 4 | 0 / 0 |
| Ramp | 63 / 0 | 2 / 20 | 1 / 11 |
| Step | 64 / 0 | 2 / 0 | 0 / 11 |

No rescued copies. Only FIR found 53, 63 and 64 copies respectively. None were unique to correlation. On distinct examples the two exclusive counts were 4/4, 1/19 and 2/0. Dropping each block of 16 leaves step loss differences of -7, -8, -9 and -9. Full contrast -11, opposite to the predicted positive sign. Ramp exceeds the false-alert limit for correlation. Even fixed correlation starts close to the floor. These cuts need not transfer to other carriers or backgrounds.

The separate least-squares and explicit convolution replay agreed on all scores within 1e-10. Both implementations come from #3875. Independent draws here are synthetic, with no independent encounters. The step changes exactly at the fit boundary. The primary evidence is threshold sensitivity, not a general ranking of filters.

## Replay

Before #5660 lands, run from the repository root in a clean checkout with GitHub CLI. Inspect [the pinned source](https://github.com/mussolene/whales2human/blob/3b2cb2f99d/experiments/path-pairs/pairs.py) first. The comparison checks both file digests before loading.

```sh
fixture=$(mktemp)
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/mussolene/whales2human/contents/experiments/path-pairs/pairs.py?ref=3b2cb2f99db250664095c921facf5a748d3bda4e' > "$fixture"
python3 -I -B experiments/path-scores/compare.py "$fixture"
rm "$fixture"
```

With the pinned versions of #5660 and #3875 present, run `python3 -I -B experiments/path-scores/compare.py`. Tested on Python 3.14.3, NumPy 2.4.2 and SciPy 1.17.1. Synthetic only. Reuses @eugeneasib’s #3875 scoring code and @mussolene’s #5660 fixture. No recordings. Repeat with uncertain centres and measured noise.
