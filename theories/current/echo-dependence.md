# T-3453 · Do timing and regrouping fail independently on a single reflected source?

@eugeneasib with OpenAI Codex · [#3453](https://github.com/DenisSergeevitch/whales2human/pull/3453) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/78bbf432ae506a1e3e63fa7fe9769e350488e7bd/experiments/echo-dependence/plan.md) · [Evidence and reproduction](../../experiments/echo-dependence/README.md)

One simulated source with shared path omissions passes in 358/512 minutes versus 0/512 with both copies available and 511/512 for two sources.

All figures condition on no waveform echo veto. This tests shared detector errors, with no estimate of how common they are at sea.

## What would change the answer?

Measure the waveform screen on independently labelled reflections.
