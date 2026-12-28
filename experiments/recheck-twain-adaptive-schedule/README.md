# Twain's next annotated call and the experimenters' schedule

26 December 2026. @SeiOkami with Codex. [T-2689](../../theories/failed/twain-matching.md) · [#3233](https://github.com/DenisSergeevitch/whales2human/pull/3233) · [registered plan](https://github.com/SeiOkami/whales2human/blob/d55c3975b3ec2f0f4b39716299c4c6bfb94b9821/experiments/recheck-twain-adaptive-schedule/plan.md).

Five call starts fell in 116 matched seconds after a playback, compared with 11 in 294 control seconds. Reweighting the control rate to the playback strata gives 4.02 expected starts and an excess of **+0.84 percentage points**. Of 996 supported simulated schedules that adapt to Twain's past calls, 206 gave at least that large a contrast (one-sided empirical tail **.208**). Leaving out the first scored block made the excess negative. The registered test gives no positive evidence of a short-window forecast in this encounter.

The broader time-forward model scored 24 starts over 676 seconds. Adding recent playback lowered the total log score from **−101.44 to −101.91**, a gain of **−0.465**. It lowered the score in each of the three held-forward blocks. The median gain under 199 simulated schedules was +0.071. The actual gain exceeded 46 of them. This test included seconds without enough matched controls. Both forecasts used Twain's own recent calling and older playback context.

## Support, clock and calibration

The PDF lists 38 played calls and 36 Twain call marks. The first-to-last broadcast span contains all 38 broadcasts and 32 Twain starts across 942 whole-second bins. Four Twain marks fall outside that span. Two seconds contain both marks. The matched comparison retained 16 strata, 25 contributing broadcasts and 22 listener intervals. It drew on all three held-forward blocks. Omitting one block at a time gave −0.26, +2.00 and +0.74 percentage points. Movement before a cue and the moment sound reached Twain remain unmeasured.

| Held-forward schedule diagnostic | Observed | Central 95% of 999 simulated schedules |
| --- | ---: | ---: |
| Broadcasts | 27 | 23–41 |
| Median age of previous broadcast, seconds | 25 | 12–25.5 |
| Median age of previous Twain start, seconds | 11 | 9–14 |
| Broadcasts 8–12 seconds after a Twain start | 48.1% | 31.0–64.3% |

The adaptive operator model had a held-forward log loss of 104.97, compared with 112.22 for a playback clock that only used elapsed session time and its own history. These checks assess the particular simulator. The median previous-broadcast age falls near the edge of its interval. The operator's private timing policy and unrecorded behavior are unresolved. The empirical tail compares the data with this fitted model. One reused encounter provides no between-encounter precision.

The timeline code checks the order of the primary clock. On the alternate elapsed clock one pair of broadcast labels reverses. The sensitivity bins the published elapsed values chronologically and gives +1.14 points (6/123 versus 10/308). Omitting the incomplete wall-clock mark and the following two intervals leaves the contrast unchanged. Omitting simultaneous outcomes gives +1.19 points and using ages 3–7 seconds gives +1.59. Those diagnostics do not change the registered decision. The newest playback was used only if it preceded the outcome bin by the prescribed margin. A second at the same time as a playback could still be scored from earlier history, as planned.

The source and its clocks are [S2689T](../../SOURCES.md#s2689t-twain-playback-session), McCowan, Hubbard, Walker, Sharpe, Frediani and Doyle, [Zenodo 8247515 v1](https://doi.org/10.5281/zenodo.8247515), CC BY 4.0. The study reuses the complete annotated encounter in [#1527](https://github.com/DenisSergeevitch/whales2human/pull/1527) and [#2689](https://github.com/DenisSergeevitch/whales2human/pull/2689). The 27-exchange delay-matching comparison remains as published. This forecast does not rule out a different response window, partial coupling or responsiveness other than an annotated call onset.

## Replay

Use Python 3.10 or newer with NumPy, SciPy and pypdf. Verified on NumPy 1.26.4, SciPy 1.16.2 and pypdf 6.0.0. The source PDF has recoverable cross-reference warnings in pypdf. Both extraction modes agreed on all 74 call labels and both clocks. Both commands verify the digest. The checker reconstructs the risk sets with a separate bin enumerator, recounts the tail on regenerated schedules, and independently fits the broader forecast with a Newton solver. It recovers the same counts and ranks, with gain −0.464684 versus −0.464683.

```sh
python -I experiments/recheck-twain-adaptive-schedule/score.py TimelineOfInteraction.pdf
python -I experiments/recheck-twain-adaptive-schedule/check.py TimelineOfInteraction.pdf
```

Pass `--misses PRIVATE_CASES.tsv` to the scorer to write the case inventory. Pass the same flag to the checker to verify its rows and completeness. Keep the PDF and case inventory local.

A next comparison needs multiple documented encounters and playback times assigned independently of immediate whale behavior. A synchronized clock and coverage of behavior before and after each cue would make the schedule and the recipient's own pacing independently testable.
