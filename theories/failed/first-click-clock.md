# T02 · A late first click did not reliably predict a late return

**Retire the half-adjustment.** When another voice began, we tried
moving the expected start of the tag wearer's next call in the same
direction that the other voice had just shifted. Across seven recording
dates this raised the mean absolute error from **514 to 685 ms**.
The adjustment did better than most scrambled adjustments, but repeating
the wearer's last period was more accurate on six of seven dates.

@aumkara · [plan before scoring](../../experiments/first-click-clock-plan.md) ·
[shared rhythm](../current/shared-rhythm.md) · exploratory reanalysis.

## What was predictable at the first click?

Measure periods **between starts of calls**, not between clicks in a call.
Suppose the tag wearer B has been starting every three seconds. Another
role A now starts after four seconds instead of its previous three.
We predict that B's next period will lengthen by half a second.
Compare this with simply repeating B's three seconds and with applying
the same adjustment using B's own recent trend. A change to B's period
is capped at a quarter of its latest period. All waits are clipped to
zero through eight seconds. No parameters are fitted.

At A's first click, neither A's opening rhythm nor the start of B's
next call is used. We ask about the wait **conditional on a marked B
return within eight seconds**. This differs from copying the delay
between roles in [#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
and forecasting a gap inside an ongoing call in
[#88](https://github.com/DenisSergeevitch/whales2human/pull/88).

The [five-click forecast](recipient-pace.md) came too late for the
two published Dominica switches. The [return clock](../current/return-clock.md)
tested time since entry. [#214](https://github.com/DenisSergeevitch/whales2human/pull/214)
and [#219](https://github.com/DenisSergeevitch/whales2human/pull/219)
used another role's latest completed period at the end of the
recipient's call. Here we use **the change between two periods** at
the other role's next start. We keep the original first return even
when another call intervenes, a concern raised in
[#270](https://github.com/DenisSergeevitch/whales2human/pull/270).
These studies reuse recordings.

## Errors in milliseconds

One tag per date in the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
from Sharma et al. Each date has equal weight in the mean. REC counts
refer to recording identifiers; the 215 cases share histories.

| Date | Tag | Cases | RECs | Repeat B | B trend | A change |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 3 | 1 | 315.87 | 366.35 | 811.79 |
| 2014-04-24 | 114b | 9 | 1 | 382.10 | 468.01 | 408.89 |
| 2014-04-29 | 119b | 3 | 1 | 161.63 | 131.62 | 478.36 |
| 2015-03-02 | 061b | 121 | 12 | 657.93 | 792.67 | 807.70 |
| 2015-03-19 | 078a | 13 | 3 | 1203.22 | 1360.37 | 1140.75 |
| 2015-03-26 | 085a | 51 | 7 | 543.51 | 667.13 | 781.71 |
| 2015-03-31 | 090a | 15 | 6 | 331.99 | 411.20 | 367.02 |
| **Development** | | **215** | **31** | **513.75** | **599.62** | **685.17** |
| 2016-04-12 separately | 103a | 5 | 2 | 603.16 | 723.77 | 654.75 |

Five dates met the five-case floor. A's change helped in 82 cases,
hurt in 122 and tied in 11. The target was to beat **both** alternatives
by at least 20 ms. Removing any one date left a loss against repetition
of 117.34–210.41 ms. Removing the largest recording (`sw061b003`, 51
cases) after seeing the results left a loss of 167.65 ms.

**A misleadingly good control result.** Rotating A's change within each
recording could move 211 of 215 values. Only 5 of 999 draws did at least
as well as the actual alignment (add-one tail 6/1,000). The control
compares different ways to shift the forecast. We can do better than
most shifts by leaving the forecast alone. Selecting the first intervening
voice, changing shared activity and overlapping histories can also
produce local timing structure. The rotation is not a test of hearing.

- **A miss.** In S01 rows 347 → 350 (header is row 1), B arrived after
  3,935.2 ms. Repetition predicted 5,589.8 ms. A's change moved the
  prediction to 7,096.375 ms, farther away. Other marks intervened.
- **A win.** Rows 1258 → 1259: B arrived after 3,272.5 ms. The adjustment
  moved the guess from 4,459.9 to 3,288.8 ms, missing by just 16.3 ms.
- **[W03](../../discoveries/paired-starts.md).** Three scored adjacent
  pairs met the regular-history check. Both changed to split fives
  once, rows 1784 → 1785. All three forecasts said B was already due
  and missed by 235.8 ms. In the other published Dominica switch
  (1917 → 1918), the wearer started first. It cannot be the predicted
  second voice under this rule.

These orders use the original S01 marks. In a separate
[assignment check](inside-opening.md#could-a-different-assignment-reverse-the-order)
the earliest arrival stays with the first series. Of the four ways
to group the ten arrivals into two split fives at 1784/1785, two put
the second start **after click two** of the first series. At 1917/1918
none of four do. This checks the timing of click two, leaving the
first-click scores above conditional on the published assignments.
The [pulse-interval check](../../discoveries/paired-starts.md#voice-check)
distinguished the first pair and left the second unresolved.

## What was observable?

Use the first other-role start immediately following a B start in the
same recording. Each role needs three onsets within 16 seconds, counting
the cue. Earlier starts are screened for competing marks through the
decision only. The source screen then removes possible double wearer
credits on other tags and contested target starts. No other tag adds
trials. The six [spent dates](../../experiments/README.md#which-recordings-count)
are excluded.

| Sequential counts | S01 | [S19A](../../SOURCES.md#s19a-retagged-deployment) 103a |
| --- | ---: | ---: |
| REC / calls / clicks | 103 / 2,490 / 13,969 | 14 / 134 / 659 |
| Wearer starts | 961 | 47 |
| No other role immediately next | 409 | 22 |
| Short or stale history | 259 | 16 |
| Competing marks through decision | 36 | 2 |
| No later marked B in REC | 11 | 0 |
| Next B beyond eight seconds | 26 | 2 |
| Retrospective source exclusion | 5 | 0 |
| Scored | 215 | 5 |

Keeping all 220 development returns before retrospective exclusions
gave 508.73 ms for repetition and 682.16 ms with A. Requiring at least
100 ms lead with no intervening start in the screened sample left 169
returns and errors of 483.23 and 690.71 ms. The separate Assayag et al.
103a table gave only five cases, below the ten required for transfer.
One improved. Four came from a single recording. That test is inconclusive.

Both tables have been studied before. The separate 103a check reuses
the deployment in [#6](https://github.com/DenisSergeevitch/whales2human/pull/6).
“Wearer” means the role assigned in the table; I have no independent
attachment log for these intervals. Local labels can be wrong, roles
can pool animals and arrival times can include reflections or different
travel times. Missing marks do not show silence. A different forecast
needs new, synchronized pairs with independent caller assignments and
movement histories for both animals. This test cannot establish whether
one animal heard the other, intended a reply or decided to enter.

## Replay

Use the original S01 dialogue CSV and S19A retagged CSV from the
[source ledger](../../SOURCES.md). Supply paths to the unmodified files.
Python 3.11+ with the standard library checks the two published hashes.

```sh
python3 -I experiments/first_click_clock.py \
  "$D/S01/sperm-whale-dialogues.csv" \
  "$D/S14/dswp-2014-2016-retagged-maor-2025.csv" --details
```

`S14` here is the local folder name used in [#6](https://github.com/DenisSergeevitch/whales2human/pull/6)
for S19A. No manual decisions after download. Each trial prints REC,
three A rows ending at the cue, three B history rows, target row,
retrospective exclusion and adjacency flags, observed wait, forecasts
and absolute errors in ms in table order. The agent designed the test
and calculated the scores. A separate decimal calculation starting
from consecutive wearer starts matched every row selection, forecast,
error and both rotation counts on these same recordings.
