# Plan: do companions change their movement in the same hour in the Gulf of Mexico too?

Written on 2026-12-22, before the file was downloaded. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** On satellite tracks from the Gulf of California whales within 5 km of each other changed course and speed in the same hour: +0.70 on a scale from -1 to 1, 187 pair-hours, 14 pairs (`research/shared-turn`). One sea and six groups. A second sea with other whales can disprove it.

**Data.** [Sperm whales Gulf of Mexico 2011-2013, FastLoc GPS](https://doi.org/10.5441/001/1.44cb3946), Irvine, Follett, Winsor, Mate and Palacios, Movebank, CC0. One table of 1,436,876 bytes, MD5 `56b58e12f0a89c04173c15ad84390cd0` as listed by the archive. The same team and kind of tag. No depth, no sound. Known now: title, size and checksum. Not known: how many whales, on which dates, and whether any were tagged together.

**Score.** Exactly as before, in one file, `again.py`. Positions on whole hours, straight between fixes at most 1.5 hours apart, at least five satellites. The two weights for a whale's own past are frozen from the Gulf of California (0.9397 and -0.2536). The agreement of what is left, for all pairs within 5 km at the start of the hour.

**Chance.** One random angle for each block of six hours, 9,999 times.

**Rule.** Fewer than 30 pair-hours or fewer than 3 pairs within 5 km: "too few to tell", whatever the score. Otherwise one-sided p ≤ .05: "repeated". Else "not repeated".

**Power,** drawn from the old tracks: 15 pair-hours are enough in 83% of draws, 30 in all of 400. False alarms 4 to 7%. If the link is weaker here, power is lower.

**Also planned,** deciding nothing. By distance: we expect less at 5 to 10 km and nothing beyond 20 km. Each pair alone. One whale against the other 1, 2, 3 hours and 1 to 3 days later: we expect nothing. Other numbers of satellites and longer gaps. A second program.

**If the file cannot be read as it is** (other column names, no satellite count), the change is written here before any score.

**What a yes would not show.** Who began, by which sense, or that sound carried it. Prey that moves would do the same.
