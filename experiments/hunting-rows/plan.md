# Plan: does a quick hunting row end like a call?

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · written before the comparisons below were counted. What we had already seen stands [at the end](#what-we-have-seen-already)

## The question

[W01](../../discoveries/closing.md) says: once a rapid call has its first gap of a tenth of a second, at most two more clicks follow. That can be a trait of calls. It can also be how a sperm whale stops any quick row of clicks, and then W01 tells nothing special about calls.

Hunting whales click in quick rows, too, with nobody to talk to. [T-2436](../../theories/current/ending-without-listener.md) by @maksim201242 tried W01 on them and could not decide. Its collection cuts a buzz at the first gap of .2785 s and does not tell what comes after. And it looked at the last 9 to 25 clicks of each buzz only, so the end was near in every case. A listener does not know that. **Here the whole row is read from its first click, and all later clicks of the whale are known.**

**Expected direction:** in hunting rows the forecast is right less often than in calls at the same click, time and pace.

**The strongest other explanation:** the rows are different ones. Hunting rows are longer, and a gap in them can be a click that the tag's list has missed. So we compare at the same click, with the same time since the first click and the same pace, and we fill holes.

## The rows

- **Hunting rows** come from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), the times of the own clicks of tagged whales (`clall.txt`), read in the order of the file. A row ends when the next line belongs to another tag, comes .6 s later or more, or lies earlier in time.
- Only rows whose first click lies at 100 m or deeper. Near the surface four lists hold false buzzes ([#2066](https://github.com/DenisSergeevitch/whales2human/pull/2066)).
- 13 lists are left out, because they miss more than a fifth of the marked buzzes or hold another whale's clicks ([T-2964](../buzz-marks/README.md)): sw05_199a, sw05_199b, sw05_199c, sw08_152a, sw09_141a, sw10_147a, sw10_149a, sw17_186a, sw19_241b, sw19_243a, sw19_245a, sw19_248a, sw19_259b.
- **The calls** are those that W01 was found on and first tried on, as [closing.py](../closing.py) takes them: 115 off Dominica ([S01](../../SOURCES.md#s01-dominica-dialogues)) and 354 in the Pacific ([S02](../../SOURCES.md#s02-pacific-codas)).

## The forecast, unchanged

1. Nine clicks or more. The first eight gaps are 15 ms or more, the first two 230 ms at most. The pace is the middle of the first six gaps, or of the six after the larger one of the first two if that is 100 ms or more. It has to be 30 to 60 ms.
2. From the gap that ends at click nine on, the first gap of 100 ms or more makes the forecast. *Right:* 0, 1 or 2 more clicks. *Wrong:* more.

**A missed click** makes a false wide gap. The rule against it is that of [T-3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) by @Tenischev: a *hole* is a gap 1.6 times as wide or more as the pace before it and as the pace after it. The pace is here the lower middle one of the four gaps on that side, and there have to be at least two. A hole is filled with equal gaps, as many as twice its width divided by the sum of both paces, rounded, two at least. If the forecast says the same with the holes and without them, it is *sure*. Else the row is *open* and does not count. The same goes for the calls.

## What is counted

**1. The same moment in a call and in a hunting row.** For every sure forecast in a hunting row take up to three calls whose sure forecast comes at the same click, with the time since the first click within 100 ms and the pace within 10 ms, the nearest first (difference in time and four times the difference in pace), as W01 does. The score is the share of right forecasts in the hunting rows less the share in their calls. Hunting rows without such a call are left out and counted.

- *It belongs to calls:* the upper 95% limit of the difference lies below −.10, with every forecast counted alike and with every tag counted alike (tags with three forecasts or more).
- *It is a habit of quick rows:* both lower limits lie above −.10.
- All else is *undecided*. There is no verdict with fewer than 30 forecasts or fewer than 10 tags.

The limits come from 2,000 draws in which whole tags and whole recording dates of the calls are drawn again.

**2. After the same slowdown.** A gap of 100 ms can come out of a slow row by chance. So count the first question once more for forecasts after three steps up: the wide gap is longer than the one before it, that one is longer than the one before, and that one again. Hunting rows and calls alike. No vote, but both numbers go to the head of the page.

**3. Is the sign of any use in a hunting row?** For every sure forecast take up to three rows of the same tag that have at least as many gaps and had no gap of 100 ms from click nine up to that click, with the same limits of time and pace. The score is the share of right forecasts less the share of those rows that end within two clicks of that point. *Yes* if the lower limit lies above 0, *not shown* otherwise.

**4. One whale that we have not opened for this.** [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c), `sw17_196a`, 27 dives off the Azores, field `CLclean`, all its clicks. The authors searched for missed clicks in the buzzes. The same rows and rules, without a limit of depth. We expect fewer than 80 of 100 sure forecasts to be right. If it is 80 or more, with ten forecasts at least, that goes to the head of the page, whatever the other whales say.

**Shown as well, without a vote:** the share by length of the row (9 to 12, 13 to 25, more), by sea and by tag, the first question without the tag that has most forecasts, and with rows from 200 m; how a row goes on after a wrong forecast; the first question with the calls that T-3250 heard in raw sound in the Gulf of Mexico in place of S01 and S02.

## What it cannot show

No whale here gives both calls and hunting rows. The rows come from other seas than the calls. That a sign belongs to calls does not show that anybody listens for it. And rows as quick as most buzzes, about 18 ms, never pass the opening of W01. We test the slower ones.

## What we have seen already

On 26 December, 08:45 to 08:50 UTC, for a [review of T-3250](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473), we counted W01 on the same hunting rows. So the study is **exploratory**, and this plan fixes only what we had not counted:

- 579 rows from 100 m on whole lists, 252 sure forecasts of 39 tags, 117 right (46%, 27 to 62). In rows of 13 to 25 clicks 24 of 40. From 200 m on 99 of 202. With all lists but sw19_243a 201 of 389.
- Without the rule for holes 127 of 399 are right. If a row ends at a gap of .4 s, 37%, at .2785 s, 44%.
- After a wrong forecast the pace is quick again at once in 60 of 100 rows (without the rule for holes).
- The calls: 71 of 74 off Dominica, 268 of 285 in the Pacific, 795 of 846 in the raw sound of the Gulf.
- Not counted: anything in 1, 2 and 3, and nothing of the whale in 4.

## Commands

```sh
python3 -I experiments/hunting-rows/rows.py clall.txt sperm-whale-dialogues.csv pacific_coda_data.csv sw17_196a_data.mat ListOfTagsUsed.txt GULF
```

`GULF` is a folder with `calls-1.csv` and `calls-2.csv` of T-3250 at commit `0c7dbb8e1`.
