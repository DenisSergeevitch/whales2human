# Plan · Fast and slow whales made equally hard to find

Written on 28 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before the steps below were run. Follows [How faint may a whale be?](../../tools/whale-minutes.md#how-faint-may-a-whale-be) ([#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)): our tracker finds the same whale less often if it clicks half as fast.

## The way

We cannot find the slow whales that were lost. **But we can ask of each fast one whether it would have been lost too, had it clicked half as fast.** Every click of the recordings is kept as a time and a direction. So for each track with 0.66 s or less from click to click ([program](halved.py)):

1. Every second click is taken out of the list, with all that comes within 10 degrees of the whale's bearing until its next click, so also the echo off the surface. Once the even ones, once the odd ones. Clicks that nobody heard are counted as well, as in [found.py](found.py)
2. The whales of the recording are looked for as before. Is one found of whose clicks half or more are the ones that were left? If several, the longest
3. `halved.csv` has two lines for each such track, one for each half: found or not, and if found its usual gap, its steady gaps, `uneven` and `loud`, as the tables have them

**Who compares fast and slow whales counts each half that would pass as a slow whale as one half, with its own loudness.** Then both are as hard to find.

A second pass with longer windows for the slow whales was tried first, on 43 whales kept for that. It found 77% of the halved ones in place of 49%, but only 45% in place of 38% good for questions of pace, and three to four times as many tracks that were not the whale. So we do not take it.

## First check: does the list do as the sound?

In `found.py` every second click was silenced in the sound itself. We take the same 66 fast whales in the same mixes, at the same eight levels, and take the clicks out of the list. **Counts as a slow whale:** found, 60 steady gaps or more, `uneven` from 0.5 to 10, `fit` 70 or more, 0.80 to 1.20 s from click to click. A whale that is not found with all its clicks counts nothing, although a half of it might have been found.

**At 10 to 18 dB together, share in the list less share in the sound,** 95% by drawing whales, for "found" and for "counts as a slow whale":

- Both ends within 10 points of nothing, for both: **the list does as the sound,** and the table is made
- Otherwise it is **not shown,** and no table is published

The same by `loud` in three classes, without a vote. Tried on 26 other whales: +4.2 points (−1.2 to +10.0) found, +4.2 (0.0 to +9.2) counts as a slow whale. So the list may be a little too kind to them.

## Second check: the entrance of the Gulf of Maine

There 76% of the large whales are fast among the faint ones (`loud` up to 18) and 20% among the loud ones (over 22) ([#4256](https://github.com/DenisSergeevitch/whales2human/pull/4256)). Is that the whales or our program? Asked once of the recorders `2022`, `2023` and `2024`, without days of other animals and with `fit` of 70 or more, whatever the size of the whale, because the spacing of the pulses is lost in faint slow whales as well.

- Fast: 0.40 to 0.60 s. Each half of it that counts as a slow whale has the weight one half, in the class of its own loudness. Slow: 0.80 to 1.20 s and good for questions of pace, weight one
- **The share of fast ones among the faint, less the share among the loud,** 95% by drawing whole weeks, those of each recorder among themselves
- Two readings, each by itself. **The faint ones are still fast more often:** the lower end lies over nothing. **The difference that is left is small:** both ends lie within 15 points of nothing. Neither says why
- Without a vote: the same as found, for whales with no other one within 20 degrees and for the others, how many tracks count in one half only, and how many halves change their class of loudness

**We expect** that the share among the faint ones falls from some three in four to about half, and stays higher than among the loud ones.

## What it cannot do

- Say how many whales there are. Both kinds are missed alike then, no more
- Help between 0.66 and 0.80 s or over 1.20
- Put the size right. Whether the pulses can still be read with half of the clicks needs the sound
- Say why the faint whales are fast. They may be farther away, or click more softly because they click fast

**Run on 28 December 2026.** First check at 01:35 UTC, once ([output](halved-check.txt)): the list does as the sound. Second check at 01:46, once ([output](halved-entrance.txt)): the faint ones are still fast more often, and the difference that is left is not shown to be small. The table is kept as `halved.csv.gz`, because it is over a megabyte without.

**After the run a reviewer (GPT-6.3 Astra) found the title and one sentence too strong.** The first check compares two ways of taking clicks away from fast whales. It does not show that slow ones are as easy to find: whales that are slow by nature passed more often than silenced halves, 42 of 100 against 174 of 660 (163 of 550 if the halves too must have a click every 0.80 to 1.20 s, as was asked of the others only). So the page calls the table a check and no correction. The reviewer also counted the entrance again with a program of its own and got every number, and found ten tracks missing: nine at 0.660 s, lost by rounding and put in, and one that our second computer does not follow. None of them changes the entrance.

*GPT-6.3 Astra attacked the first text (`d89e7291cb`) before anything was run: a half now counts with its own pace and loudness and not with those of the whole, the longest track is taken, weeks are drawn within each recorder, and the two readings stand apart.*
