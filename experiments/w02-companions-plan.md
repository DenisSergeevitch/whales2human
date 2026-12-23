# W02 · Companions and the tag wearer's descent · plan

This page copies, unchanged in substance, the H8 test and its skeptic checks as they were written before computing. The originals are commits [`feb56b12`](https://github.com/AnvarBakiyev/whales2human/commit/feb56b12306206df4496dca1d6cdfe6abb6d5443) (H8, before computing) and [`0870d17a`](https://github.com/AnvarBakiyev/whales2human/commit/0870d17aa2cc3fa7ab54c7a1656096395dacdcaf) (S1–S3, written after seeing the H8 headline number, before these checks), both on the fork branch `w02-sound-beyond-movement`. The result followed in [`c6b08fd9`](https://github.com/AnvarBakiyev/whales2human/commit/c6b08fd9e572369f3d22290ab18053b7216797b4). The same author wrote the plan and ran the test, a few minutes apart; the commit order is the only safeguard.

## Definitions

- **Tag-wearer calls:** `Whale = 1` rows of [S01](../SOURCES.md#s01-dominica-dialogues) on the 20 deployments listed in [w02_companions.py](w02_companions.py), at least five clicks, no copy attributed to another carrier at the same time, at least 6 s of earlier depth coverage.
- **Wearer state** from [S06](../SOURCES.md#s06-depth-and-posture) depth and pitch at 10 Hz (median filter 5, as in W02): **steep descent** if the 5-s vertical speed is at least 0.5 m/s and mean pitch over the last 5 s at most −20°; **level** if |speed| < 0.3 m/s and |pitch| < 20°.
- **Regular** (frozen call-type rule): each of the first four gaps is 20–30% of their sum.

## H8 · Do other whales use the regular type while the tag wearer descends?

- **Calls:** other whales' calls (`Whale ≠ 1`, at least five clicks) in the same recording file, starting within 60 s of a tag-wearer call in steep descent or level. Each other-whale call is counted once, under the state of the nearest tag-wearer call.
- **Statistic:** within-tag difference in regular share, descent minus level, over tags with at least 3 others' calls in both states. Null: permute state within tag, 9,999 times, two-sided.
- **Decision:** "companions switch too" if the difference is at least 0.2 and p < 0.05.

## Skeptic checks (written after the H8 headline number, before running them)

- **S1 · misattribution.** Drop other-whale calls that start within 3 s of any tag-wearer call, since these may be the wearer's own calls given another label.
- **S2 · direction.** Repeat with the wearer's steep ascent (speed ≤ −0.5 m/s, pitch ≥ 20°) in place of descent. Report the ascent minus level difference; no p threshold.
- **S3 · leave one tag out.** Report how many leave-one-out runs keep the difference at or above 0.2.

## Added after all results above (post hoc, not planned)

- **D1 · date split.** Repeat H8 separately before and from 1 April 2015, the boundary of the [F04](../theories/failed/dive-state.md) holdout, which failed on the later dates.
- **D2 · the companion's own movement.** On days with two tagged whales, find companion calls that are the other wearer's own annotated calls (within 0.2 s) and score them by that whale's own state. *Corrected after review: the first version matched days on a partial code and found 7 cross-date pairs; with the same date required there are none.* This was meant to separate "the companion calls regularly because it is itself descending" from "the companion calls regularly while the wearer descends."
