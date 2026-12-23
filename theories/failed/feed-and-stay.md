# T-1492 · Does a whale's own feeding tell how much longer it stays down?

**Not supported.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks that a companion nearby could hear.
We asked if the buzzes of the first 20 minutes of a hunt tell how long that same whale will go on hunting.

- Each extra buzz went with **+0.24 min** of further stay (p = .085, 95% over dates −0.14 to +0.68), on 185 hunts of 22 whales.
- With the time of the first buzz and the depths held equal, **+0.03 min** is left.
- As a forecast it is useless: the mean error is 3.85 min from the whale's other hunts and 3.89 min with its buzzes added.

The test would have found 1.5 more minutes per typical spread of 2.7 buzzes in 92% of made-up worlds. We saw about 0.7. An effect of that size stays possible: 0.75 would be found in only 44%.

@Sindoatan · [#1492](https://github.com/DenisSergeevitch/whales2human/pull/1492). Claude (Opus 5.6) through Claude Code chose the question, wrote both programs and tried to break the result.
[Plan](../../experiments/feed-and-stay/plan.md), committed before the score as `6a6e3c49`, in a local commit that was not public at that time · [full output](../../experiments/feed-and-stay/output.txt) · [replay](../../experiments/README.md#feed-and-stay).
Exploratory: every date was used in this project before, for other questions. Parent: [T01](../current/dive-intention.md).

## Why we asked

[#1445](https://github.com/DenisSergeevitch/whales2human/pull/1445) asked if a **companion's** buzzes keep a whale down, and found no sign of it. One of its side checks leaned the other way for the whale's **own** buzzes: +0.48 min each, p = .033, one of about twenty checks.
That was a lead. If true, buzzes would tell a listener when the feeding whale is about to leave, and every listener test would have to allow for the whale's own success. So we tested it on the 20 other dates that qualify.

**Correction to the plan.** It says we found no earlier test of this question on these dates. There is a close one. As a side row, [#1387](https://github.com/DenisSergeevitch/whales2human/pull/1387) compared buzzes per hour over a **whole** hunt with that hunt's length, on 29 dates that include ours, and saw +.08, p .20.
It used no forecast at a fixed minute and did not leave out sonar hunts. We noticed it after the score. It points the same way as our result: a weak lean, not shown.

## The score

Hunts come from click times ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Minutes left at minute 20, per buzz made by then, each whale compared with its own other hunts.

| | Hunts | Minutes per buzz | One-sided p |
| --- | ---: | ---: | ---: |
| **20 fresh dates, which decide** | 185 | **+0.24** | **.085** |
| Without any one date | | +0.08 to +0.30 | |
| First buzz, depth so far and first depth held | 185 | +0.03 | .43 |
| Off Norway | 114 | +0.36 | .063 |
| Warm water | 71 | −0.09 | .65 |
| Buzzes of the hunt before | 159 | +0.00 | .49 |
| This hunt's, same hunts | 159 | +0.09 | .32 |
| **Buzzes of the hunt after** | 170 | **+0.41** | **.013** |
| This hunt's, same hunts | 170 | +0.24 | .13 |
| Decided at minute 15, 25, 30 | 195, 178, 169 | +0.31, +0.01, +0.16 | .13, .48, .029 |
| Sonar hunts kept | 267 | +0.13 | .18 |
| The four dates of #1445 | 70 | +0.22 | .051 |

The rule had four parts. One passed: the slope stays above zero without any one date. p, the held depths and the neighbouring hunts all failed.

**The next hunt told more than this one.** Buzzes that the whale had not made yet cannot have kept it down. One reading is that food and long hunts drift together over the day. We did not test that, and with this many rows one p of .013 can be chance.

## Breaking it

Chosen after the score, except the recount.

- **A few hunts carry the lean.** With ranks instead of minutes nothing is left (+0.01, p = .44). A longer stay goes with more buzzes in 11 of 22 whales.
- **No single thing explains it away.** Holding only the first buzz leaves +0.20, only the depth so far +0.15, only the first depth +0.22.
- **Adding the four old dates** gives +0.24, p = .038 on 255 hunts. Those dates suggested the question, so this is not a test.
- **Separate recount.** [recount.py](../../experiments/feed-and-stay/recount.py) shares no code with the scorer. It finds the same 185 hunts and 22 whales, +0.2434 and p = .085. The same agent wrote both.

## What can be used again

**Clocks from depth.** The Norwegian minute tables do not say when a tag was switched on, so their baseline minutes could not be laid over the click times of most tags. Both list depth.
Sliding one over the other gives one clear fit for each of 21 tags: a median miss of 8.3 m at worst, against 47 m or more anywhere else. The four starts that were known come back within 2 s. [The code](../../experiments/feed-and-stay/feed_and_stay.py) prints no times.

## What this does not say

- A buzz is an attempt, not a catch. Real success could matter where attempts do not.
- Buzz marks come from several teams, and some may belong to a whale nearby.
- The hunt ends here with the last usual click, not at the surface.
- For warm-water tags we do not know if any hunt was exposed to sound.
- Nothing here tests whether a companion hears or uses buzzes.

**For listener tests:** we found no need to correct a hunt's length for the whale's own buzzes, but a small effect is not excluded, so keep them as a control where they are listed.

**What would settle it:** new tags with marked catches, or prey echoes, and about twice as many hunts.
