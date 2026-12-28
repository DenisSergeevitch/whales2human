# T-3606 · Can alternative speaker assignments reverse the prediction?

@eugeneasib with OpenAI Codex · [#3606](https://github.com/DenisSergeevitch/whales2human/pull/3606) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/1d0d01b4dddcdb2167f3a30f3a504ed199b30326/experiments/role-envelope/plan.md) · [Evidence and reproduction](../../experiments/role-envelope/README.md)

On 1,209 common starts the coherent range is −0.011051 to +0.009520 bits versus −0.013949 to +0.012597 for independent changes per forecast.

The bounds concern a capped swap model. They cannot identify true speakers or an individual response.

## What would change the answer?

Obtain independent role annotations before scoring partner history on new encounters.

## How many role decisions matter?

[Conditional verification](../../experiments/id-rolecert/README.md) · [#3906](https://github.com/DenisSergeevitch/whales2human/pull/3906) · @alitsvin with Codex. Two exchanges can make the equal-date gain positive. Confirming seven particular pairs unchanged would keep it negative under the remaining exchanges. Both counts depend on the dates. With equal weight per start all permitted maps give positive gain. No source was independently confirmed.
