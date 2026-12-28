# Plan: do two more tagged whales swim the same way as their companions?

Written on 2026-12-25, before any direction of the four pairs below was compared by us. Owner @abarsegov, with a Claude Code agent.

## Why now

[T-1614](../../../theories/current/tagged-course.md) asked if tagged whales that hunt at the same time swim the same way. It could not say, and asked for new pairs with sound compasses and checked clocks. [#2659](https://github.com/DenisSergeevitch/whales2human/pull/2659) by @Danikanik then found +.48 on the six pairs known so far, exploratory, because the scores were known.

[#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858) by @vectorvp (open) now gives a clock to two tags that nobody could use in pairs, from photographs of tails. So there are two more whales with four pairs:

| New whale | Companions | Minutes with both below 100 m |
| --- | --- | ---: |
| `sw15_061a` (5719), 2 March 2015 | 061b, 061c | 84, 53 |
| `sw15_090c` (6058), 31 March 2015 | 090a, 090b | 178, 162 |

**What is known of these days.** The companions among themselves: 090a and 090b point the same way all day, +.61. The changes of course of 061b and 061c agree ([T-1931](https://github.com/DenisSergeevitch/whales2human/pull/1931)). So the days are not new, only the whales are. A yes here is no independent encounter.

## Score

That of T-1614, unchanged ([`course.py`](../course.py)): directions of the body in minutes with both whales below 100 m, +1 for the same way, 0 for no relation, -1 for opposite ways. The mean over the two companions, then over the two dates. Records are mended and cut where the tag came off, by `tools/s06.py`.

**Chance:** another whale of another date in the place of the new one, at every shift in minutes, against the same two companions. The three tags with a broken compass are not opened.

## Rule

`python3 third.py score DATA`, once.

- **Held:** above 95% of chance, and at least .15 above its mean. Needed is **+.442** ([output](size.txt)).
- **Undecided** otherwise. We will not say "no", because a common course as strong as before (+.48) is found in about seven of ten studies only, one of +.40 in four of ten.

**We expect** "held", by a small margin.

**Without a vote:** each pair, the clock of the new whale moved by 30 to 180 minutes (the day, not the moment), the clock wrong by 2 or 5 minutes, and the score without the mean course of each dive.

## What it cannot tell

A common course is a shared situation: the same water, food or group. It does not show that one whale listens to another.
