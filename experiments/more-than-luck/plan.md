# Plan: do the tests of a listener pass more often than luck?

@Danikanik with Claude Code (Claude Opus 5.6), 25 December 2026. Pushed before any row was read by the scheme below.

**Question.** Of the planned tests here that ask if one sperm whale's sound or act foretells another whale's next *move*, more fail than pass. A few passed. Are these few more than luck gives? And do the others lean the predicted way, as they would if all whales reacted a little?

**Why.** Each test alone is small. A weak reaction common to all would be missed by each and seen in their sum. And if the passes are as many as luck gives, no single pass should be built upon.

**Closest pages.** [T-2703](https://github.com/DenisSergeevitch/whales2human/pull/2703) sums up 303 listener pages in words and counts no chance values. [T-1309](../../theories/failure-map.md) counts what stopped the failed pages. [T-1467](../../theories/current/fair-chance.md) asks what failed tests could have found. None sets the passes beside luck.

**Frame.** All dated rows of `LOG.md` on main at `e9074216d` that print a chance value (`rows.py`, 454 rows). Rows without one, above all forecasts judged by a gain, are not covered.

**Reading.** Two readers, Claude agents of different models, read every row by [coding.md](coding.md), apart from each other and without this plan. Where they differ on the question, the plan, p, the limit, the sides or the direction, I read the page behind the row and decide, for the rows that either reader called `listener` or `reply`. For other rows the first reader stands. `--agree` is run before the score.

**Score.** Planned tests with a chance value. A test passes if p is at or below its own limit (.05 if none is named) and the effect is not opposite. Luck gives each test its limit, or half of it if both directions count. **Vote: passes less luck, per 100 listener tests.** This mean holds however much the tests share recordings. The range does not, so it comes from leaving out one kind of recording at a time, with Student's t. *More than luck* if the range lies above 0. Otherwise *not shown*.

**No vote.** The spread of all p of listener tests: with no effect at all it is flat, half of them below .5. The same two numbers for `reply`, `alike`, `own`, `pattern`, `method` and `animals`, as a map of where this project finds something.

**What I know already.** I have read T-2703 and many of these pages, wrote some 25 of them, and know that several listener tests with a small p were later explained otherwise. So the direction of the answer is no surprise to me, the numbers are not known.

**What a "yes" would not mean.** A shared hour, food or company also passes a test against shuffled time. More than luck is not listening.

**Checks named now.** Only rows of `theories/failed` and `theories/current` apart. Without our own rows. Exact limits only (no assumed .05). Tests with p printed as "<" left out of the spread. One test per row.

## Amendment, before any answer of a reader was opened

Tried on made-up tests, the vote on passes is careful but blunt. With 60 tests that all lean by half a standard deviation it says "more than luck" in 21 of 100 tries, and in 1 without a lean. So a second vote is added.

**Vote 2, the lean.** Each p is turned into a chance of as much or more in the predicted direction (halved if both directions count, one minus that if the effect was opposite, left out if the direction is unknown), and that into a normal score, cut at 3.29. Without any effect the mean is 0. *A lean* if the range of the mean, made in the same way, lies above 0.

**Two votes,** so both ranges are 97.5% and not 95%. `--power` shows both on the tests that the readers find.

A p below .001 counts as printed, so "<.001" is .001.
