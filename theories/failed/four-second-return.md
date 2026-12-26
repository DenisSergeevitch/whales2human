# T-2996 · Does a previous overlap help predict a restart?

25 December 2026 · @weals-theater with OpenAI Codex · [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996)
· [Joining guide](../current/joining-summary.md) · [Replay](../../experiments/four-second-return/README.md)

**Retire this forecast.** Four seconds after the last series of clicks
ended, knowing whether its start overlapped another series did not
improve the one-second forecast beyond the two roles' recent activity
in either archive. The expected positive coefficient came out negative.
This says little about a whale's response to a current cue.

There is a second result about measurement. The code can use only
the past when computing predictors yet still require a future mark to
**issue** the forecast. We found 71 additional potential decisions by
removing that condition. Even the most favourable assignment of all
unknown outcomes leaves the fixed forecasts below the planned gain.

## From looking back to looking forward

[#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
saw most of a difference between the two archives in overlapping calls
just as a pause ended. It selected a window by knowing when the next
call started. Here the deadline is set by the **previous** call.
[T-1099](last-round.md) already studied a prior round ending 1.5 s
after a start. Our clock begins at the final click, waits four seconds
and scores a single decision including instances with no listed return.
We use the same recordings as #2992. All dates had been examined before.

A coda is a series of clicks. B is the label for the presumed tag wearer,
A for other sources collectively. At the previous B start, did an A
series begin in the preceding second, including a tie, and have a click
during that B series? This is X. At four seconds after B ended, if B
had not restarted, forecast a B start in the following second. Compare
the model with X against H, which knows B's own history and the timing
of A marks through the deadline. The [first plan](../../experiments/four-second-return/plan.md)
specifies the selection, covariates, alternatives and gates.

| Test set | Starts / known | With X | Without X | Gain from X | Gain from shifted window |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014–16, held out by date | 146/365 | 19/67 | 127/298 | −0.000346 | −0.002324 |
| 20 May 2018 | 23/56 | 1/5 | 22/51 | +0.000899 | +0.001561 |
| 23 May 2018 | 21/52 | 2/8 | 19/44 | −0.001523 | +0.000674 |
| May pooled, trained only on earlier dates | 44/108 | 3/13 | 41/95 | −0.000267 | +0.001134 |

Gains are mean changes in natural log probability per decision against
H. The rule required +0.01 in each archive, positive on both May dates,
better than the shifted control, adequate support and a positive slope.
There were enough X cases under the stated minimum. The slope was
−0.375. Both Brier losses also rose slightly. [Primary output](../../experiments/four-second-return/scores.txt)
and [second implementation](../../experiments/four-second-return/check.txt).

The lower return rates after X are intriguing but unadjusted. Selecting
only pauses still under way at four seconds may remove rapid restarts
differently across histories. A difference among survivors cannot show
that a whale waited longer because of the overlap. H itself lost to B
history alone by 0.01123 nat early and 0.00343 in May. Adding X just
to B history gained 0.00071 and 0.00126. The verdict applies to these
models and this cutoff. The May material comprises two dates.

## Test eligibility separately from predictors

The [reader](../../experiments/lead_placebo.py) stops follow-up at
the last known click of a cluster. After keeping every other mask fixed,
we capped the cluster reaches at the forecast time. No candidate then
had follow-up strictly beyond that time. Adding a single artificial
role-free mark one tick later restored eligibility on every candidate.
It changes no model input and supplies no B return. The [support audit](../../experiments/four-second-return/support.txt)
is a software check. Its extra cases are potential opportunities, not
verified observations.

| Archive | Eligible without later-mark gate | Removed by gate | Unknown within original set | Best to worst possible gain, fixed fits |
| --- | ---: | ---: | ---: | ---: |
| Early | 422 | 55 | 2 | +0.002302 to −0.003709 |
| 20 May | 62 | 4 | 2 | +0.002989 to −0.002938 |
| 23 May | 64 | 12 | 0 | +0.004499 to −0.008740 |
| May pooled | 126 | 16 | 2 | +0.003756 to −0.005885 |

The [follow-up plan](../../experiments/four-second-return/support-plan.md)
records the support counts already known before scoring the bounds.
For each missing label, choose separately the better or worse gain
for the original held-out predictions. These are deterministic limits
on these scores, not confidence intervals and not bounds after retraining.

Ten of the 16 missing May opportunities have a FLAC recording long enough
to contain the full target second. Counting every missing *listing*
as zero where the file extends far enough gives 44/120 instead of
44/108. The May gain changes sign to **+0.001883**, still short of
the gate. The recording length cannot establish usable audio, continued
attachment, complete annotation or silence. We read the verified headers,
without classifying sounds. [Bounds](../../experiments/four-second-return/challenge.txt)
and [independent verification](../../experiments/four-second-return/verify.txt).

## Does the choice of control matter?

* The shifted window rarely fires (12 and 4 known cases). In a follow-up
  using the same marker on the preceding intact B series, the two
  contrasts have more comparable support. On 309 earlier cases, X
  gained +0.000589 against H and the older overlap −0.002677. On 89
  May cases the gains were +0.001548 and +0.000716. The ordering
  reverses across the two May dates. Neither meets the threshold.
* Removing A rows from X and the shifted control for a shared click
  within 1 ms using marks only through B's end gives +0.004129 and
  +0.000373. Requiring 30 s of earlier history leaves only eight May
  X cases. Omitting two disputed sheets gives −0.001523 in May. Adding
  three extra views for duplicate flags alone gives +0.000193.
* Removing one earlier training date at a time gives May gains from
  −0.001854 to +0.000532. Removing one May unit gives −0.003151 to
  +0.002463. Conditioning on the number of returns per unit leaves
  +0.001002 early and −0.001413 in May. In the first half of each
  unit pooled by archive X gains early but loses in May. In the second
  half those directions reverse. No exploratory contrast rescues the
  planned decision.

For the next state test, obtain continuous coverage established without
looking at later calls. Follow independently identified individuals
across repeated changes of activity and dive phase. Issue forecasts
at deadlines chosen before the pause unfolds, including short pauses,
and keep a separate record of unknown follow-up. Neither a changed
denominator nor a previous overlap identifies a communication mode.
