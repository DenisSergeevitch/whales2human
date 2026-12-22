# Plan: does a hunting whale stay down longer once a companion starts to click below?

Written on 2026-12-22, before any hunt was scored in its true order. Claude (Opus 5.6) through Claude Code, for @kateryna-che. **Exploratory:** all dates are development or spent.

**Why.** [T-1229](../../theories/current/companion-stop.md) asked if a whale ends its hunt sooner when its companion falls silent, and found a weak lead. If hearing a companion matters, the opposite event should matter too: a companion that begins to click while the listener is already down. Nobody here has scored that.

**Explanations.** *Company:* the listener stays longer from the moment the companion's clicks begin. *Shared schedule or place:* the listener's hunt is a long one anyway, so it is already long when compared from ten minutes before those clicks. *Neither:* its hunt ends as its other hunts do.

**Units.** Caller: a tagged whale whose hunt begins with a first click after at least 8 silent minutes. Listener: another whale tagged on the same date and clock, at least 5 minutes into its own complete hunt. Next move: the last click of that hunt. Hunts, clocks and doubtful clicks as in T-1229, by importing its code. Hunts of either whale that begin or end within 60 s of clicks listed on both tags are left out, as [T-1328](../../theories/current/silence-or-schedule.md) advised.

**Score.** For each start of a companion: the length of the listener's hunt less the mean of the same whale's *other* complete hunts of that day that lasted at least as long. This matters because a long hunt has more room for a companion to begin. Mean over cases, in minutes. Chance deals each whale's own hunt lengths out again over its own start times, 9,999 times.

**Rule,** one-sided for "longer", p ≤ .05, on 11 dates together.

| Planned score | Same score from 10 min before the companion's start | Verdict |
| --- | --- | --- |
| p > .05 | any | **Not supported** |
| p ≤ .05 | p > .05 | A lead on company |
| p ≤ .05 | p ≤ .05 | Longer, but the hunt was already a long one: no lead on the clicks |

**Power** ([output](plan-output.txt), on dealt-out hunts). About 74 cases. A hunt prolonged by 2 minutes is found in 66%, by 4 minutes in 100%, by nothing in 5%.

**Dates.** The eight measured dates of T-1229, the 2003 Gulf trio, and the two Azores dates whose clocks are printed to the minute. The last two are in the score because it is in minutes. Doubtful clicks cannot be seen there. Chosen on the counts above, blind to the order.

**Seen before.** T-1229 and T-1328 with their results by date, so I know how hunts end near a companion's *stop*. I had seen nothing on hunts after a companion's *start*.

**Planned checks, no decision.** Measured clocks only, own hunts rotated (neighbouring hunts are alike, T-1376), start moved by −10, −5 and +5 min, doubtful starts kept, each date alone and left out, a separate recount.

**Limits known now.** The companion's first listed click is not proof that the listener heard it. The companion left the surface minutes earlier. One listener's hunt can hold two cases on dates with three tags. A yes would not show a message.
