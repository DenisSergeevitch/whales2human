# Does a brief chase predict the kind of search ending on another tag?

29 December 2026 · @SeiOkami with Codex · exploratory analysis of reused annotations

[T-396](../../theories/current/buzz-five.md) and [#4318](../../theories/failed/brief-chase.md)
asked whether a short burst of rapid clicks on tag A forecasts an end to a search train on tag B.
In #4318, 74 of 129 listed ends had a B BUZZ start within one second. The fixed short-buzz
adjustment worsened the forecast of any end. The report did not compare forecasts of the two
kinds of ends. We know these aggregate results and all six deployment groups were used before.

At five seconds after the first listed return to regular search clicks on A, ask whether a
new local low in the duration of A's completed buzz adds information about a transition to
a marked buzz on B in the next 15 seconds. A cue associated specifically with B entering
pursuit should improve the forecast when it moves probability toward a marked BUZZ transition.
A cue associated with B's broader search state could instead move probability toward an
RC ending with no nearby BUZZ mark, or have no incremental value once both histories are
included. These assignments refer to tag annotations. An ending without a nearby mark
can include an undetected buzz and does not establish silence or an end to foraging.
[T-4291](../../theories/current/buzz-wait.md) tests a 30 s wait against prior quiet
moments. [#4606](https://github.com/DenisSergeevitch/whales2human/pull/4606) audits
the comparability of those earlier controls. Here the unit, issue time and outcome
are the B search train, A's observed return and the kind of B train ending.

## Inputs and recording units

Use Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
[OSF g698z](https://doi.org/10.17605/osf.io/g698z), v1, CC BY 4.0, with credit to
3S and the Norwegian field and acoustic audit teams. Read two repository adaptations of
`experiment_clean.RData` (upstream SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`).
Use the file bytes from base `17a427defdd6b1d084c02b253203027dbef7eb91`
when the files are absent in a sparse worktree. Verify SHA-256 before use.

| Adaptation | SHA-256 |
| --- | --- |
| [#3107 RC/BUZZ extract](../dc-blackfish-audit/extract/README.md), `experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz` | `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d` |
| [#3847 minute table](../../theories/current/norway-heading.md), `experiments/tagged-course/norway/headings.csv.gz` | `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b` |

The six ordered deployment groups and both tag lists are the same as in #4318 and
[T-3404](../paired-effort-plan.md). A group includes any overnight continuation, other
tags and alternate annotations including S429C, S101B, S299R, S148M and S160W where
available. Prior uses include T-396, #4318, T-3404 and T-4291. T-2066 also used 255
and 259. There are no reserved groups. A leave-one-group-out fold keeps all views
of its test encounter out of that fold's neighbors. Individual whales can recur.

| Group start | A to B |
| --- | --- |
| 2005-07-18 | sw05_199a → b, b → c, c → a |
| 2017-07-01 | sw17_182a and b, both directions |
| 2017-07-05 | sw17_186a and b, both directions |
| 2019-09-01 | sw19_244a and sw19_245a, both directions |
| 2019-09-12 | sw19_255b and c, both directions |
| 2019-09-16 | sw19_259a and b, both directions |

Apply [known-faults.csv](../../tools/known-faults.csv). Leave out 241 with no matched
minute track, 248 with shared wearer and 255d with failed pressure. Use no compass,
blackfish, S160W buzz flags or future-looking predictors. Align by each marker's
`GMTtime` and minute `start_utc`, without equating minute indices or using
attachment as time zero. In the main calculation use every session as in #4318 and include
the latest completed sonar flag, even in Baseline. A separate check omits all test rows
on which either latest completed minute has sonar marked. Earlier or missed sonar can
remain in those rows. S2648R lists buzzes lacking S160W minute marks, but absence from
S2648R still cannot verify absence of an acoustic event.

## Fixed forecast opportunities and labels

Reproduce the opportunities of the [#4318 plan](../brief-chase/plan.md) and
[scorer](../brief-chase/score.py) without changing their eligibility or binary labels.
Pin that Python source at the base above (SHA-256
`905c80e60c3385a0db90965cb2ea1c6b0b504934b832540426e4752611b5e8e4`).
The independent prefix selection in its [checker](../brief-chase/check.py) is separately
pinned at SHA-256 `f4178016f1f735803c1c116832fe911bfb71115d0e131c76b92c26701c8ae235`.

- Convert times and durations to milliseconds with Python float and `round(x * 1000)`
  (nearest, ties even), UTC for minute stamps. Compute ends by adding rounded duration
  to rounded start. Discard nonfinite values and nonpositive rounded durations. Collapse
  exact duplicates per tag and label, keeping the first one-based data row as locator.
  Merge touching or overlapping intervals within each tag and label, keeping the locator
  of the earliest start and smallest original row at tied starts. Reject duplicate minute
  times. Depth is the minute's `least_depth_m`.
- For each merged A RC start `r` in chronological order, take the latest merged A BUZZ
  starting strictly before `r`. Its end must be in `[r-30 s,r]` and the previous A RC
  must not have started strictly after that BUZZ's start. Require five prior A RC runs,
  and six prior A BUZZ runs. Issue at `t=r+5 s`. Reject a succeeding A BUZZ starting
  strictly before `t`, or a B BUZZ that starts within 1 s inclusive of the nominated
  A BUZZ start. At eligible nominal cases the latter interval lies strictly before
  issue. For timing stresses keep the parent's assigned clocks and same copy screen.
- Require B's latest RC started strictly before `t`, has age at least 15 s, and
  ends at or after `t`. Require five prior B RC runs and no B BUZZ start between
  the B RC start inclusive and issue exclusive. On each tag use its two latest
  completed minute records, including a minute that ends exactly at issue. They must
  start 60 s apart, their depth values must be finite, the newest depth at least
  100 m and its minute end less than 60 s old. Compare A and B using their own completed
  histories under the specified alignment. Use the first eligible issue per B RC within
  each direction. After issue require each tag's final minute end to reach issue plus
  15 s. Keep track of exclusions, with no replacement after follow-up loss.
- Label **continue** when the B RC end is later than `t+15 s`. Otherwise label
  **buzz transition** if any B BUZZ start falls within 1 s inclusive of the B RC end,
  and **other marked end** if no such BUZZ is listed. Count RC ends exactly at issue
  or 15 s later. Use the parent's proximity outcome, which can consult a BUZZ start
  up to one second beyond the RC-end horizon. Report how many positive labels rely
  solely on such a start or occur without a full final 1 s of minute-table follow-up
  on B. The parent follow-up checks recorded minute availability, with no raw audio
  verification. No forecast uses the B RC end or a B BUZZ at or after decision time.
- Short means A's current buzz duration is strictly below all five previous A buzz
  durations. Stale applies that comparison one buzz back, against its own preceding
  five. No frequency or duration cutoffs are estimated from test groups.

The primary table must match the published 398 cases (63 short), 129 ends and 74
buzz transitions. The independently truncated histories must confirm case locators,
features, short and stale flags for the nominal score, including the test of a B
start exactly at issue. Disagreements stop the diagnostic until reconciled.

## Three-class forecasts

Retain the same parent shared-history feature distances and neighbor identities for
all models. For each issue, choose 25 scored rows from other groups with the smallest
sum of absolute differences, in parent order. Break ties by group order above, B
tag suffix, issue time, then the parent case sort order. Abstain if fewer than 25
are available. The fourteen features are: log2 B RC age in seconds, log2 last B RC
duration and log2 median of the past five B RC durations in seconds, B latest depth
divided by 100, B latest-minus-previous depth divided by 50, B latest-minute sonar
indicator (yes = 1, otherwise 0), A last RC and median-of-five RC log durations and
the analogous three A minute features, log2 current A buzz duration, log2 median
duration of the preceding five A buzzes, and log2(1 + seconds from current A buzz
end to A RC start). A's five earlier RCs are those before `r`. Use Python
binary64 arithmetic, absolute distances and `math.fsum` as in the parent.

Count the neighbors in each of the three classes, in order continue, buzz transition,
other marked end. Set each baseline probability to `(count + 1) / 28`.
For the current cue set `d = 0.10 * (short - mean neighbor short)`.
The **buzz-transition model** transfers `d` from continue to buzz transition.
The **other-end model** transfers that same amount from continue to other marked
end. In each case bound the transfer below by minus the baseline target probability
and above by the baseline continue probability. A negative transfer sends mass in
the opposite direction. This holds the third probability fixed and preserves
a valid sum of one. The **stale model** uses the buzz-transition transfer with the
stale flag and its neighbor mean. There is no parameter fit or selection beyond
the specified leave-one-group-out neighbor calculation and no model tuned after
outcomes. The 0.10 step is the published parent adjustment for any RC ending.

The primary metric is multiclass Brier loss, the sum of the three squared
probability errors, with mean per deployment group and the unweighted mean across
nonempty groups. Report the class counts, number of short forecasts, four losses,
and baseline minus each adjustment overall and by group. Report how many groups
each model improves and the range of gains leaving one group out at a time without
refitting. Show the held-out case predictions and loss differences on request by
source row locators, and an error count per model using the highest-probability
class with ties broken by the above class order.

Stress by rebuilding opportunities and folds with the parent shifts of `-5000`
and `+5000` ms on A's compared clock, moving the A minute and sound timeline
relative to B (in the parent implementation this is comparison at a shifted B
instant). Also rebuild at `-60000` ms, the parent's comparison to earlier B
behavior, and with one coherent `+150000` ms advance of the 259a device's
minutes and all marks in both roles before the unshifted parent selection.
This is the upper scenario from T-4291, not a measured correction. Report changes
in group support rather than substituting the same denominator. Rescore the fixed
nominal predictions after removing test rows with latest sonar on one or both tags,
without refitting. Report the approximate magnitude and direction changes without
treating shifts or exclusions as new encounters.

## What could this study detect?

Call the comparison under-supported if fewer than five deployment groups each
have at least ten scored forecasts and two short forecasts in the nominal data.
Also require at least one case from each end class overall. A nominal
buzz-specific candidate must lower the equal-group Brier loss by at least 1%
relative to baseline, have lower loss than both other-end and stale models, and
lower loss than baseline in at least five groups. For a guarded candidate require
positive baseline gain on both ±5 s shifts, with +150 s device advance, on each
omission, and in the no-latest-sonar subset. The nominal gain must also exceed
the gain after the −60 s shift. A nonempty guarded result is required for each
comparison. If the nominal gate fails or a guard reverses it, report the specific
failure or uncertainty, retain all scores and leave the specificity unresolved.
The thresholds diagnose forecast utility. Even under independent fair signs,
five wins out of six or better has one-sided probability 7/64. Folds share training
groups, windows share hunting conditions, and the inherited ten-point step could
miss smaller or differently timed effects. No absent recipient response, independent
replication or translation-stage check follows.

The archived assignments distinguish devices. Distinct producers, tag attachment
at every decision, the detection latency of the marks, received levels, direct
arrival, echoes and masking remain unverified. No sample-rate or inter-device
drift correction can be estimated from these extracts. The 2019 clock scenario
cannot distinguish sound transport from the history and prey context both whales
shared. Use synchronized raw receiver audio and independent wearer and prey
observations for that test.

## Replay and independent check

From the repository root with Python 3.11+ and its standard library, run
`python -I experiments/brief-chase-transition/score.py` and
`python -I experiments/brief-chase-transition/check.py`. For the complete nominal
case predictions add `--cases` to the scorer. The checker independently reconstructs
nominal B transitions from the pinned primitive rows, compares the prefix-defined
cases and a separately implemented probability and loss calculation, and verifies the
same nominal locators and per-case forecasts to absolute tolerance `1e-12`.
A replay uses the original two public extracts and requires no online download.
