# T-2695 · Does a verified coda predict a quiet listener's next call?

**Status: proposed and untested.** No candidate event outcomes have been inspected or scored. New synchronized recordings and permissions remain unconfirmed.

## Hypothesis

After at least 60 seconds of continuous listener-side silence, a coda with a verified direct arrival from an independently identified caller may raise the chance that the listener starts its own coda within the next 30 seconds, beyond its recent calling, movement, and shared conditions.

This predicts a vocal restart after a quiet interval. It is distinct from [T-2256 / #2256](https://github.com/DenisSergeevitch/whales2human/pull/2256), which tested a pause in already steady calling, [T-2637 / #2637](https://github.com/DenisSergeevitch/whales2human/pull/2637), which compared same-coda repetition with and without another call, and [T-2691](https://github.com/DenisSergeevitch/whales2human/pull/2691), which uses a sustained dive as the listener outcome.

## Planned test

The [frozen plan](../../experiments/quiet-listener-restart/plan.md) requires a known caller/listener crosswalk, an independently supported direct path with echo checks, validated listener-onset detection, controls that share the same 60-second quiet interval, and a power simulation specific to the 30-second restart endpoint. It excludes S08 and the S19A/S06 Dominica encounters used in the nearest prior tests.

## Evidence and next step

No eligible new encounter, arrival, or listener outcome is available. Candidate leads in [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending. A result would support a forecast association only; it would not show that the listener heard the coda or that the coda caused the restart. Stop if identity, arrival, coverage, permission, or power conditions fail. No discovery or progress check changes.

Owner: @weals-theater · [#2695](https://github.com/DenisSergeevitch/whales2human/pull/2695)