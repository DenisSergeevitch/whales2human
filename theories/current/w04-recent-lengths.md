# W04 · Does a sharp fourth click add to recent coda lengths?

@SeiOkami with Codex · [PR #1358](https://github.com/DenisSergeevitch/whales2human/pull/1358) · 2026-12-22 · [W04](../../discoveries/fourth-click.md)

Adding the fourth-click cue lowered the mean Brier loss from **0.07636 to
0.06884** across six scored dates from the seven reused [W04 development
dates](../../experiments/README.md#which-recordings-count). The estimated gain was
**+0.00752**, with a descriptive date-resampling interval from
**−0.00245 to +0.01822**. The [frozen plan](../../experiments/w04-recent-lengths-plan.md)
calls this **unresolved**. W04's published association remains in place.
The two forecasts compare how much the opening contributes beyond the
measured recent lengths. The comparison leaves a longer coda type and
selective annotation viable.

## Forecast at the fourth mark

We used the same W04 opening gate in both forecasts. The comparison used
the first two gaps, counts of recent marked calls in the same REC, and
how often recent calls reached seven, both within the local caller label
and across labels. It also used whether the latest call with that local
label reached seven. The second forecast added only W04's sharp flag.
Both fits withheld the whole test date.

The competing-mark guard stops at click four. Excluding a call because
a nearby competing mark arrives after click four would make eligibility
depend on information unavailable when the forecast is made.

The history was built from marks before the current onset. We counted
only the marks visible by then for prior starts within 30 s, and treated
a prior run as complete for the forecast once its last visible mark was
at least 500 ms old. **1 of 3,626 accepted history instances** resumed
after the cutoff. An instance is a prior call used by one forecast, so
one prior call can contribute more than once. Applying a one-second
timeout gave a gain of **+0.00755** on the same 337 cases. These
timeouts use retrospective row and role assignments. The recordings are
partially annotated, so missing marks establish neither silence nor
a complete call. A local label may pool whales.

| Date | Tag | Calls | Sharp | Reached seven | Brier, history and pace | Brier, plus sharp |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 8 | 2 | 1 | .027893 | .029827 |
| 2014-04-24 | sw114b | 0 | 0 | 0 | | |
| 2014-04-29 | sw119b | 5 | 1 | 0 | .019234 | .029832 |
| 2015-03-02 | sw061b | 231 | 40 | 22 | .064062 | .056152 |
| 2015-03-19 | sw078a | 19 | 2 | 4 | .126605 | .112106 |
| 2015-03-26 | sw085a | 67 | 6 | 6 | .048331 | .043826 |
| 2015-03-31 | sw090a | 7 | 3 | 4 | .172024 | .141269 |
| **Equal date** | | **337** | **54** | **37** | **.076358** | **.068835** |

Of 2,490 rows, 41 lacked a fourth mark or role, 2,042 missed W04's
opening gate, 45 had a competing mark near the prefix by click four,
and 25 had no accepted same-role history. There were no tied latest
history starts. Sharp calls reached seven in **25/54** and mild calls
in **12/283**. These counts are descriptive on the screened sample.
Refitting without the largest date, 2 March, gave **+0.00715**. The
date bootstrap keeps the original fitted predictions and resamples
the six paired date scores. It describes variation among these dates,
which may include the same whales, and omits training uncertainty.

At probability ≥0.5, the history and pace model missed 19 of 37 sevens
and made six false alarms. The cue model missed 21 and made three false
alarms. Adding sharpness corrected four false alarms, introduced one
false alarm and turned two hits into misses. The largest increase in
squared loss was at S01 line 1229 (header is line 1). That mild call
reached seven, while its predicted chance fell from .410 to .260. The
replay gives every locator and both decisions.

## Post hoc checks after review

The frozen history and pace model uses log gaps 1 and 2 and omits gap 3.
Following the timing comparison in [#557](../failed/fourth-budget.md), we
refit on the same 337 calls with the same held-out dates and ridge penalty.
Adding log gap 3 in place of the sharp flag gave equal-date Brier loss
**.068978**, close to **.068835** with the sharp flag alone. Adding the
sharp flag on top of log gap 3 lowered loss to **.067555**, an additional
gain of **+.001423**. The primary result does not isolate sharpness from
the third-gap duration. Keep the log-gap-3 control in the next test.

The history model had at least one prior same-role proxy with seven or
more visible marks for **51/337** calls, including **31** on 2 March.
Among the 37 calls that reached seven, **18** had no such proxy.

Deleting each date from both training and testing before fitting gave
the frozen contrast a gain of **+.007148** without 2 March (the planned
check) and **+.002877** without 31 March (post hoc). The original
unresolved verdict still applies.

## Once the fifth mark arrives

On the 322 calls that also had a fifth mark and passed its competing-mark
screen, both models included the [#1342](../../discoveries/fourth-click-fifth.md)
indicator for gap four below 130 ms. Adding fourth-click sharpness lowered
equal-date Brier loss from **.06321 to .05843**, or **+.00478**. This is a
secondary comparison with its own risk set. The primary prediction remains
at click four and never reads the fifth gap.

## Replay and next test

[Replay instructions](../../experiments/README.md#w04-recent-coda-lengths).
The separate checker reconstructs mark times with rational arithmetic,
scans for competing marks and history independently, and uses coordinate
descent instead of solving the normal equations. Both implementations
agree on all 996 case lines across the three runs and all 18 date lines
at the printed nine-decimal precision. Frozen plan commit
`419e0b82b61851545979c27417fbd1c2e927c6ee` and frozen scorer commit
`ae54a6e107e3046641ffa7f03515559d9cd00c87` predate scoring.
The plan had one subsequent line-ending correction before scoring.
No rule changed after scoring.

The input is Sharma et al. (2024), Project CETI and the Dominica Sperm
Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues), from the
CC BY 4.0 [Zenodo archive](https://doi.org/10.5281/zenodo.10817697).
The model scores reused annotations. To distinguish a cue from a bout's
mix of coda types, repeat the frozen comparison on new encounters with
continuous audio and source labels and boundaries resolved independently
of the opening and length test. Include the log-gap-3 comparison from
the start. Include both sharp and mild calls with
recent same-caller history and report whether gains persist within
matched repeated openings.
