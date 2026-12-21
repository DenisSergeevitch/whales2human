# T-50 · Does a second voice help time the last click?

**Inconclusive.** Once two codas overlap, how much longer will one of
them run? At its third click, using the other voice's opening cut average
error from **50.75 to 49.59 ms**. Substituting nearby openings gave almost
as much improvement. A simple estimate from the target coda's own two
gaps did better in a later check. We cannot attribute the small gain to
synchronized endings.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[PR #50](https://github.com/DenisSergeevitch/whales2human/pull/50) ·
[original plan](../../experiments/offset-plan.md) ·
[replay](../../experiments/README.md#overlapping-endings)

## Make both forecasts at click three

Call the train we want to predict **B**. The second click of **A**
arrives between B's first and third. Either voice can start
first. For example, B in dialogue row 1197 had **303.80 ms** left. Its
own timing, recent activity and the separation of the two starts suggested
223.36 ms. Adding A's opening (row 1198) shortened that to 204.37 ms,
making the error 18.99 ms worse. Rows B1205 and A1206 went the other way.
For 272.18 ms remaining, the estimate improved from 307.82 to 283.32 ms.

If the voices finish together, an opening suggesting a longer A should
predict more time left in B at fixed starts and B timing. Estimate A's
duration by the median of the 15 closest first gaps on other days among
non-1 roles. The only extra input to the second regression is this
estimate. Both use B's two gaps, changes in pace, recent three-click span,
start counts in the prior 20 s and signed and absolute start separation.
The [plan](../../experiments/offset-plan.md) specifies the ridge penalty
and features. Hold out each entire date. When constructing training
predictors, also remove the example's own date from the lookup. No
future ending of the pair enters the forecasts.

## How much did A help?

Mean absolute errors in ms, positive gain favors using A. The last column
removes the date from **all** fitting and evaluation, including lookups.

| Date | Pairs | B and context | With A | Gain | Improved | Gain if date removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 7 | 10.47 | 10.84 | −0.38 | 4 | +1.27 |
| 2014-04-24 | 4 | 17.52 | 12.60 | +4.92 | 4 | +0.56 |
| 2014-04-29 | 1 | 86.33 | 84.38 | +1.95 | 1 | +1.12 |
| 2015-03-02 | 95 | 65.49 | 63.42 | +2.07 | 59 | +0.26 |
| 2015-03-19 | 12 | 88.11 | 87.83 | +0.28 | 8 | +0.42 |
| 2015-03-26 | 40 | 47.17 | 46.71 | +0.46 | 29 | −0.29 |
| 2015-03-31 | 20 | 40.18 | 41.36 | −1.18 | 7 | +1.42 |
| **Equal dates** | **179** | **50.75** | **49.59** | **+1.16** | **112** | |
| All pairs pooled | 179 | 56.98 | 55.78 | +1.20 | 112 | |

A helped on five dates, hurt in 67 pairs and tied in none. The slope
was positive in every fold (mean +8.82 ms per training SD). A's opening
also predicted A's own duration better than the training median, 75.66
vs 278.97 ms. But the gain for B missed the planned 5 ms target and
changed sign without 26 March. One day contributes just one case, another
over half the pairs. Seven reused dates cannot provide seven demonstrably
independent encounters.

**Could a nearby A do as well?** Pair each case with the nearest unused
compatible one within 60 s in the same recording, A role and start order,
processing B3 in time order. Both exchanged gaps must place A2 inside
the other's B prefix and over 2 ms from all three marks. This gave 57
pairs, 54 with different projected durations. Randomly exchange the two
openings within each pair and refit, leaving 65 unmatched cases fixed.
The mean gain was 1.07 ms, and 161 of 999 draws reached the observed
gain (add-one tail .162, target ≤.05). Shared repertoires, the constrained
overlap window and fixed cases can preserve a gain under swaps. This
diagnostic does not assume randomized calls.

| Check | Scored | Dates | B and context | With A | Gain (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pressure coverage, refit | 173 | 7 | 50.87 | 50.48 | +0.40 |
| Also include earlier depth and vertical speed | 173 | 7 | 56.13 | 57.53 | −1.39 |
| No other row's click within 8 ms of B's endpoint | 164 | 7 | 52.96 | 51.60 | +1.36 |
| A2 at least 100 ms before B3 | 146 | 7 | 52.90 | 51.26 | +1.64 |
| At least two further B marks | 173 | 7 | 52.74 | 51.07 | +1.67 |
| A starts first | 81 | 6 | 52.25 | 50.99 | +1.26 |
| B starts first | 98 | 6 | 50.69 | 50.09 | +0.61 |

The first two rows use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
trailing pressure medians 6 and 1 s before the earlier onset. Six cases
on 16 April were beyond the [W02](../../discoveries/dive.md) precautionary
stop. Treat the sensor as recording context. A worse fit with movement
does not establish that swimming explains the result. Remaining rows use
the original predictions. Endpoint conflicts and extra marks are
retrospective checks.

**[Post hoc check](../../experiments/offset-check.md).** The median time
remaining among 15 other-date B openings with similar first two gaps
gave **43.92 ms** error on its own. Adding that estimate to both
regressions gave 52.22 vs 51.10 ms. The simpler estimate uses a larger
pool of B calls and a median appropriate to absolute loss. It deserves
a prospective comparison. Median absolute start separation was 175.70 ms,
end separation 174.15 ms. A's last mark had already arrived by B3 in ten
pairs. These descriptions do not test equality of emission times.

## Which overlaps count?

Sharma et al., Project CETI and the Dominica Sperm Whale Project
[S01](../../SOURCES.md#s01-dominica-dialogues) supplied partial annotations.
Of 3,030 rows on the seven development dates, one tag each left 2,491
rows and 13,973 marks in 103 recording files. No spent dates. Sum gaps
from TsTo, ignoring the Duration field. Use local role 1 for B and other
roles for A. Different labels need not mean distinct animals
([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).

Of 966 B rows, all had two usable gaps (15–600 ms). Apply these exclusions in order.

- 53 with both gaps within 2 ms each of a role 1 prefix on another
  same-day tag. This retrospective credit check can discard chance matches.
- 636 without another role starting by B3 at a separation of 10–500 ms,
  75 without a qualifying second mark (15–600 ms first gap), four with
  multiple candidates, three with a third start and 16 with another
  row's mark within 2 ms of a defining click through B3.
- Zero reused A rows. All 179 issued forecasts in 40 files had a later
  B mark with the final mark within 2 s. Thus zero unscored. The pairs
  contained 1,879 marks, 377 of B's after its third.

The target is conditional on an annotated continuation. Missing marks
could reflect partial coverage, echoes or assignments of interleaved
clicks. The 2 ms screen cannot validate sound paths or timing precision.
B was underway in every case, with B2 before A2 in 95. In 95 cases
A3 was already present by B3, but the A predictor uses only the first
gap. Arrival at a recorder cannot establish hearing or a response.

## What remains open

[W01](../../discoveries/closing.md) and
[#42](https://github.com/DenisSergeevitch/whales2human/pull/42) count
remaining clicks, the latter at another voice's entry.
[#44](https://github.com/DenisSergeevitch/whales2human/pull/44) predicts
the mean next two gaps within a single train.
[#4](https://github.com/DenisSergeevitch/whales2human/pull/4) and
[#12](https://github.com/DenisSergeevitch/whales2human/pull/12) study
duration across turns. Here we time a final mark during overlap. See
the [plan](../../experiments/offset-plan.md) for contrasts with #11,
#22, #35 and #38. None of these reused observations resolves
[T03](endings.md).

On new, continuously covered encounters, locate both animals independently
and have a second team mark endings blind to the forecast. Compare the two
regressions and the simpler B lookup unchanged, accounting for path delays
and prior movement. Test whether A helps on unseen days beyond nearby
substitutions before interpreting any joint timing.
