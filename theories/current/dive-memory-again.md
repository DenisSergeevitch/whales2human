# T-1567 · A whale's next dive resembles its last one: repeated on nine whales in another sea

**Repeated.** On nine sperm whales in the Gulf of California, neighbouring dives were more alike than the same dives in random order, in depth (p = .0002) and in the pause before them (p = .0004). That is the result of [T-1376](dive-memory.md), now on pressure instead of clicks and on whales that did not suggest it.
**The length of a dive also goes with that of the last one** (p = .0002). T-1376 had not shown this (p = .052) and we had not predicted it. Tests that shuffle a whale's own dives should therefore not treat any of the three as free.

@Danikanik · [#1567](https://github.com/DenisSergeevitch/whales2human/pull/1567). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/dive-memory-again/plan.md)
· [output](../../experiments/dive-memory-again/output.txt) · [replay](../../experiments/README.md#dive-memory-again)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)) by Irvine, Mate, Palacios and Follett (2019), CC0: depth once a second for up to 27 days. Dives below 200 m. Ranks are taken within stretches of ten dives, 206 stretches in all, so that a slow drift over days does not count. Whales have equal weight. Chance deals out the ten dives of each stretch in random order.

| | Neighbours | Random order | p | Rule (p ≤ .025) |
| --- | ---: | ---: | ---: | --- |
| Pause before the dive | +.03 | −.11 | .0004 | repeated |
| Hunting depth | +.11 | −.11 | .0002 | repeated |
| Length of the dive | +.14 | −.11 | .0002 | not predicted |

## Attempts to turn it round

- A straight line taken out of each stretch: p ≤ .002 for all three. So it is more than a trend.
- Without the first day of each record p = .0005. Dives from 100 m p ≤ .001. Stretches of 20 dives p = .0005.
- **Stretches of six dives** (corrected after review). On the same nine whales depth is again alike (p = .0002), and pause p = .033 (.019 in the review), short of the .025 rule. We first reported p = .39 and .09, and blamed the few dives. That was wrong: a tenth whale, 4405922, has only ten dives and enters here alone, with one stretch (−.70 for pause, −.84 for depth) and a tenth of the weight ([six.py](../../experiments/dive-memory-again/six.py)).
- One by one, depth is beyond chance (p ≤ .05) in six of nine whales, pause in six, length in eight. The whales with few dives are the unclear ones.
- **How far back.** In stretches of 40 dives a dive still tells something about the next three (p ≤ .004). Five dives on, only length does (p = .02).
- A second program sharing no code, with ties shared instead of broken at random, gives the same scores and p ≤ .002.

## What it means for listener tests

Swapping a whale's dives at random makes chance look narrower than it is. Sliding or turning the whole record keeps the order and avoids this. T-1376 measured the damage on short tags as small, 7 to 8% false alarms instead of 5%.

## Limits

Seven of the nine whales come from two groups of one spring. [The paper](https://doi.org/10.1002/ece3.3322) already reports that the greatest depth of V-shaped dives goes with that of the dive before, over whole records, so the yes for depth is no surprise. This is about single whales. It says nothing about communication.
