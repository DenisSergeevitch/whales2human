# Plan · How loud must a whale be to be found, and is a slow one lost sooner than a fast one?

Written on 28 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any whale of the list below was turned down. For [T-2986](../../tools/whale-minutes.md), the table of who clicked when. **A test of our program, not of whales.**

## Why

The page says of its test in a crowd: "So this is the rate for clear whales. We did not measure it for faint ones." Whoever counts whales by that table, or compares their pace, has to know. A whale is followed if it gives 12 clicks and 10 steady gaps in a minute, five times in a row. One that clicks once a second has half as many clicks to offer as one that clicks twice. **So the table may hold too few faint whales that click slowly.**

## The whales

By the tables alone, by lot where there is a choice ([program](found.py), step `choose`), at the recorders with 16,000 samples a second, without the days on which [other animals](../../tools/whale-minutes.md#are-they-all-sperm-whales) clicked:

- **66 fast ones,** 0.40 to 0.62 s from click to click, 24 dB over the noise or louder, 200 steady gaps or more, no other whale within 20 degrees, three minutes or longer. Of each recorder and day the loudest. Most are from Blake Escarpment and Virginia Canyons, five from the entrance of the Gulf of Maine
- **22 slow by nature,** 0.85 to 1.40 s, the same rules, 90 steady gaps or more
- **For each a recording of the same recorder in which no whale was followed,** by lot, whatever else sounds in it

## What is done to them

1. The whale's recording is turned down and added to the other one, all four hydrophones at once, so that the middle one of its clicks lies 6, 8, 10, 12, 14, 16, 18 and 20 dB over the noise of the mix. That is measured at the times of the whale's clicks as the detector measures it, whether it finds them or not. The detector takes clicks from 11.8 dB on
2. The same with every second click of the whale silenced, from 10 ms before it to 10 ms before the next, once the even and once the odd ones. The two count half each. Clicks that nobody heard are counted as well: where a gap is two to five times the usual one, the missing ones are put in between. **So it is the same whale, as loud, in the same place, only half as fast.** The slow ones by nature stay as they are, to see whether they do as those made slow
3. `listen.py` and `tables.py` run on it as on any other recording. **Found** is a whale of the result if half of its clicks or more are the true ones, to 8 ms. **Good for questions of pace** is one that also passes the lines on top of the page: 60 steady gaps or more, `uneven` from 0.5 to 10, `fit` 70 or more

## The question that is planned

At 10, 12, 14, 16 and 18 dB together, each level with the same weight: how much more often is the fast whale found than the same whale half as fast? 95% by drawing whales, each stands for one recorder and day.

| | Reading |
| --- | --- |
| Lower end over 10 points | **a slow whale is lost clearly more often** |
| At each of the five levels both ends within 10 points of nothing | **the pace hardly matters** |
| Otherwise | **cannot be told** |

**We expect the first,** some 2 to 3 dB: so much louder must a slow whale be to be found as often.

Without a vote: the same at each level, the level at which half are found, the same for rows good for questions of pace, with the right pace, and with the right spacing of the pulses, always with those that are not found in the count, and what the column `loud` says of a whale whose loudness we know.

## What it will not show

- **How many slow whales are missing at a place.** For that one must know how loud the whales there are. It says only which whales are lost first
- Whales that turn away. The clicks keep the ups and downs that they had
- A slow whale's own ups and downs, if they are others. The 22 slow by nature are there for that
- Echoes that come later than the gap between two clicks. Some are silenced with the click after them

**It is run once.** *(Done on 28 December 2026, 00:52 to 01:06 UTC, [output](found.txt). The rules above are as they were. In the program the size of the download on top was put right since, and an option was added that keeps the clicks of each mix (MIXES). The mixes for [halved.py](halved.py) were made after the run, by the same steps. Tried on two whales the option gives the same rows of found.csv and the same clicks.)* Tried before, on eight whales that are not in the list, 22 to 24 dB loud: that it runs, and where whales go from lost to found. At 8 dB none was found and at 20 nearly all, so the question is asked from 10 to 18. There we also saw that silencing every second *heard* click makes an uneven row out of a steady one, wherever a click was missed, and that a whale changes its pace, so that it cannot be known again by it. GPT-6.3 Astra attacked the plan: two whales from days of other animals were in the list, loudness was measured with one hydrophone in place of four, silence with hard edges can click by itself, and "hardly matters" could have hidden a large loss at one level. All this was changed before any whale of the list was touched.

**Rules that stood in the program and not in this text** *(added on 28 December 2026, 13:40 UTC, found by a reviewing agent, GPT-6.3 Astra)*: a whale to start with also needs `fit` of 70 or more and `uneven` under 10. The days of other animals are left out for these whales only. The recording without a whale is drawn from those of the same recorder with a `noise` under −40, by `default_rng(2986)` in the order of [found-list.csv](found-list.csv), and one can be drawn twice. Without the rule on `noise` 19 of the 88 would be others.
