# Plan: does a whale go down to hunt again sooner after its companion has been feeding a lot?

Owner @kateryna-che. Agent: Claude (Opus 5.6) through Claude Code. Committed before any companion's buzzes were compared with
how long a listener paused. Parent: [T01](../../theories/current/dive-intention.md).

A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. Between hunts it rests and breathes, usually silent.
If the companion next door has just made many buzzes, food is near. A whale that uses that news should cut its pause short.

| Explanation | What it predicts |
| --- | --- |
| The listener uses the companion's buzzes | More buzzes during its last hunt, a shorter pause before its next one |
| Each whale goes by its own feeding and air | No link once its own buzzes and the length of its own hunt are counted |
| Both live off one patch (**strongest rival**) | A link too, but the companion's buzzes made **after** the listener went down again tell as much |

## Nearest work

[T-1445](../../theories/failed/stay-for-food.md) used the same cue and dates and asked how long the listener *stays down*. No link. Its reader and phase correction are reused here.
[T-1376](https://github.com/DenisSergeevitch/whales2human/pull/1376): a whale's neighbouring pauses are alike. T-1284 and T-1328 ask if a companion's sonar or silence starts or ends a hunt.
We found no test of a companion's buzzes against the listener's pause.

## The test

- **Caller and listener.** Two whales tagged on one date, each in turn. The click table lists the wearer's clicks.
- **When.** At the last usual click of the listener's hunt, when it stops hunting.
- **Cue.** The companion's buzzes during the listener's hunt (its last 40 min at most) that ended 5 s before (7 km of travel), per ten minutes of the companion's own hunting,
  minus its usual number at the same phase of its other hunts. That uses the whole day, so this tests a link and not a live forecast.
- **Outcome.** Log of the minutes from then to the first usual click of the listener's next hunt, cut at 60. Not the time at the surface: it includes the way up and the silent start of the way down.
- **Comparison.** The listener's own buzzes over that hunt, measured the same way, and the length of that hunt are in the model. All within one listener's day.
- **Score.** Slope of the log pause on the news. **Chance:** the listener's hunts (own buzzes, length and pause together) shuffled within its day, 9,999 times, by *t*. One-sided, shorter.

**Who qualifies.** Whole hunts of T-1229 (at least 10 min, median depth 200 m or more, both ends seen) of at most 70 min, end not within 60 s of clicks listed on both tags, followed by another hunt.
The companion hunted for at least 10 min of the window. Each listener needs three cases. Off Norway hunt and pause lie in baseline minutes, without sonar.

**Dates.** The four of T-1445: near companions, lists that hold buzzes, known clocks.
2003-09-10 Mediterranean (14 hunts, 3 listeners), 2018-05-20 Dominica (14, 2), 2019-08-29 Norway (19, 2), 2021-08-03 Azores (10, 2). 57 hunts of 9 listeners.
Every date was used in this project before, so the result is **exploratory** whatever it says.

## Decision

1. p ≤ .05. 2. The pause is shorter without any one date. 3. The slope is more negative than that of the companion's buzzes in the 40 min **after** the listener's next start.

All three: supported on reused recordings, not a demonstrated response. Only the first: inconclusive. p > .05: **not supported**, retire this form and say what size it could have seen.

Reported, never deciding: each date; the listener's own buzzes as cue; next starts not beside clicks listed twice; the last 20 min of the hunt; sonar hunts kept (67 hunts);
a far pair, 40 to 54 km apart (8); eight other near dates whose lists hold no buzzes, by the pauses of 5 to 60 s in the usual clicks (83 hunts, a weak stand-in); the error of a forecast for a hunt left out.

## What this can see

`--plan` shuffles hunts within each listener, then shortens the pause in proportion to the news. 300 worlds a row. The usual pause is 14.2 min.

| Shorter pause per usual spread of the news (1.40 buzzes per ten minutes) | Found, near dates |
| --- | ---: |
| 0% | 4% |
| 10% | 84% |
| 15% or more | 100% |

## Dropped before scoring

The first idea was that a whale moves its next hunt **toward the depth** of a companion that has just fed well. [Its program](depth_first_try.py) was run only with `--plan`.
Companions already hunt within 8% of each other's depth (median), so there is little distance to close: even full copying after the richest hunt would be found in 19% of worlds. It was never scored.

## Already seen

Counts of hunts and buzzes, the usual pause, the spread of pauses and news, and the published results of T-1445. Not how the news goes with the pause.

## Limits known now

Nobody measured if a buzz reached the other whale, and buzzes are fainter than usual clicks. A buzz is an attempt, not a catch. A shared patch cannot be ruled out by a pass.
Hunts followed by no other hunt before the tag came off are left out.
