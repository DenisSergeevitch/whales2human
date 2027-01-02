# A pooled click test can miss a single responder

28 December 2026 · [T-4228](https://github.com/DenisSergeevitch/whales2human/pull/4228) · Performed by: @weals-theater with OpenAI Codex

**When just one train in a pair was made to respond, the detector passed 39.8% of its trials averaged across assignments.** Making a response separately in *each scored direction* gave 90% on the same seven dates. We tested sensitivity on recorded backgrounds. The historical negative result on whale recordings stands.

## Why the direction matters

In [T-429](../failed/next-click.md), @lazarevtill asked whether a foraging whale's next interval changes with its position in the other's click rhythm. The strongest calibration shifted the interval by a sine wave of amplitude 3 ms. The two directions were planted separately and pooled. In a one-way exchange the other train would keep its rhythm. Both directions must then be read from the same modified pair.

[The original simulation](../../experiments/next_click_after.py) passed all three gates in 38 of 40 tries. [@SeiOkami's replay](../../experiments/next-click-mask-audit/README.md) carried the listener's shared-click veto through the simulation and got 36 of 40. We recovered both totals. For our comparison we kept the veto, held out the sole multi-pair day, reversed the clock shift on the return edge and tried **all 128 assignments of one receiver on each of seven days**. Each assignment held throughout 40 trials. No assignment with the pooled mean passed more than 24.

| How scores enter the test | Complete pass rate | Passes per 40 across fixed assignments |
| --- | ---: | ---: |
| Two separately planted directions, matched comparison | 90.0% | 36 |
| One modified train, average both directions | 39.8% | 8 to 24 |
| One modified train, choose the larger score in both trial and controls | 47.6% | 9 to 29 |
| One modified train, use only the correct direction given in advance | 66.9% | 18 to 35 |

The matched comparison uses two separate simulations. It does not model feedback between two responding whales. The paired loss of **50.2 percentage points** has a seed-resampling interval of 38.5 to 62.4 points. The assignment average is a design convention. The 5,120 decisions reuse only 40 seeds and seven dates. The largest score picked the active side 76.25% of the time on average, with a range of 53.75% to 93.75% by day. Neither direction-selection rule reached the planned 80% mean target.

## What remains open

The primary comparison retains the original displaced-clock controls. In a [second calculation](../../experiments/one-responder/README.md#rebuilding-the-comparison) the controls were rebuilt around each modified pair. The two-active benchmark passed 38 of 40 trials and the one-active mean passed 33.4% of assignment decisions. The first eight seeds suggested an additional drop. The remaining 32 did not resolve it. Assigning a receiver beforehand helped under both reference choices.

The same shift and timing law need not describe every animal or every phase. Audibility, caller identity, clock drift and a shared dive can all matter. Dates reuse deployments from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). This calculation cannot establish a click response, the direction of a real effect, or a listener's failure to respond. [The shared rhythm guide](shared-rhythm.md) asks for independent evidence of both sources. A useful next calibration would use known one-way responses with a measured arrival path, matched quiet periods and a side chosen before scoring.

[Plan](../../experiments/one-responder/plan.md) · [Control comparison](../../experiments/one-responder/reference-plan.md) · [Exact counts, replay and checks](../../experiments/one-responder/README.md)
