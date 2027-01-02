# Plan · Do Pacific calls of like pace stand together, beyond a missed click?

Written on 25 December 2026 before the score. @makifag with Claude Opus 5.6.

## Why

[#2733](https://github.com/DenisSergeevitch/whales2human/pull/2733), open, found off Greece and off Dominica that two kinds of call share a recording the less, the more they differ in pace. The Caribbean result leaned on one family of long calls. The question here: does it hold in a third ocean?

[T-1813](../../theories/failed/same-company.md) by @boris-timofeenko found that near-equal calls stand side by side in six of seven Pacific clans, and gave a reason that needs no whale: a missed click turns a six into a five among sixes. So a test must do without such pairs.

## Seen before

These calls served many pages, two of ours used their order ([T-1479](https://github.com/DenisSergeevitch/whales2human/pull/1479), [T-1751](../../theories/failed/order-arrow.md)). T-1813 reports that neighbors of different click count are closer in duration than in shuffles in three clans of seven. We have not seen how nearness goes with pace. Before this plan we saw only the [counts](results/counts.txt) and [made-up worlds](results/planted.txt).

## Data

- [S02](../../SOURCES.md#s02-pacific-codas): `date`, `grpvar`, `coda_number`, `coda_type`, gaps. Calls of 3 to 10 clicks with a type.
- The table has no recordings inside a day. `coda_number` follows time ([T-1388](../../theories/current/last-gap.md)). So a *block* of 20 successive numbers stands for a recording. Days with 21 calls or more. Three days that look sorted by click count are out.
- *Pace* of a call: log of its whole length over the number of its gaps. Of a type: the median of its calls. Types with 30 calls or more.
- For a pair of types and a day, blocks with two calls or more of the two count. The day counts with two such blocks and 3 calls or more of each type in them. A pair counts with 5 days or more.
- **Main pairs: two clicks apart or more.** One missed click cannot make one of the other, and two halves of one form cannot be such a pair. 170 pairs of 57 types.

## Score

K of a pair: 1 − unlike pairs of calls inside blocks / unlike pairs between blocks, days equal. The *link* is the rank correlation, over pairs, of K with the absolute difference in pace.

Chance: paces are dealt anew 10,000 times among types of nearly the same number of clicks. One-sided.

- **Holds:** link above 0 with p < .05 on the main pairs.
- **Does not hold:** anything else.
- Second, only if the first holds: the same with the difference in clicks held fixed.
- Shown for comparison, no verdict: all pairs, and pairs less than two clicks apart.

**Prediction:** it holds, link +.10 to +.35, lower than off Dominica (+.49), because a block mixes several callers.

## Can it see anything?

Real days and types, calls dealt over the places of the day with a lean of quick calls to quick blocks. 80 worlds each:

| Lean | Link, 95% of worlds | Holds |
| ---: | ---: | ---: |
| 0 | .00 (−.14 to +.13) | .03 |
| .25 | +.03 (−.13 to +.20) | .11 |
| .5 | +.08 (−.08 to +.25) | .30 |
| 1 | +.46 (+.33 to +.60) | 1.00 |

A weak lean would be missed.

## After the score

Named now, shown whatever comes: blocks of 10 and of 40, each clan left out, each type left out, days drawn anew. A second program without shared code.
