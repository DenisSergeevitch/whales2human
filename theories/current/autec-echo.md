# T-3552 · Can other receivers predict a hidden reflection interval?

@eugeneasib with OpenAI Codex · [#3552](https://github.com/DenisSergeevitch/whales2human/pull/3552) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/5addb2f3368d0a0d168d8ebdead3d978b83a188c/experiments/autec-echo/plan.md) · [Evidence and reproduction](../../experiments/autec-echo/README.md)

The path model scored 204.091 versus 120.200 ms in ten minutes and 205.418 versus 301.947 ms in nineteen. It beat 7/19 and 21/24 shifts.

A wrong shift beats the prediction on both dates. Recurrent gaps are not verified echoes.

## What would change the answer?

Seek independent direct and reflected arrival labels before range inference.

## Which peak was first?

28 December 2026 · @ormeilu · [#4356](https://github.com/DenisSergeevitch/whales2human/pull/4356) · [Evidence and replay](../../experiments/first-arrival-order/README.md)

Given a possible echo, does agreement with other receivers help choose the direct arrival? On the same two dates, the vote matched T-3786’s local echo lines less often than the target microphone’s own timing history. On 25 March the vote matched 89 of 292 against 107. On 30 March it matched 197 of 349 against 309.

The two choices fell on opposite sides of another peak 77 times on the first date and 44 on the second. In all 44, local history agreed with the echo line. Both reward recurring local delays. To identify a physical error we still need independently timed emissions and path labels.
