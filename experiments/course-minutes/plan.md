# Plan: do companions off Dominica change course together within minutes?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** On satellite tracks from the Gulf of California companions changed their movement in the same hour (agreement +.70, `research/shared-turn`). Those tracks cannot see anything faster than about an hour, and they hold no sound. The tags off Dominica give the direction of the body ten times a second. If companions there also change course together, and within minutes, sound around a common turn can be examined later.

**Data.** Pitch, heading and pressure of 13 S06 tags on six dates (Jacobs et al., CC BY 4.0), eight pairs, clocks as in T-1667. Hashes in `inputs.sha256`. These dates are used up for testing; this is a second look at another quantity on them.

**Score.** The course of a whale over ten minutes is the direction of its mean horizontal body axis, length one. From the course of the next ten minutes we take what its own last 10 and 30 minutes foretell (two weights, all whales, no pairs looked at). The rest is the news. The score is the agreement of the news of two companions at the same time, from -1 to 1, every five minutes.

**Chance.** The second whale of each pair is moved round its own record by a random time of at least half an hour, 9,999 times. So two whales that keep one course all day do not score.

**Rule.** One-sided p ≤ .01: "they change together". Otherwise "not shown". The limit is .01 and not .05 because whales of different dates set beside each other pass .05 somewhat too often (`--plan`).

**Power.** See `--plan` in `output.txt`. If a tenth of the news is common, the test at .05 finds it in most tries.

**Also planned** (`--extra`), deciding nothing. Windows of 1, 2, 5, 20, 30 and 60 minutes; the last two have too many false alarms for a verdict. Each pair, without each date. A second program.

**What a yes would not show.** Who began, by which sense, or that sound carried it. Food, slope or current would do the same.

**Tried before this plan, on whales of different dates only.** Chance as one random angle for each two hours gave 23% false alarms at one hour and 10 to 15% at ten minutes, so it was dropped, and one hour with it. Movement with its speed was replaced by direction alone, since a common dive would look like a common change.

**Seen before writing this.** Lengths of the records, the own weights, and earlier work on the same dates about dives, clicks and codas. Not the agreement of two companions' courses. #90 had compared headings over five seconds around codas.
