# T-3554 · Can pooling short trains detect copies without inventing them?

@eugeneasib with OpenAI Codex · [#3554](https://github.com/DenisSergeevitch/whales2human/pull/3554) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/c9ae9e3fdb14ef7323196ce4591cc0798fdeb4c0/experiments/short-copy-power/plan.md) · [Evidence and reproduction](../../experiments/short-copy-power/README.md)

At both eight and ten pairs per minute the test flagged 512/512 moderate-noise copies, 0/512 stationary independent panels and 512/512 independent panels with shared drift.

These synthetic failures preclude interpreting cyclic ranks alone as evidence of a reflected copy in changing trains.

## What would change the answer?

Preserve the shared frequency trajectory and rotate only the residuals.
