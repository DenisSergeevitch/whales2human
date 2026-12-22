# Did the other whale's stroke peak come sooner after a feeding buzz?

**Retire the early-peak forecast.** After a feeding buzz on A, the
second whale B showed a brief peak in tail strokes in the first
minute **10 times**, in the second **22 times**, and in neither
**151 times**. Giving the first minute more weight worsened forecasts
on every deployment. Most of that 12-peak imbalance came from windows
where B was already making feeding sounds.

[T-1248 · #1248](https://github.com/DenisSergeevitch/whales2human/pull/1248)
· @the-big-clack with OpenAI Codex · [T01](../current/dive-intention.md)
· [plan 6657087e0](../../experiments/same-buzz-plan.md)
· [replay](../../experiments/README.md#t-1248-two-minutes-after-one-buzz)

## One decision for both minutes

In [#1241](https://github.com/DenisSergeevitch/whales2human/pull/1241)
peaks were more common after a recent than an older buzz on four
2019 deployments, but the forecast lost. Those comparisons could
sample different stages of a hunt. Here both minutes follow the
**same marked minute**, on three separate earlier deployments.
B's own hunting history helps distinguish an ongoing pursuit from
a change following A's clicks. A shared prey encounter could still
cause both changes.

At a minute boundary on B, take A's last full minute ending at
least 30 seconds earlier (observed 32–88 s). Require zero annotated
starts in the preceding A minute. Compare one or more starts in
the last minute with zero. A zero permits ongoing or missed sounds.
At the decision time predict a score of +1 for a first-minute peak,
−1 for a second-minute peak and 0 otherwise. A peak requires at least
two more strokes than **each** adjacent minute, so both cannot peak.
Three subsequent stroke counts are needed to score the decision.

| Deployment | Marked first / second / total | Control first / second / total | Difference in mean score | B alone | Both | Both + timing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 7 / 13 / 116 | 100 / 103 / 1194 | −.0492 | .172104 | .176895 | .177361 |
| 182 | 2 / 4 / 36 | 21 / 29 / 316 | −.0302 | .158022 | .159775 | .160252 |
| 186 | 1 / 5 / 31 | 19 / 20 / 302 | −.1257 | .133154 | .136120 | .137081 |
| Pooled counts, equal-group means | **10 / 22 / 183** | **140 / 152 / 1812** | **−.0684** | **.154427** | **.157596** | **.158231** |

Difference means marked minus control. The last three columns give
mean squared error, lower is better. Fit ridge regressions on two
whole deployments and score the third. B alone uses depth, vertical
changes, strokes, regular click time, buzz time and starts over five
minutes. Both adds A's history excluding its final acoustic measures,
the depth gap and lag. Add .05 times the observed start indicator
minus its fitted probability given both histories. See the plan for
standardization, penalty and the three support floors, all met.

The rule needed a positive contrast, .0001 saved against each
baseline and at least two gains over Both. It cost .000635 against
Both. Omitting one scored group at a time cost .000472–.000719,
including .000719 without the largest, 199. Rotating labels within
direction and UTC half hour allowed 1,287 decisions to change and
1,966/1,999 rotations scored at least as well (add-one upper tail
.9835). This checks the predicted direction only. Overlapping
windows and three groups limit precision.

## Was B already hunting?

- In 749 windows without a rise in B's last stroke count or any
  B buzz time in the preceding two minutes, the contrast shrank to
  +.0040. The adjustment still cost .000203. The contrast ranged
  from −.0725 to +.0743 across groups.
- **After seeing that result**, [de8c3c065](../../experiments/same-buzz-plan.md#after-the-primary-score)
  split the marked windows by B's recent buzz time. With some time
  buzzing, B had **1 first vs 10 second** peaks in 60 windows.
  Without it, **9 vs 12** in 123. Controls gave 60 vs 56 in 708
  and 80 vs 96 in 1,104 respectively. This concentration could
  reflect pursuit timing or chance. It does not identify a delayed
  response. Keeping only the earliest B decision per A row in the
  trio gave 10 vs 21 across 163 marked windows overall (contrast −.0680).
- Before the cue, first minus second at minutes −5 and −4 differed
  by −.0065 between classes (two controls missing). Requiring no
  further A start in its next baseline minute retained 129 marked
  and 1,685 controls, contrast −.0707. This uses later data only
  for diagnosis. Removing future measurements preserved the inputs.
- Moving A by −20 or +20 seconds left 1,095 or 1,233 original row
  pairs among 2,072 or 1,998 decisions. Savings against Both were
  −.001018 and +.000027. These stresses do not bound clock error.
- Of 703 worsened forecasts, two misses on 182a→b had A/B rows
  20508/21738 and 20590/21820. The update moved −.003 to +.043 and
  −.033 to +.013. Both peaks came second. The external CSV includes
  all errors. An independent table join and augmented least squares
  reproduced every decision, label and prediction within 1e−8.
  The checker initially divided by zero on a constant predictor.
  Giving constant columns unit scale fixed the checker without
  changing the original fit.

## Coverage and attribution

[Isojunno et al. (2020), the 2005 and 3S field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
provided the tag records, annotations and minute summaries (CC BY 4.0).
The release field definitions identify fl_rate as detections per minute.
Use the archive’s native regular and buzz time scales as in #216.
Use baseline only, including overnight rows. Each view below spans the
indicated UTC dates. The scorer prints its first and last minute starts.

| Deployment dates | Tag rows | B history or depth excluded | No eligible A | Prior A start | Lost marked / control |
| --- | --- | ---: | ---: | ---: | ---: |
| 18–19 Jul 2005 | 199a 1539, b 799, c 772 | 1376 | 128 | 292 | 0 / 4 |
| 1–2 Jul 2017 | 182a 1208, b 743 | 1541 | 2 | 54 | 0 / 2 |
| 5–6 Jul 2017 | 186a 1004, b 830 | 965 | 443 | 90 | 0 / 3 |

Require B depth ≥20 m. Choose the eligible A with shortest lag
before selecting on starts. One A minute can serve two B wearers.
All views stay together, including both directions. No additional
S23 or S101B views. These dates are separate from 2019 but previously
studied in [#216](regular-time.md) and [#495](stroke-transfer.md).
This is exploratory and the outcome differs from #1241.

Follow [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times)
via #216 for separate wearers and clock cautions. Use relative
Start_UTC without fitting offsets to behavior. The common 2005
attachment discrepancy cancels for relative time. Individual 2017
offsets remain uncertain. No continuous attachment, individual click
assignment, distance, direct path, echo rejection, masking, detector
delay, drift or receipt can be verified from these summaries.
No case establishes hearing or even proximity. The
[Azores prey traces](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)
cover one focal wearer. The decisive next test needs both tags on
the same dive with verified arrivals, stroke onset and independent
prey tracks before and after the sound.

## Did the later peaks survive nearby controls?

**The direction depended on control selection.** After seeing the
primary result we [planned a sensitivity check](../../experiments/same-buzz-match.md)
in 445a7781f. Pair a marked decision with a control 3–15 minutes
away on the same two tags. Require B to stay at least 20 m deep at
baseline minute boundaries between them, with matching indicators
for recent buzz time and rising strokes. Prefer closer times, depths
and stroke counts. No replacement. These are retrospective comparisons
of the same observations. Different matched pairs can still overlap.

Of 183 marked decisions, 29 had no eligible control and 9 lost one
to another match. Median absolute differences were five minutes,
57 m in B depth, 84 m in A depth and one B stroke. Two independent
matching implementations agreed on all row pairs.

| Group | Matches | Unequal scores | First / second marked | First / second control | Marked minus control |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199 | 85 | 29 | 4 / 11 | 11 / 9 | −.1059 |
| 182 | 34 | 7 | 2 / 4 | 1 / 0 | −.0882 |
| 186 | 26 | 8 | 1 / 4 | 1 / 2 | −.0769 |

Equal-group difference −.0903, or −.0893 after subtracting Both
from each score. Dropping one group gave −.0971 to −.0826.
B row 2073 peaked second and control 2077 first. In the other
direction 3222 had neither peak while control 3219 peaked second.

The pre-cue contrast was +.0178. Keeping only earlier controls
(108 eligible, 103 matched) gave −.1102 after, −.1002 adjusted,
but **+.0983 before**. At short separations a control outcome
can overlap the marked decision's prior window. In [32ac64a55](../../experiments/same-buzz-match.md#after-matching)
we therefore added a check with earlier controls 9–15 minutes away,
separating the full B windows within each pair.

Only 61 of 64 eligible decisions matched. The difference reversed
to **+.0437** (+.0349 adjusted), with +.0081 before on 60 pairs.
Groups 199, 182 and 186 gave −.0952, +.0833 and +.1429 on 42, 12
and 7 pairs respectively. The last group missed the ten-pair floor.
Median B depth mismatch also grew to 77 m. Changing the gap changes
which hunts qualify. This cannot establish that overlap caused the
reversal. Neither the retired forecast nor a delayed response is
supported reliably by these comparisons.
