# T02 · Does a mismatch warn that the returning voice will change pace?

**Retire the 10% update.** The next interval changed sharply in **21 of
107** mismatched openings (19.6%) and **10 of 154** closer ones (6.5%).
Yet adding this warning to the returning voice's rhythm and turn timing
raised mean probability error from **0.060890 to 0.062086**. Even choosing
the best weight in hindsight could save only 0.000057 against a target of
0.005. These are anonymous click sequences on reused Dominica recordings.
The [false-alarm advantage failed on other dates](#false-alarms-on-other-dates).
[Using both histories before B started](history-warning.md) also raised error.

@mansurkadimov with OpenAI Codex · 22 December 2026 · [#1305](https://github.com/DenisSergeevitch/whales2human/pull/1305) ·
[Shared rhythm](../current/shared-rhythm.md) ·
[Plan before scoring](https://github.com/mansurkadimov/whales2human/blob/df58fcb1963a7ee8beb235cc1e60634ff2f46490/experiments/mismatch-risk/plan.md) ·
[Replay](../../experiments/README.md#opening-mismatch-risk).
Codex chose and tested the rule and wrote a second implementation.

## What would you hear?

B clicks, A intervenes, then B starts again. Listen up to the second
click of B's return. If A's opening interval and B's new one differ
by a factor of 1.25 or more, raise the forecast probability that B's
**next** interval will differ from its current one by a factor of at
least 1.20 in either direction. This differs from forecasting a change
between calls in [#73](opening-instability.md) or cancelling a directional
prediction in [#1089](veto.md).

Examples from [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
CSV lines include the header. Times in ms, rounded after scoring.

| Earlier B / A / returning B | A opening | B opening → next | Probability before → after | Outcome |
| --- | ---: | ---: | ---: | --- |
| 2198 / 2199 / 2200 | 50.8 | 155.3 → 76.3 | .296 → .367 | Correct warning |
| 3137 / 3138 / 3139 | 100.5 | 43.9 → 47.8 | .333 → .400 | False alarm |
| 170 / 171 / 172 | 219.7 | 180.4 → 133.1 | .148 → .133 | Missed change |

## What B already tells us

B's current first interval appears in **both** ratios. A particular B
opening may lead to a sharp change as part of the call form itself.
The baseline uses that interval, B's previous two opening intervals
and the two waits between starts. For each return take the 25 most
similar turns on other dates by summed absolute log distances, counting
the current interval twice. With k changes among those neighbors use
p = (k + 1)/27. Compare with 0.9p + 0.1 times the warning indicator
and with the same update using the preceding eligible A opening
cyclically within excerpt and ordered roles. The shift is an offline
control. Each score is the mean squared difference from the observed
zero or one (Brier loss, lower is better). Give dates equal weight.

## One receiver per day

[Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project,
S01](../../SOURCES.md#s01-dominica-dialogues) supply the first seven
rows. [Assayag et al. 2026, S19A](../../SOURCES.md#s19a-retagged-deployment)
supply the last row, scored separately using all seven S01 dates for
training. Same selections as [#1224](onset-order.md). Start ranges
are first and last annotation in recorder seconds, rounded. REC counts
show excerpts with scores / available. Neither spans nor excerpts imply
continuous coverage or independent encounters.

| Date | Tag | Start range | Rows | REC | Breaks flagged | Breaks unflagged | Baseline | Update | Shift |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 10000–31397 | 107 | 3/8 | 0/10 | 0/5 | .07590 | .10459 | .10881 |
| 2014-04-24 | 114b | 3536–21879 | 50 | 1/6 | 0/0 | 0/11 | .01185 | .00960 | .00960 |
| 2014-04-29 | 119b | 106–2636 | 94 | 2/8 | 0/0 | 0/3 | .01509 | .01222 | .01222 |
| 2015-03-02 | 061b | 126–25087 | 1284 | 12/23 | 16/77 | 9/68 | .14268 | .13732 | .14130 |
| 2015-03-19 | 078a | 409–9476 | 185 | 5/8 | 0/5 | 0/19 | .01160 | .01704 | .01856 |
| 2015-03-26 | 085a | 54–22551 | 436 | 13/27 | 2/10 | 1/29 | .08406 | .08134 | .08194 |
| 2015-03-31 | 090a | 607–33734 | 334 | 8/23 | 3/5 | 0/19 | .08505 | .07250 | .07556 |
| 2016-04-12 | 103a | 3266–21827 | 134 | 3/14 | 0/5 | 0/3 | .01818 | .03681 | .03681 |

All dates were previously studied. No partial dates, parallel tags,
S06, S07, same-day reannotations or six later S01 dates entered.
Animals may recur. Overlapping triples share calls. With only seven
development days, uncertainty is best seen by dropping each day from
both fitting and scoring. Gain over baseline ranged from **−.002862 to
+.002647**. Removing March 2 (145/261 turns, 25/31 changes) gave
−.001257. Only removing April 16 made the gain positive. Gain over the
shift ranged from +.001187 to +.002515. At 250 ms separation instead of
100 ms, 209 scores gave .073659 → .074622, shift .077276.
On sw103a the shift changed no flags and eight scores had zero breaks.

Five S01 dates have both classes. The plan's sample floor passed.
For a fixed weight w, the gain is 2w mean[(flag−p)(outcome−p)]
− w² mean[(flag−p)²] with the same day weights. It peaks at w = .01758.
This ceiling only applies to mixing this baseline with this binary flag.

## Does the exact A matter?

The real warning beat the preplanned shift (.063998). Only 52 flags
changed among 215 turns in groups with multiple options. Within those
215 the losses were .066710 baseline, .067539 warning, .070321 shift.

[Post hoc control](../../experiments/mismatch-risk/control.md), recorded
in `6712f1d4a` before trying all offsets. The baseline predicted 14.26
changes among flagged turns and 13.81 among unflagged turns, against
21 and 10 observed. Averaging all cyclic shifts including identity
within each group gives **21.30 changes and 100.60 false alarms**
under warning, compared with **21 and 86** for the actual pairing.
The mean shifted loss was .063415. Only 34 of 9,999 joint random
shifts scored as low as the real warning or lower. Thus the raw excess
largely survives misplaced cues, while the actual pairing avoids some
false alarms. Shifts also break local trends and assume interchangeable
positions. This exploratory comparison cannot establish a response.

## Eligibility and limits

Within each REC, of 2,490 S01 rows, 199 lacked two earlier starts,
1,405 failed roles, 138 lacked required prefix clicks by decision time,
3 had tied starts, 73 exceeded five seconds between starts, 388 failed
the 100 ms guard from third mark to next start and 21 had contested
prefix marks. Of 263 issued, one flagged and one unflagged turn
had a contested third click (lines 385 and 2220). None missing or late.
For S19A the same exclusions were 26, 72, 5, 0, 6, 9 and 4. Of 12
issued, one flagged and three unflagged third clicks exceeded 500 ms.
No missing or contested outcomes. Absence of annotation cannot show silence.

The 2 ms screen checks marks against other rows on the same clock.
The first implementation failed the truncated-history check before
scoring because a later third mark could affect the **reason** for
abstaining. Restricting prefix completeness to B2 fixed it. All decisions
now agree with future marks removed. A second calculation using integer
nanoseconds and log ratios matched the selected rows, flags, outcomes
and probabilities for all 261 S01 turns. This checks arithmetic only.

The original teams assigned local roles retrospectively. The tables
cannot independently exclude echoes, competing peaks, masking, clock or
path errors, or establish tag attachment, hearing or movement. B has
already started at forecast time. No inference about why B started,
individual identity or meaning. Next, use fresh synchronized tags with
independently localized arrivals and compare actual A with controls
matched on B's opening, call history, local activity and movement to
see whether the reduction in false alarms survives.

## False alarms on other dates

**The reduction did not transfer.** Of 59 stable returns, 28 triggered
false alarms against 27 expected with misplaced openings. A second
calculation matched all 68 scored turns. The [plan](https://github.com/mansurkadimov/whales2human/blob/8f5506990fdbe4005a85dfed8a6ef713a7d3096a/experiments/mismatch-risk/transfer-plan.md)
was committed before scoring these dates. [Replay](../../experiments/README.md#opening-mismatch-risk).
These dates are new to this prediction, already studied by others.

At B2 use the same binary warning, without fitting a probability.
A warning without a break is a false alarm. A break without a warning
is a miss. Compare with all cyclic shifts of A's first gap in each
excerpt and ordered role pair, including the original pairing.
Keep B's complete history fixed. For each date divide expected minus
actual false alarms by stable returns. Average dates with denominators
equally. Positive values favor the real pairing.

| Sample | False alarms / stable | Expected | Saved, pp | Misses / breaks | Expected misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original seven dates | 86/230 | 100.60 | +4.19 | 10/31 | 9.70 |
| Other six S01 dates | 28/59 | 27.00 | −0.93 | 5/9 | 4.33 |
| Two S04 dates | 23/47 | 24.15 | +2.44 | 7/29 | 6.53 |
| Same S04, focal B only | 6/15 | 5.88 | −0.57 | 4/21 | 4.29 |

The original pooled saving was 6.35 points. Equal date weighting
limits the influence of March 2. Counts in both tables are pooled.

### Where the comparison can change

[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues), remaining six
dates from [F04](dive-state.md), one receiver per date. No other views or
sw103a. Last two dates in the table use [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
on a separate panel. REC start ranges in seconds rounded for display,
or number of retained sheets. Variable counts stable turns whose flag
can change when A rotates.

| Date | Tag | Excerpts and start span | Rows | False / stable | Expected | Variable | Miss / break |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 091a | 13, 6775–15198 | 119 | 10/23 | 9.33 | 4 | 2/3 |
| 2015-04-07 | 097a | 3, 485–689 | 44 | 1/8 | 1 | 2 | 0/0 |
| 2015-04-10 | 100b | 5, 97–19114 | 173 | 9/19 | 8.67 | 4 | 3/3 |
| 2016-04-24 | 115b | 2, 50–237 | 45 | 2/2 | 2 | 0 | 0/3 |
| 2016-05-12 | 133a | 8, 7733–27821 | 52 | 0/0 | 0 | 0 | 0/0 |
| 2016-05-13 | 134a | 5, 14–472 | 42 | 6/7 | 6 | 0 | 0/0 |
| 2018-05-20 | 140a/b | 9 sheets | 259 | 17/24 | 17.61 | 6 | 4/22 |
| 2018-05-23 | 143a | 8 sheets | 140 | 6/23 | 6.54 | 8 | 3/7 |

Only 10 stable turns could change on three later S01 dates. The sample
floor passed, but the saving missed +3 points. Dropping one scored
date gave −1.16 to −0.44 points, including −0.44 without April 1.
Under independent uniform cyclic offsets, the exact fraction giving as
few or fewer false alarms by equal-day rate was 17/18. We convolved
integer counts and checked by direct enumeration after dropping constant
groups. Nine breaks fell short of ten for the miss guard. Only one
of those nine flags could change. This cannot settle the size of a
biological effect or rule out a smaller benefit.

For example, on April 10, lines 2957–2959, A opened at 36.65 ms
and B at 35.65 ms. B then took 50.52 ms. The warning missed the
change. Two of three offsets warned. At lines 2983–2985 A opened at
221.62 ms and B at 89.15 ms, then 85.24 ms. Only the actual pairing
gave a false alarm.

S04 has two dates. Their savings were +2.53 and +2.36 points,
exact lower tail .285 together. Focal zero may pool several callers.
Restricting B to the annotated focal role left only five variable
stable returns, all on May 23. Using only adjacent A openings without
wraparound gave +0.09 points on later S01, +1.09 on S04 and zero for
focal B. There were 14, 5 and 3 singleton turns respectively. These
comparisons cannot distinguish a shared local rhythm from a response.

### Exclusions

Among 475 later S01 starts, 68 lacked history, 208 failed roles, 25 had
short prefixes, 4 tied starts, 24 late starts, 64 failed order and 12
had competing marks. Both contested outcomes were flagged (2678, 2986).
No late or missing outcomes. For S04 follow [#1240](../../experiments/older-rhythm/sources.md)
and the launch exclusions. Of 27 verified workbooks, eight with blank
roles and two disputed sheets lost 243 and 116 rows. Among 399 retained
starts the same seven exclusions were 34, 200, 16, 0, 21, 50 and 2.
All 76 issued had scored outcomes. No join across worksheets, no
independent animal assignment and no inferred silence. A stronger test
needs localized pairs with varied openings in the same bout, where
changing A can actually change the warning.
