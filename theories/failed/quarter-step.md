# T02 · Should the next opening move toward the incoming one?

**Repeating the tag wearer's last opening was more accurate.** Its error averaged
24.57 ms. Allowing for the recent group rhythm gave 28.58 ms. Moving that forecast
a quarter of the way toward the incoming opening raised the error to 34.47 ms.
These are mean absolute errors with equal weight per recording date.

This retires one simple forecast. [W03](../../discoveries/paired-starts.md) asked
how early two voices could change together. Here we wait for the other voice's
second click and test **the first gap of the wearer's next recorded call**.
Early starts such as W03's three examples cannot be responses to that completed
gap under direct propagation. They do not enter this score. We cannot predict
whether the wearer will call from this partial annotation.

## Two examples on the recorder's clock

- **Miss, 26 March 2015.** See [S01](../../SOURCES.md#s01-dominica-dialogues)
  rows 1759–1761, header counted. The wearer opened around 392 ms. Another
  voice opened around 38 ms. The next wearer opening was again around 392 ms.
  The adjustment increased the error from 0.54 to 88.07 ms. The incoming call
  had 19 clicks, the wearer calls five each. A blanket rule mixes very different
  forms. The eventual length of the incoming call was unavailable at click two.
  [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) uses these
  same S01 rows but forecasts the first-to-fifth-click span; this test forecasts
  only the first inter-click gap. The tests are not independent replications.
- **Win, 2 March 2015.** Rows 871, 872 and 874. The error fell from 81.41
  to 18.97 ms. But a third role began at row 873 before the wearer's return.
  Even this large improvement is ambiguous.

## Which opportunities counted?

[Sharma et al., Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
used acoustic features including arrival angle, channel delay and pulse structure
to distinguish sources. We inherited the labels, independently of our forecast.
We follow [W02](../../experiments/dive.py) in treating role 1 as the wearer
(B). A is the first other role starting within eight seconds after B's second
click. Labels are local and can pool individuals. We cannot recheck waveform,
echoes, direct paths, audibility or preparation to call. Onsets in the table are typically printed to 0.1 ms. That precision does
not quantify annotation error or sound travel time. The time guard ensures
arrival order on the tag only.

Use one tag per development date, selected by annotation volume, and stay
within each exact recording ID. Of 3,030 rows on these dates, 2,491 were on
the selected tags. Of 966 B starts, exclude in order:

| Reason | Starts |
| --- | ---: |
| No incoming start in the window | 331 |
| B already restarted by incoming onset | 158 |
| Missing incoming gap | 3 |
| B restarted during the incoming gap | 65 |
| No annotated B return within eight seconds after A's click two | 73 |
| B returned within 250 ms of that click | 52 |
| Disputed credit for one of the B calls | 2 |
| **Scored** | **282** |

These triples span 47 recording IDs and 712 distinct annotated calls. A
return can supply the prior opening for the next trial. No return is scored twice.

Both disputed triples use row 2261. Row 2549 on another tag also has
wearer credit and matches all four intervals within 2 ms. Similarity can
occur by chance. We exclude both trials without choosing a winner. This
offline check uses the complete call. Restoring both leaves the verdict intact.

## Frozen comparison

At A's second click, take three parts B's last first gap and one part median
opening of nonfocal calls from the previous 16 seconds whose first gap had
finished before A began. Fall back to B alone without that history. Compare
this baseline to three parts baseline and one part A's first gap. No training.
All seven dates are exploratory. We excluded all six spent later dates.

| Date | Tag | Returns | Cue wins / losses | Repeat B (ms) | Baseline (ms) | With A (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 8 | 2 / 6 | 4.28 | 8.01 | 19.05 |
| 2014-04-24 | sw114b | 9 | 2 / 7 | 7.78 | 7.56 | 14.27 |
| 2014-04-29 | sw119a | 6 | 1 / 5 | 65.02 | 69.06 | 74.86 |
| 2015-03-02 | sw061b | 155 | 53 / 102 | 36.14 | 39.30 | 47.55 |
| 2015-03-19 | sw078a | 24 | 14 / 10 | 25.04 | 27.44 | 26.85 |
| 2015-03-26 | sw085a | 52 | 20 / 32 | 13.18 | 26.76 | 35.53 |
| 2015-03-31 | sw090a | 28 | 12 / 16 | 20.58 | 21.91 | 23.20 |
| Pooled by return | | 282 | 104 / 178 | 28.22 | 32.99 | 39.86 |

The [plan](https://github.com/Tmit1/whales2human/blob/288e8711a8e381b767d0b5002e6d5f4dda44b3a4/experiments/quarter-step-plan.md)
required a gain of at least 2 ms. The gain was **−5.895 ms**. Removing any one
date gives −6.98 to −5.04 ms, including −5.50 without 2 March. Under independent,
sign-symmetric date effects, 127 of 128 sign flips give at least the observed
gain. This is the planned one-sided check for improvement. Histories overlap
and seven dates need not represent seven independent groups of whales.

## Attempts to explain the loss

| Separate sensitivity check | Returns | Equal-date gain (ms) |
| --- | ---: | ---: |
| Keep disputed cases | 284 | −5.92 |
| Wait over 500 ms for the return | 249 | −5.62 |
| Previous B call finished before A | 169 | −5.60 |
| Remove matching copies of A in either B | 282 | −5.89 |
| No competing third role until B returns | 240 | −5.97 |

**Does a real cue beat a misplaced one?** Yes. On 269 returns with at least
two trials in the same recording and incoming role, actual error was 34.61 ms
versus 36.28 ms averaging all cyclic shifts of A's gap. Yet the baseline on
those same trials was 28.95 ms. Rotation breaks local context too. A changing
bout or shared movement could explain the advantage over misplaced cues.

**What if the group and the incoming voice disagree?** On 47 returns they
were on opposite sides of B's previous gap. Starting from B and taking the
same quarter step toward either one, A beat the group 26 times and lost 21.
Pooled errors were 29.99 ms toward A, 33.39 toward the group and **26.70
repeating B**. This descriptive comparison is separate from the primary rule.

**Was a quarter too much?** The [first follow-up](https://github.com/Tmit1/whales2human/commit/c512482a0ef65e24561f50ba058537d45de16f88)
found that an infinitesimal step could help. We then bounded
the gain even with hindsight. For origin b, cue a and answer y, each absolute
error is `|a-b| × |w - (y-b)/(a-b)|` when a differs from b. Equal gaps
give a constant. A weighted median of these breakpoints, floored at zero,
therefore minimizes error over all common nonnegative weights w. Divide each
weight by its date's sample size. The best possible reduction was **under
0.001 ms from the baseline and 0.72 ms from B alone**, both below 2 ms.
These are numerical bounds on this sample, with no claim about new recordings or rules conditional on call form.

A separate calculation bracketed consecutive B rows first and used decimal
arithmetic. All 284 triples and their errors agreed before the credit screen.
Checking zero and every nonnegative breakpoint directly reproduced both bounds.
This checks arithmetic on the same recordings. A new test should identify
two callers on synchronized tags, compare like opening forms using only
information available by click two, and control for movement on fresh dates.

[Replay and misses](../../experiments/README.md#quarter-step-forecast) ·
[Open question](../current/shared-rhythm.md) · [PR #8](https://github.com/DenisSergeevitch/whales2human/pull/8)
