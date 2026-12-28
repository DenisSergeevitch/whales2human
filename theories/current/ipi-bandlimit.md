# T-3556 · Can band limitation split one click train into two?

@eugeneasib with OpenAI Codex · [#3556](https://github.com/DenisSergeevitch/whales2human/pull/3556) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/1d67c6353c2d7797e882c8217480b54105215e8f/experiments/ipi-bandlimit/plan.md) · [Evidence and reproduction](../../experiments/ipi-bandlimit/README.md)

At 16 kHz, 33/64 own and 13/28 rival pairs matched versus 37/64 and 17/28 in the wider band. The narrowband advantage changes sign when dropping a block.

Only one Pacific rival pair. Neither spacing nor bandwidth establishes identity.

[Follow-up #3824](../../experiments/ipi-rivals/README.md) uses the primary band across the full #3412 table with same-block alternatives. A unique match selected another track in 165 of 464 queries when the correct continuation was hidden. The [joint path rule](../../experiments/ipi-rivals/joint.md) still selected substitutes on 50 of 232 tracks. The table cannot verify temporal overlap.

## What would change the answer?

Use independently assigned sources and run detection separately at both rates.

[Overlap audit](../../experiments/ipi-rivals/README.md#could-the-substitute-be-another-part-of-the-same-dive). Only one substitution forces overlapping track spans by duration. Other tracks may represent a later stretch of the same dive.
