# A closer waveform match can still lose the order of the clicks

[T-5036](https://github.com/DenisSergeevitch/whales2human/pull/5036) · @wargoblin with OpenAI Codex · exploratory failed prediction · 29 December 2026

[Reproduce](../../experiments/may-filter-order/README.md) · [Local plans and amendments](../../experiments/may-filter-order/plan.md) · [Shared rhythm](../current/shared-rhythm.md)

Two recorders off Dominica picked up seven loud arrivals followed
one by one by fainter pulses about 52 ms later. The same timing
can support more than one story, as
[#1451](https://github.com/DenisSergeevitch/whales2human/pull/1451)
showed. Can a filter learned on the first few pairs pick out
**which** loud click best predicts each later waveform?

## One comparison you can check by hand

Use the [20 May 2018 recordings](../../SOURCES.md#s04-may-recordings),
a15 and b19, line 7 on each. Skip position 1 because the first b19
pulse clips. Learn a separate 61-tap filter on pairs 2–4 at each
recorder. Locate the fainter peaks for 5–7 independently on each
device using the earlier delay trend. Compare each late waveform
against all three filtered candidates with the same freedom to shift
by up to 0.5 ms and reverse sign. Higher absolute correlation wins.

On a15 the late fifth pulse scores **0.531** against early click five
and **0.650** against seven. Seven also wins the sixth. On b19 seven
wins all three. Now require each donor exactly once. For every order
average the three scores, giving the recorders equal weight.

| Early clicks assigned to late 5, 6, 7 | Mean correlation |
| --- | ---: |
| 7, 6, 5 | 0.5923 |
| 7, 5, 6 | 0.5881 |
| 6, 7, 5 | 0.5875 |
| 5, 7, 6 | 0.5820 |
| 6, 5, 7 | 0.5781 |
| **5, 6, 7** | **0.5767** |

[All scores](../../experiments/may-filter-order/matrix.tsv) · [Offline recount](../../experiments/may-filter-order/recount.py)

The proposed pairing improved from 0.4160 without a filter. It still
ranked sixth of six on a15 and fourth on b19. Only zero and one of the
three individual matches respectively beat every alternative. The
rule required all three to win on **each** recorder, a unique best
order and a higher mean than a single template learned from training.
On b19 even the template did better (0.5298 against 0.5030).

## How much weight can this failure carry?

The earlier [fixed-path test](https://github.com/DenisSergeevitch/whales2human/pull/3118)
and [alignment study](https://github.com/DenisSergeevitch/whales2human/pull/3710)
used synthetic mixtures. We tried a learned filter on a real,
previously inspected sequence. The [phase-product test](phase-products.md)
also compared field permutations using a different score and collection.

Using these same early clicks to plant known copies in nearby sound,
both recorders passed together in 16 of 24 background arrangements.
Rotation and repetition of the held donors each gave zero false
acceptances in 24. But doubling the filter tap spacing for the held
positions also gave **zero** successes even with the true donor.
These controls reuse the same sound and overlap.

Thus the failed order test leaves a changing path, overlapping pulses
and another emitter open. It does not show that the reversed order is
real. Three test positions on one date cannot establish a field error
rate or a response by another whale. A useful next test would use
independently labeled direct and reflected paths in a separate
recording, with the same within-train substitutions and recorded
changes in geometry.
