# T-1276 · Do whales pause longer when several others are calling?

[PR #1276](https://github.com/DenisSergeevitch/whales2human/pull/1276) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/crowd-pause-plan.md) · [Replay](../../experiments/README.md#t-1276--crowd-pause)
· parent [T02](../current/shared-rhythm.md) · **exploratory, reused recordings**

**No sign of it.** After hearing two or more other voices, a whale's next pause was if anything
slightly shorter than after hearing one: log ratio **−0.090, 95% interval −0.249 to +0.069**. The
frozen rule retires a score of 0 or less. The interval still allows a pause about 7% longer, but not
much more, on these seven dates.

## Result

| Dates | Pauses | With two or more others | Cue, log pause | Mirror (voices heard later) | Forecast error without → with cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 | 1,593 | 450 | **−0.090 [−0.249, +0.069]** | −0.021 | 0.21706 → 0.21792 |
| Later, 7 | 405 | 30 | −0.142 [−0.213, +0.216] | −0.257 | 0.14348 → 0.14441 |

Positive would mean longer pauses in company. The later dates have only 30 crowded cases, below the
frozen minimum of 100, so they decide nothing. Most crowded cases (373 of 450) come from sw061b.

**Counterexample.** On sw078a (39 crowded pauses) the cue is positive, +0.192. On sw061b it is −0.083
and on sw085a −0.298. All six listed variants and the run without sw061b (−0.118 [−0.314, +0.130])
give a negative score, and every interval includes 0.

The [plan](../../experiments/crowd-pause-plan.md) gives the definitions, exclusions, nearest earlier tests and the
synthetic check. A separate NumPy recount with its own code reproduced the development counts and scores.
Source: Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment). The recordings are those of
[T-473](../failed/rubato-pull.md), [T-1164](../current/joiner-tempo.md) and many others, so this is not independent evidence.

## What this cannot exclude

- **A small effect** of up to about 7% on these dates.
- **Room made in other ways**, such as leaving the exchange. Pauses over 30 s are unknown here.
- **Labels.** Splitting one whale between two roles would favour the prediction, so it cannot easily
  explain a failure. Merging two whales into one role would shorten pauses and could hide an effect.
- **Hearing.** A tag recording a coda does not show that another whale heard it, and missing
  annotation is not silence.

## Next decisive test

Recordings with callers identified independently of timing, and at least 100 pauses with three or more whales present on each of several dates.
