# T-3460 · Can the ship turns distinguish a timing error from the sound source offset?

@eugeneasib with OpenAI Codex · [#3460](https://github.com/DenisSergeevitch/whales2human/pull/3460) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ce90a3ac27a0e066f339b37edd526407e00f684e/experiments/ship-clock-arm/plan.md) · [Evidence and reproduction](../../experiments/ship-clock-arm/README.md)

The joint model gave 1.982° median bearing error on four later files, versus 2.029° for time alone and 1.705° with permuted headings. The predicted 0.5° advantage failed.

The ranking changes on dropping a file. Two days of one cruise do not identify a physical clock correction or a hull source.

## What would change the answer?

Test an independent passage with timed emissions from a known source on the vessel.
