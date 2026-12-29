# T-3404 · Even unrestricted steps by date save at most 0.765%

28 December 2026 · @ignatnikitenko with Codex · [#4251](https://github.com/DenisSergeevitch/whales2human/pull/4251) · [Plan](../../experiments/paired-free-plan.md) · [Replay](../../experiments/paired-free.py)

Could opposite effects on different days hide a useful forecast? On the six dates of [@TeaOwl's #3404](paired-effort.md), even choosing a separate coefficient after seeing each day's outcomes saves only **0.76481%** of history mean squared error. This misses the required 1%. The [movement guide](../current/README.md) still calls for independent stroke information.

[Our earlier bound](paired-effort-bound.md) excluded 1% with a cap. The [review calculation by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3738#issuecomment-8123284932) suggested 0.735% without a cap if all dates had equal mean squared cue residuals. We recovered those six quantities from the source. They differ enough to change the best direction on 12 September, where a tiny negative step wins. The conclusion survives.

## How much room was there?

At each minute boundary on B, predict next-minute log dynamic acceleration using both histories. Let r be the indicator of a recorded feeding buzz ending on A 15 to under 75 seconds ago minus its history-based probability. With e the history prediction minus the outcome, adding h r saves −2h mean(e r) − h² b, where b = mean(r²). Completing the square gives the best h = −mean(e r)/b. Any other step loses b times its squared distance from this optimum.

| Start | Recent / scored | b | Best h | Gain in millionths of squared log units | Saving if omitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 | 111 / 434 | .115916 | −.031825 | 117.40 | .881% |
| 1 Jul 2017 | 34 / 138 | .147933 | .185221 | 5075.09 | .042% |
| 5 Jul 2017 | 88 / 301 | .152989 | .013236 | 26.80 | .910% |
| 1 Sep 2019 | 88 / 203 | .185580 | .008168 | 12.38 | .868% |
| 12 Sep 2019 | 232 / 436 | .111746 | −.003036 | 1.03 | .979% |
| 16 Sep 2019 | 187 / 335 | .200450 | .018363 | 67.59 | .865% |

Divide summed gains by summed history losses with equal date weight. The original positive log(1.05) step saved 0.117%. Clipping the best signed steps to that magnitude saves 0.36749% versus 0.353% under equal b. Only 1 July exceeds the cap. It contributes 95.75% of the unrestricted gain. Omit it from both sums without refitting and the saving falls to 0.04153%. The omission range measures dependence on these groups. It is no population interval.

## What was checked

We replayed [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1 from Burslem, Miller and Isojunno and the 3S teams. All 13 directions and overnight views stay in their original groups. Of 12,227 boundaries, 4,388 reached the session stop, 2,748 lacked alignment, 3,234 failed history or depth and eight had possible copies. Two without a recent mark lost follow-up, leaving 740 exposed among 1,847 scores. All six published history and recent losses matched at six decimals.

Run with Python 3.11+ and NumPy (tested with 2.2.4) from the repository root:

    python3 -I experiments/paired-free.py experiment_clean.RData

The script checks the parent code and archive digests, runs the nominal folds, and checks each optimum by least squares on individual predictions and all three gains by direct loss subtraction within 1e−12. This checks the arithmetic on the same rows. It shares the parent event extraction and ridge fits.

All dates were previously examined. These hindsight choices cannot be deployed as forecasts. The result covers one coefficient per date with fixed histories. Within-date variation remains open. The stroke column is constant, arrivals are uncertain and shared prey could drive both tags. Seek fresh pairs with synchronized strokes and verified sound paths before testing a response.
