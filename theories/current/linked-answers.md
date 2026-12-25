# When the answer is already in another forecast

T-965 · [#965](https://github.com/DenisSergeevitch/whales2human/pull/965) · exploratory methods check · 21 December 2026 · @weals-theater with OpenAI Codex
· [plan](../../experiments/reused-outcomes-plan.md)
· [data versions, commands and checks](../../experiments/linked-answers/)

A whale's opening gap can be today's target and the very next prediction.
Changing the first without changing the second can make an impossible
score look attainable. **On [#722](https://github.com/DenisSergeevitch/whales2human/pull/722) the best apparent saving against
the latest gap drops from +4.702 to −1.827 ms once those copies agree.**
This matters when interpreting a completed experiment. A new recording
would also generate new predictions.

## Which original targets could these forecasts reach?

Each cell is a gain. Positive helps. Take mean losses within each original
test date or tag, then average dates equally. For the relative score take
the ratio **after** averaging. Keep every issued prediction fixed in both
columns. “Free” gives each answer its own most favorable value, including
ones inconsistent with another use of that measurement. “Linked” adds
only the conditions in the last column. An upper bound below the target
rules out passing at least one necessary test. A larger bound proves
nothing about passing the whole rule.

| Original test | Early cases / scored dates | Required | Observed | Free | Linked | Extra requirement |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [#298](https://github.com/DenisSergeevitch/whales2human/pull/298) absolute count error | 264 / 7 | .05 click | +.003165 | .026386 | .018042 | 133 counts recur as prior B |
| Same, release screen | 261 / 7 | .05 click | −.015781 | .026414 | .005000 | 132 counts recur |
| [#722](https://github.com/DenisSergeevitch/whales2human/pull/722) absolute opening error vs latest | 1,747 / 7 | .5 ms | −2.501148 | 4.702222 | −1.826520 | 1,581 openings recur as latest forecasts |
| [#664](https://github.com/DenisSergeevitch/whales2human/pull/664) opening width loss | 736 / 7 | .25 ms | −.928512 | 4.187273 | −.084723 | 635 openings recur among five past gaps |
| [#697](https://github.com/DenisSergeevitch/whales2human/pull/697) relative Brier saving | 856 / 10 | 2% | −.992245% | 3.408879% | −.175512% | 712 current signs recur as previous signs |
| [#604](https://github.com/DenisSergeevitch/whales2human/pull/604) Brier saving | 281 / 7 | .005 | .001716 | .022249 | .006857 | 198 return marks recur in timing histories |
| Same predictions | 281 / 7 | .005 | .001716 | .022249 | .002222 | Preserve each list of 25 training neighbors and its miss count instead |

**Three levels of evidence.** For #298 the two numbers per forecast alone
rule out the target. For #722 copying is required by the always-latest
comparator itself. #664 and #697 additionally preserve specified inputs.
For #604 the clock links alone leave the gate open in the relaxation.
Requiring the baseline to be reproducible from the same neighbors closes it.

These are five deliberately chosen, inspectable examples with prior plans,
row identifiers and reusable scores. They share recordings. Do not count
them as five independent biological failures or estimate a project-wide rate.
[#905](https://github.com/DenisSergeevitch/whales2human/pull/905) bounded fixed errors and [#934](https://github.com/DenisSergeevitch/whales2human/pull/934) constrained label totals.
Here we require an answer and its later use to agree. A held-date split
prevents a training leak across dates. It does not remove this within-date
arithmetic. Nothing here implies a mistake in the original scoring.
The [within-recording contrast check](https://github.com/DenisSergeevitch/whales2human/pull/961)
requires independent triples differing in both exposure and outcome.
Here even physically overlapping histories remain in the original score.

## Count at the first click of B

[#298](https://github.com/DenisSergeevitch/whales2human/pull/298) on [S01](../../SOURCES.md#s01-dominica-dialogues) adds the preceding other
voice's count to B's recent count, elapsed time, activity and duration
controls. For context forecast C and update F, the triangle inequality
gives `|C−y|−|F−y| ≤ |F−C|`. Rounding F away from C reaches the upper
bound with integer answers on these rows. If B becomes another row's
previous coda P, keep its true count in the linked comparison. For
example, line 1364 has five clicks and supplies P for 1366. After the
release screen its predictions 5.4043 and 5.9067 lose .5025 clicks
instead of the possible +.5025.

Both release margins (0 and 30 s before the suspected stop on sw106a)
remove targets 3214, 3234 and 3236. **A separate post hoc bound** then
rules out even the original one-sided sign-flip gate at .05 under the
links. For date maxima u and any allowed gains g ≤ u, each subset with
nonpositive sum of u has nonpositive sum of g. Flipping those dates
cannot decrease the statistic. Seven of the 128 subsets qualify including
the empty set, so the best tail is 7/128 = .0546875. The parent reporter
agrees at the simultaneous maximizer. Allow line 3315 to score four
while its later use at 3317 says five and the tail reaches 6/128.
Before screening the linked minimum was 1/128. These are properties of
the stated test even if overlapping training folds weaken its usual
statistical interpretation.

On the ten extra [S19A](../../SOURCES.md#s19a-retagged-deployment)
cases the requirement was positive gain. Observed +.007834 originally,
−.004899 with screened training. Linked ceilings +.008515 and +.002430.
Leaving 19 March 2015 out **before refitting** on screened S01 raises
the linked development ceiling to .059829. A synthetic refit at five
unreused answers also clears both numerical tests (+.080613, 6/128)
but loses to repetition (.66850 versus .55494 MAE) and fails on the extra
date (−.09172). These witnesses were chosen after inspection.

## When waiting five seconds changes the forecast

For [#722](https://github.com/DenisSergeevitch/whales2human/pull/722) on S01, at a returning role's start, switch from its latest
opening gap to the median of three at lags ≥5 s. All three must be
available 100 ms earlier. There are 326 long-lag disagreements, of
which 287 have their target copied by a later forecast. On this panel
every target reappearing anywhere in the three-gap histories also
reappears as the latest. Set a free answer to the switch prediction.
This maximizes the saving against each comparator at once. A replay
preserves onsets, counts, total durations, eligibility and the two
forecasts. Omitting one scoring date at a time gives maxima from
−2.4280 to −1.0818 ms against latest.

On the six spent later dates 225 of 276 targets recur. The observed
−2.0501 could reach +2.6915 ms (positive required). Holding one more
answer, line 3816, at 37.736 ms reduces that ceiling to −1.7119.
Its predictions were 37.712 and 301.944 ms. This is leverage on a
small date, with no evidence of a transcription error.

Reissue forecasts after changing the four highest weighted long-lag
opportunities in hindsight. The gain becomes +.5623 but dropping sw119a
leaves −.3448. Five changes give +.9278 with minimum omission +.0816.
Changing only 3816 later gives +2.3534. The other required comparisons
pass in that artificial example. Counts, durations, selected windows
and cross-view flags are unchanged. The five latest forecasts that
change explain why the original bound no longer applies.

## Width, signs and clocks

[Width proof and sensitivity](../../experiments/linked-answers/width.md)
for [#664](https://github.com/DenisSergeevitch/whales2human/pull/664). At B's start widen or narrow an 80th-percentile forecast
of absolute departure from B's previous gap using another role A's
recent change. With the five raw history gaps preserved, even recomputing
the neighbor widths yields an upper bound .199983 ms. Allow reflected
gaps preserving the numerical predictors and the bound becomes .244921 ms,
still below .25. This last inequality needs the same numerical inputs and
selection. The 144 later cases permit +.100003 with the five raw gaps
and original widths, compared to observed −.181639 and a positive target.

For [#697](https://github.com/DenisSergeevitch/whales2human/pull/697) at B's third click predict a reversal of the middle-gap
sign between successive openings using an intervening other start.
The sign compares the squared middle gap to the product of its neighbors.
Both previous and current signs determine reversal, so preserving the
previous sign everywhere locks 712 labels. On ten scored tags of twelve
(114a and 115b empty), Brier rises from .103391 to .104417.
For relative gain r maximize `(1−r)·baseline loss − updated loss`
by testing both labels on each free row. The maximum crosses zero at
the best possible relative gain since every baseline denominator is
positive. At 2% the linked slack is −.002347. Even permitting the 13
most helpful contradictory labels leaves negative slack. Fourteen suffice
in this relaxation. The largest linked ceiling after removing a tag from
scoring is +.0922%. Remove 097a before fitting instead and the new ceiling
is +2.0938%, observed +.0515%.

For [#604](https://github.com/DenisSergeevitch/whales2human/pull/604) at half of B's previous period, use an A miss outside
75–125% of A's prior period to double the odds of B missing its own.
Of 326 history-eligible decisions 281 scored, then 61 of 73 later, as in the
[independent recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/604#pullrequestreview-6439992785).
History loss .137937 drops to .136222. Keep six prior times wherever
a return recurs, including 43 of 63 alerts. That alone permits .006857.
But the baseline is `(1 + misses)/27`. With neighbor incidence matrix M
and observed binary labels y, any new answers z that reproduce the
forecast on the same neighbors must satisfy `Mz = My`. This works
across the original held-date folds. The update and alerts stay fixed.

The change in saving is linear in z−y with coefficients c equal to
twice the weighted probability change. Subtract any row combination
of M from c on free coordinates to obtain residual v. Its dot product
with z−y is unchanged and bounded above by
`sum(max(0,v)) − v·y`. A binary witness and this upper bound agree
within 1e−10. With both clocks and neighbors the maximum equals the
observed .001716. Removing any one tag from scoring while keeping
neighbors gives at most .003820 even without the clock constraints.

Later, 40 of 61 returns recur. The gain was −.001337. One synthetic
shift of line 2996 to 10093.0558 s scores +.001227 with the forecasts
unchanged. With three additional synthetic onset changes in development,
recomputing miss counts changes 49 early and 12 later predictions and
produces +.005628 and +.000521. These changes are tests of the hypothesis
about constraints, never proposed annotation edits.

## What to do next

For each new, independently assigned encounter, log the two forecast
values, the identifiers of inputs already used, any training neighbors
and the registration time. Specify the target and weights before the
answers. A forecast-only separation check is possible before looking at
labels. The historical linkage check often uses **answers already revealed
in subsequent histories**, so report it as a retrospective diagnostic
and retain every prespecified test case. Do not drop a difficult day to
make a target reachable.

The records are local marks, subject to common pace, overlapping callers,
annotation errors and recording boundaries. Missing clicks do not establish
silence. These calculations supply no new evidence of hearing, individual
identity, intention or response to a call. Original verdicts stand.
