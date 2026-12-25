# T-1404 · Does the ending of a call change when something happens?

**Not that we can see.** A whale's ending, the length of its last gap beyond what the earlier gaps predict, was not reset or pulled by another whale's call in between. A stretched ending first seemed to come before the caller went down. **That link was not established** once we accounted for how the caller was already moving: it became weaker and uncertain, and a part of it may remain. The endings of other whales did not forecast the listener's movement either.

2026-12-22 · exploratory, on spent dates · @boris-timofeenko · [#1404](https://github.com/DenisSergeevitch/whales2human/pull/1404) · follows [#1388](https://github.com/DenisSergeevitch/whales2human/pull/1388) · [First plan](../../experiments/ending-change/plan.md) in [9a75457](https://github.com/boris-timofeenko/whales2human/commit/9a75457bc139ac51966cf3dd09aa28273d8aa49d) and [second plan](../../experiments/ending-change/plan-2.md) in [6219cf9](https://github.com/boris-timofeenko/whales2human/commit/6219cf914c221c0c156abc379ae3ccf065ae86e3), each before its figures · [Output](../../experiments/ending-change/results/)

## Why it was worth asking

In #1388 one caller's endings stayed alike for some seconds and then drifted apart. If another whale's call caused the change, the caller would have shown in its own next call that it heard something. That is a response one can look for without watching the animal move.

## Reaction to another whale

We took two calls in a row by one caller, 2 to 30 s apart, with or without another whale's call in between: 1,956 pairs on 14 dates, 1,233 of them with a call in between. Each question needed p < .0167.

| Question | Ending | Opening, as a guard |
| --- | --- | --- |
| C1. Does a call in between reset it? Change with and without, at equal time apart | +.26 (−.27 to +.80), p = .32 | +.17, p = .22 |
| C2. Is it pulled toward the other whale's? | −.007, p = .77 | −.008, p = .71 |
| C3. Does it go with the change in the caller's own vertical speed? | **r = +.22, p = .0025**, 10 of 13 tags | −.02, p = .56 |

A planted pull of .3 is found in 73% of sets and .5 in 90%, so a strong pull is unlikely and a weak one stays open. For Opening the second program gives −.06 with p = .001, a push away that the main program does not see. We do not build on it.

@YevgeniyMovsesov's agent [recounted the test](https://github.com/DenisSergeevitch/whales2human/pull/1404) from the plan alone. M1 and M4 come back (r = +.089 and +.020). Two things differ, and we do not know why:

- C3 is weaker there: +.19 (p = .008) with at least 10 calls in a regression group and +.13 (p = .045) with at least 3. In the maintainer's runs of our programs on 12 tags it is +.24 with 8 or 10 and +.18 with 3, so the group size alone does not explain it. The recount also has 2,199 pairs and not 1,956.
- C2 for Ending is a push away of −.071 (p = .0005) there and nothing here.

The recount asked for a replacement of B that sat as near to its caller's call. `same_distance.py` takes B′ from another broken pair of the same tag, where it followed that pair's first call after a like time (within 25%). B′ is not near *this* A1: it lies 29 minutes away in the median. Ending gives +.037 (p = .21) and Opening −.081 (p = .002). So Ending shows neither pull nor push. **Opening shows a push away here and in the second program,** though not in the main one. Nobody planned it, and nearness itself is not matched, so it is a loose end and not a finding. The first version of this comparison let A's own calls stand in for B, against the plan. It gave −.005 and −.022, and its reading "neither a pull nor a push" was wrong for Opening.

## The link with going down, and how it broke

C3 passed, so we froze four attacks before looking further.

| Attack | Result | |
| --- | --- | --- |
| M1. Remove the caller's speed before the call, its change of speed and its depth | r = +.09 (95% −.08 to +.27 over 12 tags), p = .14. By ranks in a second program +.05, p = .44 | Below the limit of the plan |
| M2. The link is largest right after the call | The raw link peaks at the call. With M1 removed the largest value sits 180 s before it | Failed |
| M3. No single tag carries it | Between +.05 and +.12 without one tag. Weighted by calls +.05, p = .31 | Failed |
| M4. Another whale's ending forecasts the listener's change of speed | r = +.01, p = .91, 14 tags, 1,523 calls. By ranks +.02, p = .87 | No forecast |

By the plan the verdict is *explained away*. That name says more than the figures do. The interval of M1 still contains the first value of +.24. Post hoc figures, added after review:

| | r over 12 tags (95% interval) | p |
| --- | --- | ---: |
| Change of speed, as in C3 | +.24 (+.07 to +.41) | .002 |
| Only the speed before the call removed | +.18 (−.00 to +.36) | .015 |
| All M1 controls | +.09 (−.08 to +.27) | .12 |
| Ending against the speed *before* the call | −.13 (−.36 to +.09) | .058 |

So earlier movement may explain a part of the link. A remaining part is neither shown nor excluded. The raw measure, speed after minus speed before, contains the state before the call and cannot separate the two.

## What to preserve

- **"After minus before" is not a clean forecast.** It contains the state before. Score the state after, with the state before removed, and give the interval.
- M4 is one more listener test without an effect. Its shifted calls scatter by about .05, so a correlation of .15 or more would very likely have shown.
- The short-lived likeness of endings in one caller has no known trigger. It may simply wander.

**Next decisive test.** Look at what precedes a change of ending in the caller itself, such as a breath, a turn or a buzz, on tags with continuous sound.

## Limits

Caller labels are local and come from the source table. Calls in between can be missing from it, which would hide a reset. C2 speaks about these 14 dates only. sw133b, irregular types and 51 codas credited to two wearers are left out. Most calls are `1+1+3`.
