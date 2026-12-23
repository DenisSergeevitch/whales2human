# Plan: repair the compass of three Dominica tags and score the listener tests again

@abarsegov with a Claude Code agent. 2026-12-22.

## Found before this plan, exploratory

We came here from another question. Two companion whales, sw14_119a and b, seemed to swim in opposite directions for five hours. So we checked the compass.

- The angle between gravity and the Earth's magnetic field is fixed at one place. On most tags of [S06](../../SOURCES.md#s06-depth-and-posture) it is near -38 degrees with a middle half of 1 to 3 degrees.
  On **sw14_106b, sw14_114b and sw14_119b** its middle half spans 52 to 65 degrees. @lazarevtill had already flagged these three, and sw16_134a, as "unstable" in [T-429](../../theories/current/heard-call.md). No page gives a cause.
- We tried all 48 ways to swap the axes of the magnetometer or turn their signs. On all three tags the same one brings the angle back to -38 degrees with a spread of 1.1 to 1.4 degrees: **the first axis has the wrong sign.** The runner-up leaves 28 to 45 degrees.
- The conversion from tag to whale and the formula of the published heading can be recovered exactly. So heading can be computed again.
- One doubt cannot be settled by this angle. A wrong sign on the first axis of the *accelerometer* would look the same. The repaired whale would then be the mirror image: left and right are exchanged. **The size of any rotation is the same in both cases.**

## Now: does it change what we said about listeners?

[Stillness](../../theories/current/stillness.md) (T-429) is one of the few tests here in which a listener's movement after another whale's call passed a frozen rule, twice. It measures rotation, which uses the heading. We run its frozen program without a change on repaired files.

1. First the original files. The numbers must match the published ones (.4470, p .0040 and .4250, p .0037), otherwise we stop.
2. Then the repaired files, for prediction 1 (`fresh`), prediction 3 (`rest`) and the wearer's own codas. Calls and comparison moments are chosen by similar earlier rotation, so they can change.
3. The same with the first axis of the accelerometer turned instead, as a check of the claim that sizes do not depend on it.

**We say "the dip stands"** if both predictions keep p at or below .025 by date, the rule of that page. **"It does not stand"** if either loses it. The page's own reading, that the dip is not evidence of a response because it also comes before the call, is scored again as well (`--followup`).

Expected: if the dip is real, wrong headings on three tags only blurred it, and it should become deeper or stay. If it shrinks, the wrong files helped to make it.

[Heard call](../../theories/current/heard-call.md) gets the same treatment (its score after and before the call).

All dates are spent. This is a correction of inputs, not new evidence.

## Which sensor has the wrong sign? Written 2026-12-22, before the placement of the three tags was looked at

The angle cannot tell a wrong magnetometer from a wrong accelerometer. How a tag sits on the whale can. Tags are placed from a boat with a pole, and their long axis (x) should point towards the head.

- **Seen so far, sound tags only.** In the first ten minutes the long axis points forward on all 23 sound tags: its forward component is positive on 23, above 0.5 on 21, median 0.97.
- **On the three faulty tags** the published conversion holds this number too. If the *magnetometer* is wrong, the conversion is right and the number is the true forward component. If the *accelerometer* is wrong, the authors' fit gives the mirror image and the true component is the opposite of the number.
- **Rule.** All three numbers above +0.5: the magnetometer. All three below -0.5: the accelerometer. Anything else: undecided. The three tags are the "b" tags of April 2014 and may well be one device, so they should agree.

**What we had already seen.** With the same three files we scored whether two tagged companions swim the same way ([tagged course](https://github.com/abarsegov/whales2human/tree/claude/tagged-course)). With the magnetometer turned the three pairs give -0.31, +0.25 and -0.06, with the accelerometer turned +0.63, +0.68 and +0.54. So we know which answer would suit that result. That is why the rule uses only the placement of the tags.

## Outcome, 2026-12-22

- **Placement: undecided by the rule.** Forward components -0.48 (106b), -0.62 (114b) and +0.95 (119b). See [placement.txt](placement.txt).
- **T-429, original files:** .4470, p .0040 and .4250, p .0037, as published. **Repaired:** .4548, p .0158 and .4240, p .0046. By the sentence above "the dip stands".
- **A fault in this plan.** I wrote that the rule of that page is p at or below .025 by date. Its rule has two more conditions. Without the date with the most calls prediction 1 now gives p .0301 where .025 is allowed. **By the full rule of T-429 prediction 1 is inconclusive on the repaired files**, prediction 3 still holds. That is the reading to use.
- The three replayed scores are the same to four decimals whichever sensor is turned, as expected.
- After T-429 I ran 12 more published programs on the repaired files, those that ran with these inputs and one command. This was not planned. [All numbers](replays.csv).
