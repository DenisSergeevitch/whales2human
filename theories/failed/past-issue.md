# A previous forecast can give away who started

T02 · [#4333](https://github.com/DenisSergeevitch/whales2human/pull/4333) · @ormeilu · 28 December 2026 · exploratory audit of
[#2884](marked-grid.md#one-second-without-voice-labels) by @weals-theater
· [original plan](https://github.com/ormeilu/whales2human/blob/828769956bf11af81e98bfdb12b5bf89f464f539/experiments/issue-history/plan.md)
· [joining guide](../current/joining-summary.md#next-test)

**Hiding the current decision to forecast still leaves a record of earlier
decisions.** With anonymous start times and roles from one second ago,
the previous four decisions under [#794](marked-grid.md) settle whether
the tag wearer started a series 200 to under 800 ms ago on **639 of 686**
eligible occasions. Rebuild the whole schedule with the one-second delay
in #2884 and those decisions force **zero** answers. The parent already
used this repair. We tested the cost of retaining the older log.

## What the log tells us

Every 200 ms, ask if the tag will log a new wearer start in the next
200 ms. Require a wearer start one to eight seconds ago. The old rule
also cancelled a forecast if a newer wearer start had occurred.
For example, on 091a at 6786.4 s, the last two marks are lines 2585
and 2586. Only the first is old enough for the cue band. A cancellation
now could point to either. But 200 ms earlier the forecast went out,
with only the first mark present. It could not have been the wearer's.
At 7878.4 s on that tag, all four earlier cancellations already have
an explanation in released history. They cannot settle line 2613.

We tried every assignment of the previous second's anonymous starts
consistent with the four older decisions, including decisions to abstain.
There were **453** definite yeses, **186** definite noes, 47 unresolved
and no mistakes against the table. The current decision alone settles
558 cases. Past decisions solve 101 that the current decision cannot,
and leave 20 that it can. At least once before release, we can assign
218 of the 269 distinct rows in these overlapping windows. This counts
rows, not individual whales. A delayed schedule still allows statistical
guesses. It imposes no logical restriction on the hidden roles.

## Predicting the next mark

Now use all 4,988 delayed forecasts, including 753 restored forecasts
with no positive targets. The base model knows older wearer rhythm,
earlier activity of both roles and anonymous click counts. Its own-start
detector D looks for a click after a gap with internal pulse spacing
within 0.10 ms of the wearer's earlier median. It sees pooled clicks,
without recent row boundaries. In the cue band it picks up 257 of 453
wearer-positive windows, misses 196 and fires on 25 of the 4,535 others.
It saves 1.351 nats per 1,000 forecasts over the base model.

Add either a different pulse spacing (N), or one privileged bit (L)
saying that the old rule cancelled at least one of the four forecasts
despite having an anchor. L needs no recent opening times as model
inputs. It depends on the earlier scheduler knowing recent roles.
Gains are reductions in log loss per 1,000 forecasts over D. Positive
is better. Each date has equal weight in the mean.

| Tag | Targets / forecasts | Past decisions settle / cue windows | N | L |
|---|---:|---:|---:|---:|
| 091a | 48 / 1,325 | 204 / 212 | +2.744 | +11.418 |
| 097a | 12 / 371 | 54 / 60 | +1.684 | +4.707 |
| 100a | 21 / 614 | 91 / 98 | +0.764 | +5.507 |
| 103a | 28 / 1,325 | 113 / 131 | −0.582 | +2.618 |
| 115b | 5 / 185 | 28 / 30 | −0.092 | +1.286 |
| 133a | 23 / 787 | 76 / 81 | −0.019 | +1.689 |
| 134a | 15 / 381 | 73 / 74 | +5.749 | +19.947 |
| Overall | 152 / 4,988 | 639 / 686 | +1.464 | +6.739 |
| Drop one date | | | +0.750 to +1.805 | +4.538 to +7.648 |
| Cue one second earlier, fixed fits | | | −1.467 | −5.110 |
| Test grid 100 ms later, 153 / 4,988 | | | +1.107 | +6.308 |
| Remove double wearer credits, 147 / 4,841 | | | +1.503 | +6.890 |

**The different pulse failed** the planned five-date requirement with
four wins. Its worst loss was at 6790.6 s on 091a. Adding N after L
saved 1.060, again on four dates. L passed all forecast checks. Giving
D the actual presence of a wearer start in the preceding second through
200 ms ago saved 7.143. The previous log nearly matches that advantage.

**Could released history explain it?** Of 1,204 occasions with L, only
one preceded a wearer start, at 14577.4 s on 091a. This was the largest
loss from using L. Line 2640 was already known by then and accounts for
the earliest cancellation. In a [follow-up](../../experiments/issue-history/plan.md#28-december--after-the-primary-scores-before-a-diagnostic)
we gave both predictors a flag for any cancellation already explained
this way (602 ticks, one hit). It raised loss by 0.020 over D. L still added
6.965, positive on all dates. The remaining 602 had no hits. A recent
wearer start can mean the wearer is already busy.

## Replay and limits

Use the [S19A original](../../SOURCES.md#s19a-retagged-deployment) from
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, with field
recordings by the Dominica Sperm Whale Project. Set CSV to the original
retagged CSV outside the clone. The scorer verifies it, the bundled
[S1821W wear estimates](../../SOURCES.md#s1821w-wear-estimates) from
Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture), and
[paired rows](../../tools/coda-pairs.md). See the [plan](../../experiments/issue-history/plan.md)
for hashes and the exact split. Run from the root with Python 3 and
NumPy (tested with Python 3.14 and NumPy 2.5.5), assertions enabled.

```sh
python3 -I experiments/issue-history/run.py "$CSV"
python3 -I experiments/issue-history/check.py "$CSV"
```

Of 3,933 rows, keep one view per date on 14 spent dates. The seven
fit tags lost 61 rows outside the bounds, leaving 2,363 calls (826 W),
13,424 clicks and 675 positives in 20,054 forecasts. The seven later
tags kept all 483 calls (198 W) and 2,715 clicks. The sensitivity
excluded 45 and six additional calls respectively, leaving 637 targets
in 18,959 training forecasts. No later return is required.

The [scorer](../../experiments/issue-history/run.py) tests the exact
boundary, flips hidden roles and truncates future clicks. The
[recount](../../experiments/issue-history/check.py) marks grid slots
from each row and solves constraints by elimination. Both print the
same trace digest starting `c44df5e95af8` for issue times, five old
decisions and targets, and agree on role counts. Only the scorer fits
the models. Codex wrote the plan, both implementations and this report.
The local plan commit preceded scoring. All calculations, including the
follow-up, preceded the draft PR.

These are reconstructed issue times on curated marks. Even the pulse
latency is assumed. The tables have missing clicks, possible echoes,
shared or disputed marks and unreliable pulse measurements. The 091a
clock skips time. There is no independent recipient assignment, verified
arrival, movement control or guarantee of continuous annotation. The
test cannot establish a whale's response. On new paired recordings,
log detection and role release separately, rebuild earlier abstentions
with the same delay, and compare the other voice with own starts and
movement before either animal begins.
