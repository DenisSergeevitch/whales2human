# T-1282 · Do exchanges that begin with matching codas last longer?

[PR #1282](https://github.com/DenisSergeevitch/whales2human/pull/1282) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/matched-start-plan.md) · [Replay](../../experiments/README.md#t-1282--matched-start)
· parent [T02](../current/shared-rhythm.md) · **exploratory, reused recordings**

**No sign of it.** After a second whale answered with the same coda type as the first, a median of 17.5
codas followed. After a different type, 19 did. Allowing for the common type 1+1+3, matched starts were
followed by *fewer* codas: **−0.464 in log count, 95% interval −1.049 to +0.255**.

## Result

| Dates | Matched starts (median codas after) | Different starts (median codas after) | Cue, log count | Mirror (exchange read backwards) | Forecast error without → with cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 | 32 (17.5) | 36 (19) | **−0.464 [−1.049, +0.255]** | −1.399 | 1.2775 → 1.1679 |
| Later, 7 | 14 (18) | 22 (12) | +0.077 [−0.690, +0.790] | +0.067 | 0.5585 → 0.6133 |

The negative sign is **not** evidence that a match shortens an exchange. The interval includes 0. The same
rule read backwards, from the last codas of an exchange, gives a larger negative value, so on these dates
long exchanges simply mix more types. The two longest, with 256 and 293 codas remaining on sw061b, both began
with different types. Without that date the score is −0.238 [−1.435, +0.454].

The cue does lower forecast error on the development dates, but in the direction opposite to the prediction, and it
raises error on the later ones.

The [plan](../../experiments/matched-start-plan.md) gives the definitions, exclusions, nearest earlier tests and the
synthetic check. A separate NumPy recount with its own code reproduced the development counts and scores.
Source: Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment). The recordings are those of
[T-473](../failed/rubato-pull.md), [T-1164](../current/joiner-tempo.md) and many others, so this is not independent evidence.

## What this cannot exclude

- **A longer exchange after a match.** The interval allows about 29% more codas. With 68 exchanges
  only a large effect would show.
- **Cut files.** Most files hold one exchange, so the end may be missing. The listed check on exchanges
  away from file edges has five cases and says nothing.
- **Matching in tempo rather than type.**
- **Hearing.** A tag recording a coda does not show that another whale heard it, and missing
  annotation is not silence.

## Next decisive test

At least 200 complete exchanges, with recording continuing past the last coda and both callers identified.
