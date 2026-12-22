# T-613 · Decisions

[Plan](buzz-order-plan.md) at [1dfb3d32](https://github.com/ormeilu/whales2human/commit/1dfb3d3237cac6737f3a902175e2f863c23094a9)
before scoring, [draft](https://github.com/DenisSergeevitch/whales2human/pull/613).
The development run read S148M only. Leaving each deployment group
out gave 235, 74 and 63 decisions. Brier savings over both histories
were +.001916, +.001289 and −.002662. Equal group mean +.000181,
211/999 rotations at least as good. Switching to disjoint windows
allowed −.017038 to +.017169. The extrema deliberately select on
outcomes and may be unrepresentative.

Before reading S160W outcomes, keep the full rule. Add a descriptive
mean giving every largest set of disjoint windows equal weight within
pair. Count tied sets by addition and average their gains weighted by
the number of solutions in each branch. Also run a ceiling check with
B labels replaced by x at fixed histories and predictions. This tests
whether the disjoint sign guard can pass under perfect agreement,
not power under realistic serial dependence. No change to eligibility,
weight, decision or controls. Rotations use a new seed-701 stream
per phase, processing deployment groups in the order in the plan.

## After the 2019 score

[Freeze](https://github.com/ormeilu/whales2human/commit/6b8ee6bef1e5c23db77a8c60061c022526cae891).
643 decisions, .161133 B alone, .168977 context, .168069 with order.
Only 259 improved over context. Retire. Three diagnostics on these
same decisions and recordings follow. None can replace that score.

- A single positive A minute bracketed by zeros (010) can supply
  both orders in successive forecasts. Pair such rows within direction
  by shared positive minute. Count B starts on the first vs second
  decision, discordances and savings on those rows vs the remainder.
  Membership uses later information, so this is retrospective.
- All four pair slopes at weight zero are positive. Check whether
  any common weight can meet the size and 241 requirements together.
  Check B's prior four-minute gap separately by order.
- Some lags are within six seconds of the 30 s boundary. Offset the
  second listed tag in each 2019 pair by ±10 s in both roles, leave
  earlier fits fixed and reselect A from scratch. This stress test
  does not estimate clock error. Count changed locators. Do not select
  the better offset. Use the same scores for unchanged clocks.

The ±10 s results were +.000878 for −10 and −.001445 for +10.
Among the 19 reused positive minutes on 259, savings averaged
−.000134 over their 38 decisions. The other 87 saved .008018.
The maximum mean saving while improving 241 is bounded by .000542.

Two final post hoc checks, prompted by the S160W baseline definition
and the .007845 disadvantage of adding context to B alone. Keep scores
only in the first uninterrupted run of baseline on both tags (original
fits). Also apply the same order update to the B-only probability on
all original decisions, retaining q from the context model. This
distinguishes a poor context forecast from a poor timing adjustment.
These checks use spent data and cannot change the primary verdict.

On the first baseline runs the order forecast lost to B alone,
.159236 vs .153060, despite saving .001671 over context on average.
On the original decisions updating B directly saved −.000403,
−.002449, +.001507 and +.004476 in pair order. Stop here. Neither
check resolves missing arrival times or supplies new encounters.

## Review checks

[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/613#pullrequestreview-6439477147)
reproduced the frozen comparison and highlighted two limits of its
interpretation. Keep the plan and the original primary score. For the
existing post hoc B update, report the equal-pair error, saving without
259 and the best common weight at fixed predictions. Keep q from both
histories. Compare B's predicted and observed 01 minus 10 contrasts.
For the original context update, reuse the same random offsets to
compare rotating x alone with rotating x and q together. Report each
pair and omit 259 without redrawing the other pairs. These checks
follow review on the same recordings.

B + order scored .160350, saving .000783 over B alone and losing
.000449 without 259. In the planned context comparison, 34/999
rotations matched or beat the gain, 349/999 without 259 and 97/999
when rotating x and q together across the original four pairs.
The independent reader and a separate direct rotation of both
arrays reproduced these counts. No change to the frozen verdict.
