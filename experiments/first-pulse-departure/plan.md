# T02 · Can a pulse interval outside a caller's recent range forecast the wearer's return?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory, plan before scoring.

A is a marked non-wearer local role, B the tag wearer. At A's first marked
click +10 ms, a larger departure of A's within-click pulse spacing from its
recent same-role value is predicted to shorten the wait until B's next marked
start. Shared activity, B's own schedule, stable caller morphology and
measurement errors can mimic novelty. The discriminator is a date-held gain
beyond a model already given both absolute pulse values and both histories,
surviving broken alignment and ambiguity about half and double intervals.

## Reuse and limits

Use the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project
provide the retagged tables and field observations. Source terms for the
table are unclear, so link only. One view per date, groups and tags fixed:

| Date | Primary | Alternate views, attribution screen only |
| --- | --- | --- |
| 2014-04-16 | sw106a | sw106b |
| 2014-04-24 | sw114a | sw114b |
| 2014-04-29 | sw119a | sw119b |
| 2015-03-02 | sw061b | |
| 2015-03-19 | sw078a | sw078b, sw078c |
| 2015-03-26 | sw085a | |
| 2015-03-31 | sw090a | sw090b |
| 2015-04-01 | sw091a | sw091b |
| 2015-04-07 | sw097a | |
| 2015-04-10 | sw100a | sw100b |
| 2016-04-12 | sw103a | |
| 2016-04-24 | sw115b | |
| 2016-05-12 | sw133a | sw133b |
| 2016-05-13 | sw134a | |

These are the alphabetical S19A views in [#398](../../theories/current/first-beat.md).
All fourteen dates and their overlapping S01 views are spent. #398 reported
absolute first IPI vs history (488 wearer returns, 996 vs 1,002 ms).
[#685](../../theories/failed/ipi-clarity.md) tested steadiness *across* the first
three clicks against the wearer-start hazard. [#1587](https://github.com/DenisSergeevitch/whales2human/pull/1587)
studied short table IPIs versus the wearer rising and found disagreements on
sw061b. Here we test first-click departure *across calls of the same local
role*, and forecast marked coda latency. These public results, input header,
dates and tag metadata are known. No departure scores have been seen.

No independent location, direct-path, echo, amplitude, motion or audio
coverage check is available here. Arrival at the tag is not evidence of
arrival at an ear. B is the provisionally credited wearer, and local A role
is not a confirmed animal. Pulse error and role assignment may be correlated.
The [#748 audio audit](../../theories/current/audio-ipi.md) found unreliable
non-wearer table IPIs, including reads at half spacing. Even an apparent gain
would need independent cross-view pulse and source verification.

## Clock and row rules

Use `Tag`, `REC`, `Whale`, `Focal`, `TsTo`, `nClicks`, `ICI1..ICI40`
and `IPI1` only, with CSV line numbers (header = 1). Use the tag clock,
not cross-device offsets. Convert decimal seconds for starts and gaps
to integer ns separately, round half to even. Sort by start then line.
Click times are cumulative, stop at first missing/nonpositive ICI or beyond
40 gaps. Rows with unknown end remain potential starts, never fill their
gaps. A valid source has positive integer Whale, with `Focal` numerically
0 for Whale >1 or 1 for Whale =1. Other marks can block or censor, never
supply a history or return. Blank or nonfinite IPI is unmeasured, as are
values outside the closed 1–10 ms range, including 65535.

Copy [#398's](../first_beat.py) 30 s recovery buffers: accept times strictly
before cut minus 30 s, where cut is 26830 (061b), 35600 (078a),
34260 (085a), 32485 (090b), 30655 (106a), 32175 (106b), 23390 (114b),
33470 (119a), 31620 (119b), otherwise no cut. Check each included
cue decision/history/return at its own time. Compare all recovered clicks
on the same tag for collision checks, even across different REC labels,
but build both histories and targets within one REC only. No cross-REC
or cross-tag latency. Record malformed rows or unknown ends; a missing
parseable tag, REC, or finite start stops the replay.

As a retrospective sensitivity, copy the #398 disputed wearer screen.
Flag both same-date, distinct-tag valid wearer marks of the same 4–41 click
count whose complete corresponding gaps differ by at most 2 ms each. Any
such credited wearer in the two starts or target excludes the opportunity
from that strict score. A chance gap match can veto an otherwise valid mark.

## One trial and two predictions

1. Use each marked valid non-wearer onset S. Issue at Q = S +10 ms.
   Require the only stored click on the tag in [S−10 ms,Q] to be S itself.
   Reject tied onsets at S. Take the last two rows labeled role 1 or Focal 1 in the same
   REC before S (do not skip invalid or tied histories). Require both valid
   wearer rows, positive interval 1–8 s inclusive and youngest age at S in
   (0,8] s. An onset is tied if any other row on the tag has its start at that
   time. An invalid or unresolved wearer start at or between the two blocks
   issuance. A wearer start at or between S and Q is blocked by the click gate.
   No requirement for A's later length or end.
2. Take the last up to three valid earlier rows of A's local role in
   [S−60 s,S), sorted latest first, before the release cut. Reject ties in that
   selected history. For A's history pulse reference use the median of
   measured first IPIs among those rows, requiring at least one. For A
   activity use all valid starts of that same local role in the time windows
   below, irrespective of pulse measurement. Require A's own first IPI
   measured to issue this comparison. Report missing cue and history
   measurements separately.
3. Take the first row after Q in the same REC marked role 1 or Focal 1.
   Do not skip a doubtful mark. Score it only if valid wearer, strictly
   after Q and at most Q+8 s, before release cut and with exactly one
   recovered tag click in the closed ±2 ms interval around its onset.
   No subsequent mark, late mark, and ambiguous mark are reported
   separately. B may have been active earlier; the strict diagnostic below
   checks this using observed boundaries. Other roles may start before the
   target. Retain the earliest Q per target line among scorable cases, cue
   line breaking any tie. Report decisions discarded by target reuse and
   a sensitivity retaining all scorable cases. Latency is conditional on
   observing B; a missing annotation never implies silence.
4. Predict `log(wait_seconds+0.1)` (all logs natural). History features:
   B's last interval, B's elapsed time at Q, elapsed divided by last
   interval, age of A's prior start at Q and number of valid A and B starts
   separately in [S−8 s,S) and [S−30 s,S). If there are earlier nearby other
   roles besides A, their combined valid count in [S−30 s,S) is also given.
   The **absolute-pulse** comparison adds both log current IPI and log
   reference IPI separately to this history. The **departure** fit gives it
   the further feature `abs(log(current/reference))`. It is a nonlinear
   effect of those two inputs, so this contrast concerns incremental
   accuracy of that specific feature over this baseline. Direction is a
   negative standardized departure slope. A pure training median of the
   transformed wait is a secondary check.
5. Hold out one calendar date at a time. In training each row has weight
   1/(scored rows on its date), for equal total weight per date. Center and
   divide by weighted population SD (use 1 if zero). Fit weighted squared
   error plus 0.1 times sum of squared slopes, free intercept. No score,
   standardization or coefficient from held date enters the fit. Clip fitted
   log predictions to [log(0.1),log(8.1)]. Average paired absolute errors
   within dates, and dates equally. Report per-case prediction, loss and
   cue/target locator on request, per-date losses, coefficients, omissions
   and each step of selection. Robustness includes omitting the largest
   scored date (earliest date breaks a count tie) both from training and test.

## Tests against artifacts and decision

- Break alignment by 199 circular shifts of only the departure column
  within held Tag/REC/A-role, in Q then line order. Draw offsets uniformly
  from 1 through block size minus 1, leave singletons fixed, random seed
  231222, iterate blocks sorted by key. Keep trained models and other
  features fixed. Compare actual and shifted gain on the same date-weighted
  sample restricted to blocks of at least two. Report upper tail with ties
  and add-one correction. This is a perturbation of the new feature, not a
  realistic forecast for an independently chosen pulse.
- The fixed alias diagnostic excludes rows with
  `abs(2*current-reference)<=0.10 ms` or
  `abs(current-2*reference)<=0.10 ms`. Refit within the same folds on that
  restricted panel. Compare both errors, show removals by direction and date.
  This addresses half/double ambiguity, not all waveform errors.
- Strict retrospective diagnostic also excludes any disputed wearer mark
  under the cross-tag screen, any last B mark whose complete end is unknown
  or >=S, and any target <100 ms after Q. No refitting in this diagnostic.
  Count excluded cases separately and explain why neither tag arrival nor
  retrospective assignment identifies a physically directed reply. Confirm
  through a separate replay of selected rows and fit/score arithmetic.
  Verify predictions and issuance against removing clicks and rows after Q,
  keeping phase-known histories and coefficients fixed.
- At adequate coverage (at least 100 unique scored returns, at least six
  dates with ten returns each, at least 40 rotatable returns across at least
  four dates), require a gain of at least 0.01 in mean absolute log error
  over absolute-pulse, positive gains and negative slopes on a majority of
  scored dates, positive largest-date deletion/refit and permutation upper
  tail <=.05. Also require positive strict and alias-restricted gains, with
  at least 40 returns over four dates in each. If primary support is met but
  any core forecast criterion fails, retire this departure rule in this
  sample. If only sensitivities lack support, any positive primary result
  stays inconclusive. A negative directionally consistent diagnostic
  indicates the primary result cannot substantiate a sound departure.
  No inference about senses, response causation or an unmarked return.

Replay with Python 3.11+ and standard library from the repository root.
The optional trace is a local derivative; do not publish it.

```sh
python3 -I experiments/first-pulse-departure/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
