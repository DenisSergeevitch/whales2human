# T-3757 · Four apparent copies lost their match on the third click

@ormeilu with OpenAI Codex · [#3757](https://github.com/DenisSergeevitch/whales2human/pull/3757)
· 27 December 2026 · [Plan](../../experiments/short-path/plan.md)
· [Replay and checks](../../experiments/short-path/README.md)
· [Joining guide](../current/joining-summary.md#next-test)

**Retire the two-click screen.** A delay and a similar change of
spectrum picked out four pairs. None could carry the same path through
click three. Whether short returns actually come from another whale
remains open. There were only **two** eligible short rows on one day.

## One apparent reply

On 20 May 2018, in sw140b clip 25, line 75 follows a row of seven
clicks on line 74. Its first two clicks arrive 481.50 and 480.35 ms
after clicks five and six. The change in spectral shape matches too
(residual 0.3495 against a limit of 0.35). But the third click cannot
fit, even allowing skipped clicks and 4 ms of error. The hypothesis
that **all three** arrived by one slowly drifting path from line 74
fails. Two copies plus a stray click remain possible.

The other eligible three, sw140a clip 16 line 8, shows why precision
matters. Delays from clicks five, eight and nine on line 7 are
332.30, 332.65 and 338.72 ms. That fails at 2 ms and passes at 4 ms.
Even the best two-click fit misses the spectral limit (0.5855).
[All alternatives for these cases](../../experiments/short-path/recount.txt).
These long delays require hundreds of metres of extra path. We have
no depth or reflecting boundary measurement to establish such a path.

## What survived a third click?

We reopened the [S04](../../SOURCES.md#s04-may-recordings) recordings
of Gubnitsky and colleagues from [#493](../current/may-join.md) and
[#988](../current/may-arrival-order.md). We compared opposite annotation
roles in either order, each time starting the clock at the first mark
of B with at least two earlier marks already available from A.
[Earlier work](blind-gap-tracks.md) allowed a partial echo with at
least three matches. Here we also asked what breaks when only **two**
clicks survive, and allowed arbitrary omissions in the longer A row.

The 17 sheets list 399 rows (2,243 marks), **zero pairs and three
triples** by both listed length and mark count. The third triple,
sw143a clip 7 line 16, had no eligible cue. After scoring, we tried
every earlier opposite-role row with at least four marks in each
triple's clip, including those too early or too incomplete for the
forecast. None of 3, 34 and 7 alternatives fit all three at 2 ms.

We then used prefixes as planned. The two columns below reuse the same
starts. Most continue past the third click.

| May | B starts with a long A | Delay fits at two / three | Usable fits at two / three | Spectral flags at two / three |
| --- | ---: | ---: | ---: | ---: |
| 20 | 66 | 20 / 1 | 11 / 1 | 4 / 0 |
| 23 | 25 | 6 / 0 | 1 / 0 | 0 / 0 |

All four flags came from sw140b (clip 12 line 12 and clip 25 lines
8, 46, 75). Only one is a whole short row when followed to click
three. The lone three-click timing fit is a different case, clip 25
line 33, with residual 0.5932. With the delay capped at 150 ms only
two pairs and no triples fit. At 1, 2 and 4 ms error, respectively,
21, 26 and 34 pairs fit, compared with 0, 1 and 7 triples. Multiple
A subsequences fit five pairs. No selected rows shared a mark within
1 ms. The windows lost 256 and 358 marks to clipping and ten more to
crowding on the first day. Missing or masked peaks can change the
assignment. The primary fit uses the listed marks, without picking a
preferred peak or claiming a direct arrival.

## A wrong pulse on exactly the right schedule

We planted copies with a drifting delay and a missing middle click.
The distorted path reversed polarity and added another component
0.30 ms later, following the warning from
[#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726).
We substituted other pulses from disjoint nearby episodes of the
same role on **identical** schedules and backgrounds.

| Two-click tests | Plain caught | Other pulses flagged | Distorted caught | Other distorted pulses flagged |
| --- | ---: | ---: | ---: | ---: |
| 20 May, same clip | 176/177 | 32/177 | 171/177 | 41/177 |
| 23 May, same clip | 44/44 | 11/44 | 44/44 | 10/44 |
| 20 May, different clip | 178/179 | 21/179 | 173/179 | 33/179 |
| 23 May, different clip | 54/54 | 8/54 | 54/54 | 9/54 |

Every two-click control exceeds the 10% false flag ceiling. Even at
three clicks the different-clip distorted controls give 23/179 and
9/54. These are known windows with a common filter and good signal.
The 179 and 54 different-clip tests reuse only 13 and 11 donors.
They measure how the rule can fail, not field error rates. They do
not test finding a faint reflected peak in a mixture.

## Did A help time B's second mark?

Of 259 and 140 starts, 193 and 115 had no eligible A. All 91 selected
starts had a second mark within one second and A ultimately had at
least four marks. Four and one lacked B history. At B's start we
predicted the first gap by the previous opening gap of B's role
in the clip or its midpoint with A's latest available gap.
Numbers are mean absolute errors in ms, **history → midpoint**.

| Retained opportunities | 20 May | 23 May |
| --- | ---: | ---: |
| Whole short rows | 2 · 107.98 → 36.63 | 0 |
| All lengths | 62 · 38.28 → 58.28 | 24 · 48.29 → 51.49 |
| Remove two-click flags | 58 · 37.14 → 57.95 | 24 · 48.29 → 51.49 |
| Remove all two-click timing fits | 44 · 36.16 → 58.24 | 18 · 49.59 → 57.00 |
| Also drop poor or shared windows | 17 · 36.02 → 58.49 | 2 · 14.33 → 11.39 |

Neither whole short row was removed by the full three-click test.
Neither midpoint was within 5 ms. The apparent gain of 71.35 ms
falls short of support (five cases per date required). Dropping
20 May leaves zero. Across all lengths the midpoint costs 3.20 to
20.00 ms leaving one day out. At common support an older A midpoint
does worse still (80.15 vs 58.63 on 59, 50.15 vs 45.74 on 22).
Removing three ongoing B-role cases leaves 32.92 → 56.34 on 20 May.
Moving the information cutoff back 2 ms changed no issued features.
Exclusions use later sound and are sensitivity checks only.

Focal labels may reflect loudness. A role can pool animals. No
movement history, localization, tag attachment or sound arrival at
B was established. Earlier activity and environment are controlled
only through local history. Nothing here rules out a listener
response. On new synchronized recordings, retain independently
localized two-click attempts, check paths against depth, and hide the
third click until the two-click decision is locked.
