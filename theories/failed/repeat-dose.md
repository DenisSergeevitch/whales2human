# T-1280 · Does hearing a rhythm twice in a row win a whale over more often?

[PR #1280](https://github.com/DenisSergeevitch/whales2human/pull/1280) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/repeat-dose-plan.md) · [Replay](../../experiments/README.md#t-1280--repeat-dose)
· parent [T02](../current/shared-rhythm.md) · **exploratory, reused recordings**

**No sign of it.** When two whales were using different coda types, the listener took up the other's
type after 66 of 467 repeated types and 21 of 223 types the other whale had only just switched to. That looks like
14% against 9%, but repeated types are also the common ones. Once that was accounted for, repetition
made adoption **3.1 percentage points less likely, 95% interval −5.4 to +3.1**.

## Result

| Dates | Adopted after a repeated type | Adopted after a changed type | Cue, adjusted | Mirror (codas not yet heard) | Brier score without → with cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 | 66/467 | 21/223 | **−0.031 [−0.054, +0.031]** | +0.020 | 0.12021 → 0.12040 |
| Later, 7 | 20/139 | 5/64 | +0.008 [−0.064, +0.068] | +0.047 | 0.11718 → 0.11787 |

The mirror repeats the test with the other whale's *next* two codas, which the listener could not have
heard. It scores higher than the heard pair on both sets of dates. Shared habit is enough to produce the raw difference.

The later dates give a small positive score, but it is below their mirror and adding the cue raises
forecast error. By the frozen rule they are inconclusive. All listed development variants are
negative and every interval includes 0. sw061b supplies 477 of the 690 cases; without it the score
is −0.007 [−0.080, +0.048].

The [plan](../../experiments/repeat-dose-plan.md) gives the definitions, exclusions, nearest earlier tests and the
synthetic check. A separate NumPy recount with its own code reproduced the development counts and scores.
Source: Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment). The recordings are those of
[T-473](../failed/rubato-pull.md), [T-1164](../current/joiner-tempo.md) and many others, so this is not independent evidence.

## What this cannot exclude

[Order audit, #3155](../../experiments/repeat-order/README.md) · In 54 of 690 development and 8 of 203 later comparisons, B's previous coda ended before both calls from A. Neither subset reached 60 repeats and 60 switches. The interval below concerns the original mixed orders.

- **An effect of up to about 3 percentage points** on these dates.
- **Longer runs.** We compared two in a row with a fresh change, not five or ten in a row.
- **Slow adoption** that shows only after the listener's next coda.
- **Hearing.** A tag recording a coda does not show that another whale heard it, and missing
  annotation is not silence.

## Next decisive test

Exchanges between identified whales with different habitual types, where the type repeated is **uncommon** in the group. Only then does adoption separate from shared habit.
