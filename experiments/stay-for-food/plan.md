# Plan: does a whale stay down longer when the companion it can hear is feeding a lot?

Owner @Sindoatan. Agent: Claude (Opus 5.6) through Claude Code. Committed before any companion's buzzes were compared with
how long a listener stayed. Parent: [T01](../../theories/current/dive-intention.md).

A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. A companion within earshot could use it:
many buzzes next door mean food is here, so stay. Biologists call this public information about a food patch.

| Explanation | What it predicts |
| --- | --- |
| The listener uses the companion's buzzes | More buzzes heard in the first 20 minutes, a longer rest of the hunt |
| Each whale goes by its own feeding and air | No link once the listener's own buzzes are counted |
| Both feed on one patch (**strongest rival**) | A link too, but the companion's buzzes that have **not sounded yet** tell as much |

## Nearest work

[T-174](../../theories/failed/gulf-ascent.md) asked if one minute with a buzz makes a large rise in the next minutes less likely.
[T-1229](../../theories/current/companion-stop.md) and [T-1328](../../theories/current/silence-or-schedule.md) ask if a companion's *silence* ends a hunt.
[#1387](https://github.com/DenisSergeevitch/whales2human/pull/1387) relates a whale's own buzzes to its next depth.
None relates how much a companion fed to how long the listener stayed.

## The test

- **Caller and listener.** Two whales tagged on one date, each in turn. The click table lists the wearer's clicks.
- **When.** 20 minutes after the first usual click of the listener's hunt.
- **Cue.** The companion's buzzes that ended at least 5 s earlier (7 km of travel), since the listener's hunt began, per ten minutes
  of the companion's own hunting, **minus** its usual number at the same phase of its other hunts. That subtraction matters:
  companions dive in step, and every whale buzzes little on the way down. The usual rate uses the whole day, so this tests a link, not a live forecast.
- **Outcome.** Minutes from then to the listener's last usual click of the hunt.
- **Comparison.** The listener's own buzzes in the same 20 minutes, measured the same way, are in the model. Everything is compared within one listener's day.
- **Score.** Slope: minutes stayed per extra companion buzz in ten minutes. One value per hunt, averaged over companions.
- **Chance.** The listener's hunts (own buzzes and stay together) shuffled within its day, 9,999 times. One-sided, longer.

**Who qualifies.** Whole hunts of T-1229 (at least 10 min, median depth 200 m or more, both ends seen), longer than 20 and at most 70 minutes.
Longer runs hold a visit to the surface. The end is not within 60 s of clicks listed on both tags. The companion hunted for at least 10 of the 20 minutes.
Each listener needs three cases. A buzz is ten gaps in a row under 0.1 s, runs under 1 s apart are one. Off Norway the hunt lies in baseline minutes, without sonar.

**Dates.** All near dates whose lists hold buzzes and whose clocks are known.

| Date | Tags | Clock | Cases |
| --- | --- | --- | ---: |
| 2003-09-10 Mediterranean | sw03_253a, b, c | T-1284 | 15 |
| 2018-05-20 Dominica | sw18_140a, b | T-1229 | 11 |
| 2019-08-29 Norway | sw19_241a, b | T-1328 | 16 |
| 2021-08-03 Azores | sw21_215a, b | T-1229 | 4 |

46 hunts of 8 listeners. Every date was used in this project before, so the result is **exploratory** whatever it says.

## Decision

1. p ≤ .05. 2. The slope stays above zero without any one date. 3. It is larger than the slope of the companion's buzzes in the **next** 20 minutes, which nobody has heard yet.

All three: supported on reused recordings, not a demonstrated response. Only the first: inconclusive. p > .05: **not supported**, retire this form and say what size it could have seen.

Reported, never deciding: each date; the listener's own buzzes as cue; ranks; decisions at minute 15, 25 and 30; only hunts whose start is not beside clicks listed twice;
a **far pair** (sw17_186a, b, 40 to 54 km apart, 7 cases); and eight more near dates whose lists hold no buzzes, by the pauses of 5 to 60 s that a buzz leaves in the usual clicks (63 cases).
On 20 whales tagged alone, pauses and buzzes in ten-minute windows go together only at a median rank correlation of .50, and a quarter of pauses hold a buzz. That set is a weak check.

## What this can see

`--plan` shuffles hunts within each listener, then adds a stay in proportion to the cue. 400 worlds a row.
The cue spreads by 1.54 buzzes per ten minutes and the stay by 3.3 minutes.

| Longer stay per spread of the cue | Found, near dates | Found, pauses |
| --- | ---: | ---: |
| 0 min | 5% | 5% |
| 1 min | 52% | 50% |
| 1.5 min | 84% | 75% |
| 2 min | 98% | 96% |

## Already seen

Lengths of whole hunts, buzzes per hunt, cases, and that at most 2 buzzes per pair of tags start within a second of each other, so the lists do not share buzzes.
Not how a companion's buzzes go with a listener's stay. The limit for pauses was picked on whales tagged alone.

## Limits known now

Nobody measured if a buzz reached the other whale, and buzzes are fainter than usual clicks. A buzz is an attempt, not a catch.
A shared patch cannot be ruled out by a pass.
