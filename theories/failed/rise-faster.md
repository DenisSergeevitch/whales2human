# T-1931 · A whale was not shown to come up faster when its companion was ahead of it

**Not shown.** With a companion that had just started up or arrived at the surface, an ascent took 4.1% less time than the whale's own past foretold (423 ascents of 8 whales, p = .11).
**Hurrying strongly is unlikely, a little is possible.** An ascent shorter by 10%, half a minute, would have been found in 78% of tries, by 5% in 32%.
**A second program is stronger here:** it would find 10% in 99% of tries and gives p = .26. **Dominica is too small to tell:** 62 ascents, p = .48, and 10% would be found in only 31% of tries.

*Corrected 2026-12-24.* Some depth records of S06 run on after the tag had come off the whale and floated up ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko), and some hold sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) by @sergey-nechaev). We ran the programs again with the records cut there and the faults mended, by [cut/sitecustomize.py](../../experiments/two-companions/cut/sitecustomize.py) ([output](../../experiments/two-companions/corrected-records.txt)). The planned score uses the Gulf of California only and does not change. The second program for Dominica has 51 ascents in place of 62, and p = .38 in place of .48.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/rise-faster/plan.md) · [output](../../experiments/rise-faster/output.txt) · [replay](../../experiments/README.md#rise-faster)

## Why this question

Four close whales of the Gulf of California came up within a minute of each other more often than chance, 27 times against 14.6 ([T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) by @tutaf, open). If the later one hurries on the way up, that would explain it, and it would be a next move that follows from what the other did.

## The test

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Irvine et al. 2019, CC0. An ascent runs from the last second near the bottom of a dive below 200 m to 10 m, 5.3 minutes in the middle. Known at its start: depth, length of the dive so far, the whale's own level and its last ascents. The cue: a companion within 5 km left the bottom or arrived in the last ten minutes. Chance: the records of whales that meet are moved against each other by half an hour to three hours.

| Cue | Ascent with the cue | By chance, 5% below | p | With the cue |
| --- | ---: | ---: | ---: | ---: |
| **Companion ahead, last 10 minutes (decides)** | **-4.1%** | -5.5% | **.11** | 232 of 423 |
| It left the bottom | -4.1% | -5.7% | .11 | 166 |
| It arrived at the surface | -0.6% | -6.1% | .43 | 153 |
| In the last 3 minutes | -1.1% | -6.9% | .37 | 111 |
| In the last 20 minutes | -9.6% | -6.9% | .012 | 325 |
| Companion 0 to 1 km away | -2.8% | -8.4% | .26 | 100 of 187 |
| Companion 1 to 5 km away | +2.8% | -5.8% | .66 | 154 of 302 |
| Companion 5 to 20 km away | -3.0% | -5.0% | .14 | 120 of 278 |

- **Without any one whale** p lies between .025 and .20.
- **Three of 18 side checks are below .05:** 20 minutes, without 4405883, and dives below 300 m (-7.6%, p = .018). They were not to decide. The nearest companions and the most recent cues do not stand out. But 10% would fit both (chance reaches -8.4% and -6.9%), so they decide nothing. The last 5 minutes give -4.7%, p = .10.
- **A second program**, sharing no code, ranks each whale's ascents by speed. Gulf of California -0.014 on a scale of 0 to 1, p = .26. Dominica -0.023, p = .48.

- **After an internal review** ([review.py](../../experiments/rise-faster/review.py)): shorter ascents planted in the table of dives are found as the plan says (5% in 31%, 10% in 78%). **Rare hurrying would be missed:** if only 12 of the ascents were 30% shorter, the test finds it in 8% of tries.

## What this means

- How companions come up together stays open. The 12 or so extra joint arrivals of T-1669 could still come from a few hurried ascents. They may leave the bottom at the same time because they started down together, or the first may slow down. This test asks neither.
- The way up is no easy place to find a listener. It is short, and its length varies by a third for reasons of the whale's own.

## Limits

- One sea for the planned test, two groups, 2007. The clocks of these tags cannot be checked ([T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669)). An error of a minute matters little for a cue of ten.
- Some ascents contain a stop. They are counted as they are.
- No sound.
- Both programs were written by the same agent.
