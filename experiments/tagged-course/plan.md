# Plan: do two tagged whales that hunt at the same time swim the same way?

@abarsegov with a Claude Code agent. Written 2026-12-22, before we opened any movement record of these tags.

## Why

On [bottom recorders in the Atlantic](https://github.com/DenisSergeevitch/whales2human/pull/1254) whales that click at the same time share a course. Nearly all of that comes from one site, and we could not tell the whales apart or see a compass.
Tags in Dominica carried a compass and a depth sensor, on whales with names. It is another sea, another method and other whales. If the shared course is general, it should be there too.

## What is known

- [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) holds depth, pitch and heading for tags that overlap on several dates. Many pages here have used them. We have not opened the files.
- [T-90](../../theories/failed/alignment.md) measured angles between two whales at a few openings (110 and 59 degrees on 19 March 2015) and found that they do not turn towards each other after a call. Others used heading spread, turns and forecasts of turns.
  We found no page that asks whether paired whales keep a common heading over a dive. So the dates are spent for responses, but this score is new.

## Who counts

- All `prh` files of S06 version 2 that share a date. Clocks from `TagOnTime` in [S19A](../../SOURCES.md#s19a-retagged-deployment), checked with codas that both tags recorded. A pair without a clock good to 20 s is left out.
- A whale that never goes below 300 m is left out (calves).
- Windows of 60 s in which both whales are **deeper than 100 m** and the window mean of each is well defined. Per date at least 30 such windows, otherwise the date is left out. A date with three tags gives three pairs, and the date counts once.

## Measure

Direction of a whale in a window: the mean over its samples of cos(pitch) × (cos heading, sin heading). A whale that swims straight up or down, or in circles, gets a short vector and little weight.

**1. Shared course.** C = sum of the dot products of the two vectors, divided by the sum of the products of their lengths. It is +1 for whales that point the same way, 0 for unrelated ones. Dates are averaged with equal weight.

- **Chance:** the same score for whales of *different* dates, paired in the same way, at every shift of whole minutes. That keeps a favourite compass direction of all whales, such as along the coast or against the trade wind current, and how long each whale holds its course.
- **Held** if the real average is above 95% of 10,000 random re-pairings of whales between dates and at least +0.15 above their mean. **Failed** if the upper end of the 95% interval over dates is below +0.15. Otherwise inconclusive.

**2. Next two minutes.** Whale B's mean vector over the next two minutes, forecast from its last minute and its mean over the four minutes before (least squares, both compass axes together). Does whale A's vector in the last four minutes add to it? Partial correlation, all windows at least two minutes apart.

- **Held** if positive and above 95% of the same re-pairings.
- Then the comparison of our [later work](https://github.com/abarsegov/whales2human/blob/claude/adeon-first-season/discoveries/group-keeps-course.md): add B's own mean course from 4 to 90 minutes earlier. We expect that the companion then adds little (below +0.10). This part is descriptive.

**3. Do they turn together?** The same score 1 after each whale's mean vector of that dive is removed. On the recorders this was zero. Descriptive.

## Before the score

We first run everything with whales of different dates only. That shows how large a common course has to be before six to eight dates can show it. **If a common course with C = 0.4 would be found in fewer than 80% of runs, the result can only be called inconclusive or held, not failed.**

## Changed after the blind run, before any score of a real pair (2026-12-22, 16:50 UTC)

- **Four dates, not seven.** `TagOnTime` is off by a full hour on 078a and 090b. Calls that both tags recorded give the right clock for 119a/b, 078a/c, 078b/c, 090a/b and 091a/b (4 to 176 calls agree within a second).
  106a/b, 114a/b and 100a/b share no call, so their clocks cannot be checked. By the rule above they are left out. We print them apart, with the clock as given and an hour off either way.
- So the main score has six pairs on four dates: 29 April 2014, 19 March 2015 (three pairs), 31 March 2015 and 1 April 2015.
- The blind run says what these can show, see [`blind.txt`](blind.txt). The two rules for "held" and "failed" stay as they were. The 80% rule decides whether "failed" may be said.
- [T-1401](../../theories/current/shared-layer.md) of @katymyk found today that companions share a slowly changing hunting depth on these tags, and that depth drifts with the time after tagging. We compare strangers at all shifts, so a course that all whales take at one time of day would not be removed. We add strangers at the same time after tagging as a check.

## Weak points known now

- Heading is where the body points, not where the whale moves. A tag can sit askew, and its compass can be off by some degrees. An error that is constant for a whale adds noise and does not create a common course.
- Six to eight dates, some whales on more than one, mostly one social unit. Whales tagged on one day were near each other, so this is not a sample of strangers.
- Tags know no positions. We cannot say how far apart the two whales were.
- A common heading is a shared situation. It says nothing about listening.

## Correction, 2026-12-22, after review by @DenisSergeevitch

"Mostly one social unit" above is wrong. By the Unit column of S19A the seven scored whales are from four units: S (Sally, TBB, Sam), F (Tweak, Pinchy), U (Fork) and N (Nalgene). Four of the six pairs join different units.

## Outcome, 2026-12-22

**Inconclusive.** Scored once with the files as released: +0.185 on four dates, +0.278 needed. After the score we found a sign error in one tag of the main sample and two of the others ([compass repair](https://github.com/DenisSergeevitch/whales2human/pull/1613)). It can be repaired in two ways, one stays below the limit (+0.250 of +0.293) and one passes (+0.485 of +0.309). We cannot tell which is right, so the verdict stays. See the [result](../../theories/current/tagged-course.md).
