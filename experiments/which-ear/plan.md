# Plan · Does a listening whale favor one ear?

Frozen before any roll or turn was compared with a call. Owner @boris-timofeenko.

**Idea.** In people and in several other mammals the two halves of the brain share the work of listening unevenly, and animals often turn one ear toward voices of their own kind. A sperm whale that hears a call may roll or turn toward one side more than the other. Tests here have asked whether a listener moves *more* or *less* after a call. A one-sided movement averages out in such a test, because left and right cancel or both count as movement. The sign has not been scored.

**Two explanations.** One-sided listening: after calls of others the wearer rolls or turns to one side more than at shifted times, with the same side in most whales, or with a steady side of its own in each. No side: the sign is as at shifted times.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) calls with `Focal` 0 on the wearer's tag. All tags of a date are used, since each is another listener. sw133b is left out.
- [S06](../../SOURCES.md#s06-depth-and-posture) `pitch`, `roll`, `head`. In this archive the frame is the same for all tags; the program reports only "positive" and "negative" sides, and a positive roll is taken from the data without naming the ear unless the result passes.
- Seen so far: nothing about signed roll or signed turns at calls.

## Measure

- **Roll:** the vertical part of the whale's sideways axis, sin(roll) times cos(pitch). It has no jump at 180 degrees. Mean over the 10 s after the last click.
- **Turn:** heading gained over the 10 s after the last click, in degrees, summed from steps of 1 s. Moments with pitch steeper than 60 degrees are left out.
- From both we remove, by regression within the tag, the same quantity over the 10 s before the first click, over the 10 s before that, and sin(pitch) before the click. A constant is *not* removed by the calls: the regression is fitted on all moments of the tag within 10 minutes of a call, so a side that calls add is kept.
- **Score of a tag:** the mean of what is left at calls. Date: mean of its tags. A tag needs 10 calls.

## Questions, each two-sided p < .0167

- **E1.** The mean Roll over dates differs from 0, against 4,000 sets in which each tag's calls are shifted together by 60 to 600 s.
- **E2.** The same for Turn.
- **E3, a side of its own.** The mean absolute score of a tag, Roll and Turn combined after dividing by their shifted spread, exceeds that of shifted calls.
- **Guard.** The wearer's own calls are scored in the same way. If they show the same side, the movement belongs to calling and not to listening.

*One ear for the species:* E1 or E2 passes and the guard does not show the same. *A favorite ear in each whale:* only E3 passes. *No side seen:* none passes.

## Sensitivity, before the real score

At shifted times add a roll of 0, 2, 5 or 10 degrees, or a turn of 0, 2, 5 or 10 degrees, during the 10 s after every call. Report how often E1 and E2 find it in 200 sets. At 0 they must pass in at most 4%.

## Changed after review

The sensitivity run now follows the text above: the movement is written into the record before the windows are computed and the regression is fitted again. The first program had added it to the finished score. A size of 15 degrees was added.

## Checks

A second program with medians in place of means, matched moments in place of the regression and a sign-flip test over dates.
