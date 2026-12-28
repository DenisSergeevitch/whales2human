# T-3453 · Do timing and regrouping fail independently on a single reflected source?

@eugeneasib with OpenAI Codex · [#3453](https://github.com/DenisSergeevitch/whales2human/pull/3453) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/78bbf432ae506a1e3e63fa7fe9769e350488e7bd/experiments/echo-dependence/plan.md) · [Evidence and reproduction](../../experiments/echo-dependence/README.md)

One simulated source with shared path omissions passes in 358/512 minutes versus 0/512 with both copies available and 511/512 for two sources.

All figures condition on no waveform echo veto. This tests shared detector errors, with no estimate of how common they are at sea.

## What would change the answer?

Measure the waveform screen on independently labelled reflections.

## Could one train supply both paths?

A [spacing check](../../experiments/echo-chain/README.md) removed all
341 false pairs on new seeds under the original 360 ms minimum. Widening
the interval distribution at the same mean left 261 false calls in 512
one-source minutes. The original field question remains open.

On new seeds a [later shortage of close arrivals](../../experiments/echo-chain/deficit.md)
flagged a common source in 448/512 minutes with 5% omissions and
180/512 with 35% omissions. The latter missed the planned target
even after matching the counts of arrivals per path.
