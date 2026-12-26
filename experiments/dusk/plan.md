# Plan: do the Gulf's sperm whales go quiet a second time, just after sunset?

25 December 2026, 07:55 Moscow time, @boris-timofeenko. Written before any raw sound around sunset was read by us.

**Where it comes from.** [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) found that recorders over 685 to 1,067 m of water hear sperm whales a fifth to a third less often in the half hour before sunrise. Today we looked at sunset in the archive where that began, [S397G](../../SOURCES.md#s397g-gulf-click-classes). There is a second, weaker hole, on the dark side of the horizon again. From 6 to 42 minutes after sunset MC falls by 8% (5 to 11) and GC by 9% (4 to 15) against both sides, and DT, which has no hole at dawn, rises by 13%. This is seen, not tested.

**Also known.** In the hour table of [T-2666](../../discoveries/pace-hours-apart.md) we had printed sunset beside sunrise: S6 and S3 at 712 m -10% (-23 to +6), S9 at 1,067 m -12% (-31 to +8), deeper places -2% (-18 to +16). So these places are not wholly unseen. The evening minutes read here are others. In the raw sound of S6 the pieces 3 hours from sunrise never come near sunset.

**Why it matters.** At both ends of the night the layers of small animals move through the water. If the whales stop at the same light in the morning and in the evening, the cause follows the light or the food, not the clock of the whale or its need of rest at the end of a night.

**Sound.** [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), the same deployments as in T-2802, every evening. Pieces of about 7 seconds at 0, 0.15, 0.3 and 0.45 h after sunset, and at 1.6 and 1 h before and 1.45 and 2.05 h after it, so that both sides lie equally far from the middle and a straight slide cancels. [evening.py](evening.py), with the click counter of T-2802 unchanged ([listen.py](listen.py), [piece.py](piece.py)). A piece counts if it holds three clicks or more.

**Forecast.** About -10% over 685 to 1,067 m (S6, S3 to May 2019, S9 to May 2019, seven deployments), about 0 over 1,375 m and more.

**Vote** ([vote.py](vote.py)). All shallow evenings together: the share after sunset is below the mean of both sides, one-sided p < .025, signs flipped by blocks of seven evenings. With some 1,100 evenings the error should be 3 to 4%, so a true -10% passes about four times in five. It is called a hole only if the estimate also lies below each side alone.

**Shown without a vote.** Shallow minus deep, each place, other limits (1 and 6 clicks), crowded pieces with more than 4 clicks a second, dolphins. The crowded ones carried most of the drop at dawn.

**If it fails,** the second hole is a feature of MC and GC in 2010 to 2017, and T-2802 stays a matter of the morning.

---

**Note, 25 December 2026, 08:16 Moscow time, while the sound is being read and before any of it was counted.** In the review of T-2802 @sergey-nechaev showed that a passed vote against the mean of both sides can hide a curved step from day to night. So the word "hole" gets a stricter rule here: the share after sunset must lie below the time before **and** below the time after, each at one-sided p < .025. If only the vote passes, we say "lower than the mean of both sides" and no more.
