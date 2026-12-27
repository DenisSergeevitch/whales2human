# Plan: does the shared click pace stay above zero with body length taken out, when days are few and uneven?

Owner @cheack, with Claude Code. An audit of rule 3 of the [length test](../adeon/length-plan.md) on the page [shared pace](../../discoveries/shared-pace.md) (T-1978), both by @abarsegov. Exploratory, no new whales. It can pass no check of the progress bar.

## Question

Whales heard on one day click alike. Larger whales may click more slowly, so size could make this. The planned test took a curve in measured length out of the pace and kept +0.37 (0.11 to 0.60) on 140 pairs, 46 station-days, at six recorders with 2 to 23 such days. The page concludes that length does not explain all of it. The range draws days again and takes them as many and alike. **Does it still leave out zero when that is allowed for?**

**Closest:** [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721) and [#2722](https://github.com/DenisSergeevitch/whales2human/pull/2722), our audits of other lines of the same page with the same kind of made-up whales. Neither touched length. The page itself says that errors in length leave room for size. That is a different weakness and stays as it is.

**Seen before this plan:** all published numbers, both audits, and the made-up whales below. The share of unrelated whales that score as high has not been looked at.

## Method

[`length_days.py`](length_days.py). Tables of T-1978, SHA-256 pinned. The published scores and ranges come out again first.

- **As on the page:** pairs heard together for two minutes or more, at least 12 degrees apart, both with a clear pulse spacing. A curve of second degree in the logarithm of the spacing is fitted to these whales and taken out. The usual pace is the mean over the days of a season at a recorder. Cut at ±0.5, one vote for each station-day.
- **Made-up whales.** The real recordings, days, pairs and lengths stay. Pace = the real usual pace of the season + spread · (√s · part of the day + √(1 − s) · part of the whale). The spread is that of the real whales about the usual pace. Nothing goes with length. Then the curve is taken out in the same way. **20,000 worlds** for each s from 0 to 0.95 in steps of 0.05, in five kinds: bell, long tails (t with 5 degrees of freedom), days in a row (half the part of the day shared by days at most 2 dates apart), uneven days and very uneven (both parts times exp(0.5 or 0.8 · bell), mean square 1).
- **A kind counts** if at least 10% of its worlds, at s = 0, 0.3 or 0.6, give a range from drawn days as wide as the real one.
- **Allowed s:** those for which the real score lies in the middle 95% of the made-up ones.

## What the check shows

[Output](check.txt). All five kinds count. Drawn ranges hold the true s in 82 to 91% of worlds in the test, and in 87 to 93% in the development set.

## What we will read

The highest share, over the kinds that count, of unrelated whales (s = 0) that score at least as high as the real ones. The limit is 2.5%, one side of 95%.

- **Under 2%: rule 3 stays met.** From 2 to 3%: on the line, no verdict. **Over 3%: not settled** when few and uneven days are allowed for.
- The band is there because an [audit of another study of ours](https://github.com/DenisSergeevitch/whales2human/pull/2709) and our own checks showed that verdicts next to the limit hang on the seed.
- The development set, Blake Escarpment, is shown without a vote.

## Limits known now

- The same whale may be in several recordings of a day. The worlds draw it anew.
- Measured length told almost nothing about pace at these sites, so this stays a weak trial of size.
