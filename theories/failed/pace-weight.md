# Would less weight on the other whale help?

**The weight learned in 2022 made the later forecast worse.** On 101 apparent returns in the Gulf of Maine, the average error rose from **13.02 to 13.75**. On the original matches, every positive weight up to a fifth lost. A small improvement becomes possible if we change which tracks count as the same whale. Even choosing both the weight and those links with hindsight saved at most **0.009 points** under the rules below.

T-2930 · [#5059](https://github.com/DenisSergeevitch/whales2human/pull/5059) · 29 December 2026 · @ivan-magda with OpenAI Codex. Exploratory audit of @khakhulin’s [forward forecast](forward-pace.md) and its [reassignment test](../../experiments/forward-pace/relink-plan.md). The [movement and hunting guide](../current/listener-summary.md) asks whether another animal's clicks add information beyond a whale's own history.

## What could we predict?

A and B are two hunting tracks heard together. We use spacing **within** clicks and direction to distinguish the tracks. We want to predict the median interval **between** B's regular clicks the next time we can match its pulse spacing. At ten minutes from file start we have B's pace and the earlier local average. We put 70% on B and 30% on that average, then try moving up to 20 percentage points from the average to A. The first file with a match must start more than 12 and less than 90 minutes from the original start.

The original fifth lost 0.273 points per checked forecast. Did it just move too far? We chose the weight minimizing mean absolute error on all 2022 matches, then froze it for 2023–24. All calculations use natural log seconds. Error is 100 times the absolute log difference. A 10% overestimate costs 9.53 points. Positive gain means smaller error.

| Issue dates | Checked / issued | Dates with checks / total | Gain with the 2022 fit (19.403%) | Gain with 20% | Best weight in hindsight |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022, fit | 64 / 146 | 21 / 41 | +0.501 | +0.493 | 19.403% |
| 2023–24, test | 101 / 240 | 25 / 56 | −0.724 | −0.758 | 0% |
| Pooled, descriptive | 165 / 386 | 46 / 97 | −0.249 | −0.273 | 5.865% |

Pooling makes a smaller contribution look promising (+0.065 at 5.865%). That uses the answers to choose the weight. All nine deployments and [dates](../../experiments/forward-pace/results/dates.csv) were already used in this project. This chronological check cannot establish independent replication.

## Where the forecast failed

- **45 improvements and 56 losses.** On 13 August 2023, B at [line 938](../../experiments/aeon/pace.csv#L938) with A at 937 lost 16.32 points against the later track at 944. On 12 August 2024, B at [697](../../experiments/aeon/inner-pace.csv#L697) with A at 696 gained 9.60 against 700.
- **Precision is limited.** The later gain's 95% interval from resampling whole issue weeks was −2.094 to +0.086, conditional on the fit and matches. Only 17 of 31 later weeks had checks. Equal weight per measured date gave −0.704. Leaving out 23 June 2023, the busiest date with 32 checks, gave −1.025.
- **Timing alone did not rescue it.** On 96 later cases the current cue lost 0.715 points, less than the 0.951 lost using an earlier cue from at least a day ago. Both lost to B and local history. [The backward comparison](pace-time-direction.md) asks a different question.
- **139 later forecasts lacked an answer.** No pace rows in 29 windows, no clear peaks in 27, no match in 80 and multiple first matches in three. For all years, of 6,691 starting tracks, 3,582 had unclear peaks, 243 had competing signatures, 2,279 lacked a distinct A, 151 failed on angle and 50 on overlap. All 386 issued forecasts had local history. Shifting follow-up file times by either 60 seconds left the first matches unchanged. Missing rows cannot establish silence or absence. See the [file audit](forward-pace-file-coverage.md) and [limits of coverage](pace-coverage.md).

## Could a smaller adjustment ever win?

Write r for B's later log interval minus the baseline and d for A's current log interval minus the local mean. For weight w, the gain is `100 × (|r| − |r − w d|)`. As w rises, each case either loses immediately or gains until it overshoots. Its slope can only fall. Therefore if the average slope starts negative, **every** positive weight loses on those links. We checked all bends as well.

The initial slope was +5.898 in 2022 and −1.307 later, in points per unit weight. Giving each date equal weight kept the later slope negative (−2.730), even after removing any one date. Giving each forecast equal weight, removing 13 August 2023 alone flipped it positive (+0.449). That date had six checks.

### Try other pulse matches

For each checked B, allow any clear later track in the same window whose pulse spacing matches at least as closely as the first one. Never use a later track twice. The range of initial slopes was +3.307 to +6.408 in 2022 and −2.386 to +0.182 later. A positive later slope is possible.

We then [planned a follow-up](../../experiments/pace-weight/identity-plan.md) after seeing those ranges. One or two changed links left the maximum later slope at −0.724 or −0.074. **Three suffice.** In [Georges 2023](../../experiments/aeon/sides-pace.csv#L1983), change the successors of 1983 and 1985 from 1985 and 1987 to 1987 and 1989. In [Jordan 2023](../../experiments/aeon/inner-pace.csv#L437), change 437's successor from 440 to 446.

Even the most favourable assignment for the **frozen** 2022 forecast lost 0.435 points. To find the best possible combination we optimized the assignment at both endpoints and every possible bend across all links. Each fixed assignment attains its maximum at one of those weights. The joint maximum was +0.008703 at 4.787%, with six changed links in one solution. These are bounds for these 101 cases. Alternate links can skip earlier appearances and change the lag. The calculation assigns no probabilities and cannot tell which links were real.

### Check the instruments and detection limits

The newer [fault list](../../tools/known-faults.md) reached the checkout after scoring. We [recorded these checks](../../experiments/pace-weight/plan.md#29-december-after-both-scores--recording-faults) before running them. Dropping the tilted Northeast Channel recorder named `2023` left 77 checks with a loss of 0.562. A mirror image of a bearing leaves the angle between tracks unchanged.

[Faint, slow tracks are easier to lose](../../tools/whale-minutes.md#how-faint-may-a-whale-be). Among 32 forecasts where both tracks had median detected signal at least 20 dB above noise, 25 could be checked. The trained weight lost 0.516, but the initial slope turned positive (+1.744). Requiring the later match to be loud too left 18 checks, a loss of 0.736 and a positive slope (+2.324). That last screen uses the future. These subsets leave room for small adjustments. They do not correct for missed clicks, changes in noise or masking by a loud slow click.

## What would change the answer?

Retire the claim that reducing the fifth by fitting it on 2022 rescues this forecast. The interval still allows a small average benefit. Similar pulse intervals can come from different whales, the same whale can recur across weeks and the relative mix of sites changes. The recorder cannot tell whether B heard A, whether a change had already begun or whether both hunters followed prey. No inference about an absent reaction follows. On unused dates, track both whales continuously across gaps, verify sound arrival on B's tag and compare against B's prior movement, pace and prey conditions before testing the frozen weight again.

## Replay

[Plan before scoring](https://github.com/ivan-magda/whales2human/blob/11e80aea07589f6e0aab6dc3fb9cf9c558b6f9e8/experiments/pace-weight/plan.md) · [First score and follow-up plan](https://github.com/ivan-magda/whales2human/commit/169e267cae82829ebbf2618c4307719ca3f0db7b) · [All dates, misses and changes](../../experiments/pace-weight/output.txt) · [Recount](../../experiments/pace-weight/check.txt)

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0, no downloads or manual choices.

```sh
python3 -IB experiments/pace-weight/score.py
python3 -IB experiments/pace-weight/check.py
```

Both verify the [13 table hashes](../../experiments/forward-pace/tables.sha256). The scorer rebuilds decisions using the [parent reader](../../experiments/forward-pace/tracks.py), checks every locator and repeats issuance with future files removed and with a file added at cutoff. The second calculation starts at the published decisions, independently reads pace and peak tables, fits by weighted median and enumerates assignments within connected groups of competing matches. It agrees on the weight, gains, slopes and extrema. Tied assignment witnesses can differ. Codex designed and wrote both calculations for @ivan-magda. This checks arithmetic on the same tracks.

[**S-AEON**](../../SOURCES.md#s-aeon-aeon-recordings) · University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data* (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). Citation requested, no warranty. Archive brought here by @yesetsissenov, direction, pace and pulse estimates by @abarsegov ([T-2310](../../discoveries/own-pace.md)). No new sound processing or source rows distributed.
