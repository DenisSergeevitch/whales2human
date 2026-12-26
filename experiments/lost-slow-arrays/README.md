# T-2564 · Counting does not explain why whales click faster in company at the arrays of the Gulf of Mexico

[T-2564](../../discoveries/crowd-pace.md) by @abarsegov found 2.3% less time between clicks (1.2 to 3.6) for each doubling of the whales around, with even tracks. In [#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864) we saw that counting alone can make such a slope at single recorders. The arrays of T-2564 tell whales apart by direction. **Here it hardly happens.**

- **We gave each of its 923 whales a new pace that knows nothing of company** and sent their clicks through its program. The slope that comes out is -0.14 to +0.11% in 32 kinds of made-up sea. What is left of the real one is -2.2 to -2.4%, below 0 in all 32. **By the [plan](plan.md) the result stands.**
- **The made-up whales are too sturdy** when clicks go missing. So after the score we took slow whales out by force. At the worst rate T-2564 measured, 1.9% of the whales for each 1% of pace, **-1.5 to -1.7% is left, still below 0.** Only at 4% does the range reach 0.

**This rules out one rival, not all.** Size, food and season can still make the slope, and T-2564 itself does not think whales speed up when company comes. Its check on whales heard alone stays open.

Owner @cheack, with a Claude Code agent.

## The planned test

Each sea keeps every real whale's time, direction, evenness and share of missed clicks. Fast and slow come in shared spells of 4 or 48 hours. Eight mirrored pairs of each kind ([output](score.txt)).

| | Slope without a link | Left of -2.3% (-3.6 to -1.2) |
| --- | --- | --- |
| 16 seas that look like the real files (4 to 6% off) | -0.12 to +0.10% | -2.2 to -2.4%, upper ends -1.1 to -1.3 |
| 16 with half as many clicks missed again (13 to 14% off) | -0.14 to +0.11% | -2.2 to -2.4%, upper ends -1.0 to -1.3 |

A planted slope of -2.3% comes back as -2.27%, so subtracting is fair. Whales with nobody else at the same time have no vote: -2.8% (-5.9 to 0.2) in the real files, nearly the same is left, and there the planted slope comes back as -2.13%.

## Tried to break it

All after the score.

**Are made-up whales lost as easily as real ones?** T-2564 [changed the real clicks](../crowd-pace/thin.txt) and counted again. We did the same ([output](forced.txt)). Whales lost for each 1% of slower clicking:

| | Real files | Made-up |
| --- | --- | --- |
| Time stretched by 10 and 20% | 0.5 and 0.7% | 1.3 and 1.3% |
| 10 and 20% of the clicks left out | 1.9 and 1.4% | 0.1 and 0.0% |

Slower clicking costs the made-up whales more than the real ones, missing clicks cost them nothing. Rougher angles or silent spells did not change that. **So the planned seas alone prove less than the plan hoped,** and we forced the loss:

| Slow whales lost for each 1% of pace | Slope without a link | Left |
| --- | --- | --- |
| 0.6% | -0.2 to -0.3% | -2.0 to -2.1%, upper ends -0.9 to -1.0 |
| **1.9%, the worst in T-2564** | **-0.6 to -0.8%** | **-1.5 to -1.7%, upper ends -0.4 to -0.6** |
| 3% | -0.9 to -1.0% | -1.3 to -1.4%, upper ends -0.1 to -0.3 |
| 4% | -0.9 to -1.2% | -1.1 to -1.4%, upper ends -0.2 to +0.1 |

**Harsher seas** ([output](after.txt)). All of the pace shared, much slower whales or half as many whales again: -0.12 to +0.03%. All of these at once with twice the clicks missed: -0.8%, but that sea looks little like the real files (28% off). The real slope would need -1.2%.

**Not one kind of file.** Without files of one or two whales the real slope is -2.2% (-3.8 to -0.8), without files of twelve or more -2.3% (-4.4 to -0.1).

## Why are the arrays different?

At a single recorder a whale counts once it has 25 clicks in two minutes, among all others. An array listens in each direction and asks for eight minutes. In our seas it finds about as many of the slower whales as of the faster ones. This comparison was made after the score.

## Weak points

- The whales are built from whales that were found. One heard much worse than all of them is not there.
- Files in which no whale was found stay empty.
- The planned seas do not lose whales when clicks go missing, as said above. The forced loss is a stand-in for the reason, which we do not know.
- One program and one agent. Nobody has recounted the seas with separate code. Our program does give the published slopes (-2.30 and -2.79%) from the tables.
- Nothing here is about Virginia to Florida, where whales are counted in another way.

## Repeat it

From the checked-in tables, with numpy, scipy and numba. With 20 programs at once: 4, 14, 3 and 15 minutes.

```sh
cd experiments/lost-slow-arrays
python3 sea.py fit      # fit.txt and fit.csv
python3 sea.py score    # score.txt
python3 after.py        # after.txt
python3 forced.py       # forced.txt
```

`blur`, `silent`, `thin` and `stretch` came into `sea.py` after the score and are off in it. Four of the 32 seas were run again afterwards and gave the same numbers.

Source: [S1812G](../../SOURCES.md#s1812g-gulf-receivers), through the tables of [#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) and [#2564](https://github.com/DenisSergeevitch/whales2human/pull/2564).
