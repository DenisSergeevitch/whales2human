# How many dives underlie the seven T02 switches?

2 January 2027 · @EugenDeSavoyen with OpenAI Codex · [T02](../../theories/current/shared-rhythm.md) · **Exploratory audit on previously examined data**

[The closest study, #1375](../../theories/current/pair-motion.md), reports four changes in the same direction before calling, all on 1 April. On these same three dates, a return to the upper layer on either trace between switches would separate dives even when two excerpts come from one day. The question is whether the five openings on 1 April span that kind of break. Each tag supplies its own measurement of depth.

**What we knew.** The seven openings, published signs, pressure traces, grouping and cutoff checks had already been examined locally before this public plan. This records the replay design. There is no new recording, training split, reserved sample, listener forecast or progress claim. A broader local comparison with unmarked intervals could not verify absence of calls. It supplies no control here.

## Fixed sample

Use every opening in [the seven-case table](../../theories/current/pair-motion.md#all-seven-cases), once per row pair. Numbers include the header in [S19A](../../SOURCES.md#s19a-retagged-deployment). The next row on each tag must have the opposite focal credit. Stop on disagreement. Keep both tags, every excerpt and all other annotations of a date together.

| Reused date | S06 v2 tags | S19A opening lines, tag a / tag b |
| --- | --- | --- |
| 29 Apr 2014 | 119a, 119b | 3512/3607 |
| 31 Mar 2015 | 090a, 090b | 2231/2518 |
| 1 Apr 2015 | 091a, 091b | 2667/2737, 2669/2739, 2671/2741, 2673/2743, 2688/2758 |

## Replay rules

1. Verify [the release hashes](../dive-depth.sha256). On each [S06](../../SOURCES.md#s06-depth-and-posture) tag take the last 10 Hz pressure sample at or before its own local opening (TsTo). Subtract the depth 50 samples earlier and divide by five to get net vertical speed in m/s. Down is positive.
2. If the tag is deeper than 22.5 m, bound its excursion by the nearest readings at depth ≤22.5 m before and after the opening. Require a maximum depth ≥200 m inside. The upper boundary marks leaving the surface layer. The 200 m requirement keeps a shallow dip out of the count. Count a paired deep excursion only if both qualify. Reuse its identity only if both tags and both pairs of bounding indices match. Count shallower cases separately. Report the shorter elapsed time since the two last shallow readings. The return and maximum use future observations.
3. Recompute the [original intensity signs](../pair-motion-plan.md#test). In each of [−2.2, −1.2) and [−1.2, −0.2) s take the root mean square length of the nine successive changes of the raw three-axis acceleration vector. Equal nonzero signs of the second value minus the first count as agreement. Repeat three seconds earlier. Use the first sample at or after the lower bound and nine more samples. Treat values within 10⁻⁸ of an integer sample index as exact in both pressure and acceleration windows. Compare each sign with the published one. Report the pooled and equal-date fractions, then omit the dominant dive.
4. Repeat grouping with boundaries of 10, 15, 20, 22.5, 30 and 50 m and with both local anchors shifted by −0.1, 0 and +0.1 s. Report any changed membership. Check the original group counts independently by scanning pressure records forward. Stop on missing inputs, unavailable boundaries for a deep interval or unusable readings.

## Limits

Apply the [known-faults list](../../tools/known-faults.md). Use tag-local time throughout. On 091a both streams skip the same 11.23 s and the entire excursion follows the gap at 6432 s. Ignore wall-clock hours. Normalize the Hebrew month name for March. Truncate at the release times in [the tag reader](../../tools/s06.py) and mask its listed pressure faults. None intersects an opening window or the two deep excursions. The length of an acceleration change is invariant to reflection of an axis. No compass, posture, inter-click measurements or reconstruction of individual voices is used.

The published assignments are provisional. A focal credit cannot establish emission, a direct arrival, attachment at every instant or hearing by the other animal. Several switches could share a dive without sharing a cause. This audit can establish how many pressure excursions contribute to a published count. It cannot determine whether one animal was responding to a signal.
