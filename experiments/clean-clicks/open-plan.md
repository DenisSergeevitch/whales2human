# Plan of the open recount

28 December 2026, written before its score, after the review of [#4428](https://github.com/DenisSergeevitch/whales2human/pull/4428). It replaces the figures of the [first plan](plan.md), which readers cannot check.

**Why again.** Two things were wrong with the first score as evidence for readers.

1. It pooled three collections. The terms of [S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas) are not stated, so we do not publish their marks or their counts by day.
2. **The [S07](../../SOURCES.md#s07-wham-clips) clips were not "sound as recorded".** Our copies had been made for another study: each clip was laid at a random place in 8 seconds or more of steady noise, made by a program from the clip's own quiet moments, and sound below 300 Hz was taken out. We had overlooked this. A cleaner that learns the noise from the clip hears that made noise.

**Already seen:** the first score, also by day. So this is a recount of known clips with their original sound, not a new test.

**What stays the same:** the 326 clips of S07 used before (five days), the marks, the click finder, the bar, the cleaners and their settings, the days of 20 clicks or more, all days alike, the 99.3% range, the pass rule of the first plan ("safe" = keeps .95 or more, low end .90 or more, moves at most .05; "unsafe" is said only where the high end is under .95).

**What changes:** the original WAV files of the pinned release, without padding or filter. The sea sound comes from four named NOAA files instead of 150 windows we no longer have: the first 60 seconds of each. Clip number `c` takes file `c mod 4` (names in order) from second `7c mod 50`.

**Weak point known before the score:** the clips last 1 to 3 seconds and hold little but the call. noisereduce learns its noise from the whole clip, so a short clip may be harder for it than a long recording. Five days give a wide range.
