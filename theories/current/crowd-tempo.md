# T-PRNUM · Do whales shorten their codas when several others are calling?

[PR #PRNUM](https://github.com/DenisSergeevitch/whales2human/pull/PRNUM) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/crowd-tempo-plan.md) · [Replay](../../experiments/README.md#t-PRNUM--crowd-tempo)
· parent [T02](shared-rhythm.md) · **exploratory, reused recordings**

**Inconclusive, and any effect is small.** With two or more other voices around, codas of the same
type by the same whale were 2.2% shorter than with one: **+0.022 in log duration, 95% interval −0.031 to
+0.030**. The forecast gained almost nothing. On these dates the data leave room for a shortening of at most
about 3%.

## Result

| Dates | Codas | With two or more others | Shortening, log duration | Mirror (voices heard later) | Forecast error without → with cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 | 1,443 | 381 | **+0.022 [−0.031, +0.030]** | +0.013 | 0.01113 → 0.01112 |
| Later, 7 | 369 | 19 | −0.005 [−0.070, +0.169] | −0.009 | 0.00294 → 0.00299 |

Positive means shorter. The estimate is carried by sw061b, which has 321 of the 381 crowded codas
(+0.024). Without it the sign turns: −0.007 [−0.062, +0.027]. On sw078a, the next largest date, codas were
longer in company (−0.055).

**One listed variant excludes 0:** codas of whales other than the tag wearer, +0.028 [+0.011, +0.071].
We do not count it. It is one of eight variants, its mirror from voices not yet heard is almost as
large (+0.021), and the frozen plan forbids using a variant to rescue the verdict.

The [plan](../../experiments/crowd-tempo-plan.md) gives the definitions, exclusions, nearest earlier tests and the
synthetic check. A separate NumPy recount with its own code reproduced the development counts and scores.
Source: Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment). The recordings are those of
[T-473](../failed/rubato-pull.md), [T-1164](../current/joiner-tempo.md) and many others, so this is not independent evidence.

## What this cannot exclude

- **A shortening of up to about 3%.** Our simulation planted 6% and recovered 4.3%.
- **A tempo shared by the group** that is fast when many call. The mirror of similar size points that way.
- **Fewer clicks instead of faster ones.** Type is held fixed, so a switch to a shorter type is not seen.
- **Hearing.** A tag recording a coda does not show that another whale heard it, and missing
  annotation is not silence.

## Next decisive test

At least 100 crowded codas on each of several new dates with identified callers. The present estimate rests on one date.
