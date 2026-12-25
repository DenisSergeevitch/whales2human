# T02 · Did a faulty history hide a better forecast?

**No improvement on either May date.** Two calls attributed to the same
tagged whale overlap and point to two of the same sound peaks. One forecast
used both as its entire history of that whale. Dropping it and a second
forecast with a weak mark still left the new cue **7.95 ms worse** than the
older one. Simply repeating the tagged whale's last opening was best.

@Waland2 with OpenAI Codex · [PR #198](https://github.com/DenisSergeevitch/whales2human/pull/198)
· [Plan before replay](https://github.com/Waland2/whales2human/commit/aab8656661409087b12fef8998aebeab0fc118f6)
· [Decisions and controls](../../experiments/may-opening-plan.md)
· [Reproduce](../../experiments/README.md#may-opening-audit)

## Where the history breaks down

In [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
`sw140b_Coda_25` rows **52 and 54** both have Focal = 1.
Row 54 starts about 685 ms before row 52 ends. The first gaps are
955.29 and 235.89 ms. Their listed intervals between pulses *inside*
a click also differ (2.81 and 2.58 ms). They are the only overlapping
wearer pair in the 27 worksheets. Row numbers include the header.

Here are the marks nearest the ends, in zero-based samples at 60 kHz.
For each mark, search ±2 ms for the strongest filtered pulse.
The last column uses the raw absolute maximum within ±1 ms instead.

| Click in 52 / 54 | Rounded marks | Filtered peaks | Raw peaks |
| --- | --- | --- | --- |
| 4 / 3 | 6087850 / 6087883 | 6087833 / 6087833 | 6087849 / 6087849 |
| 5 / 4 | 6095156 / 6095383 | 6095155 / 6095263 | 6095170 / 6095372 |
| 6 / 5 | 6102119 / 6102157 | 6102121 / 6102121 | 6102118 / 6102118 |

This makes two distinct wearer turns questionable. It does **not**
show which annotation to change. Two filtered peaks also coincide
at ±1 ms, all three at ±5 ms. None coincide at 20 shifts of row 54
by 10–100 ms either way. That control is weak because the searches
can no longer reach the same samples at ±2 ms. In a post hoc check,
split the raw searches at the midpoint so each sample belongs to at
most one mark. The weaker peak reaches 43%, 15% and **98%** of the
stronger one respectively. Another strong arrival at the end remains
plausible. A single channel cannot separate two animals from multiple
paths or parts of a click.

The affected forecast used rows 52 and 54, older cue 53 and fresh
cue 55 to predict 56. Both first gaps were available before 55 began.
Its errors were 258.12 ms with the older cue,
260.21 ms with the fresh one and 18.99 ms by repetition.
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
also mentions 54 → 56 for a different endpoint.

## What survived the audit

Replay [#5](latest-gap.md) on May 20 and 23, 2018. At the second click of another annotated
voice A, predict the first gap of the next marked wearer B call starting
within five seconds. Last repeats B's previous opening. Own averages
B's last two. Context averages those two with the preceding non-focal
gap. Update substitutes A's current gap. Earlier non-focal calls can
come from different animals. Shared activity and B's own rhythm could
explain a match.

Mean absolute errors in milliseconds, smaller is better. Average each
date first. Use the same forecast slots with no substitutions.

| Selection | Returns | Last | Own | Context | Update |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original May replay | 61 | 19.49 | 27.74 | 37.17 | 44.62 |
| Drop the overlap alone | 60 | 19.62 | 23.13 | 34.35 | 41.81 |
| Screened May 20 | 36 | 29.50 | 29.20 | 42.84 | 47.16 |
| Screened May 23 | 23 | 10.54 | 17.80 | 25.14 | 36.71 |
| **Screened, both dates** | **59** | **20.02** | **23.50** | **33.99** | **41.94** |
| Remeasure all five gaps from peaks | 59 | 19.92 | 23.42 | 33.99 | 41.96 |
| Distinct pulse shapes | 6 | 11.11 | 12.50 | 58.09 | 64.52 |

Of 758 calls with 4,421 marks, none had a count, order, range or
repeated sample error. Eight sheets lacked roles (243 calls) and
[W03](../../discoveries/paired-starts.md) disputes sheet 27 (84).
The rest had 248 wearer and 183 other calls. Of the latter, 65 lacked
usable history, B had already started in 15, and 25 already had a
forecast pending. Of 78 issued, 17 lacked a marked return in time.
No inference of silence. Fourteen recordings contributed scores.
Both dates were previously used. No fitting or new holdout.

- The 61 cases use 218 distinct openings. We located **434/436** first
  or second marks, against 73 and 92 at −50 and +50 ms. No opening
  peak was shared with another mark on its clip. The overlap above
  concerns later clicks. Two first marks failed the local power check,
  row 54 above and `sw140a_Coda_16` row 8. The latter cue helped against
  Context (37.83 vs 69.27 ms). The timing screen alone removes both
  cases. A weak mark need not be wrong.
- Update beat Last on 19/59 and Context on 27/59. In
  `sw143a_Coda_7`, cue 23 → return 24 cost 148.05 ms vs Last's
  3.97. In `sw140a_Coda_2`, 27 → 28 helped (7.93 vs 13.18).
  Omitting one recording leaves a loss against Context of 2.67–9.55 ms,
  including 6.62 without the largest (16 cases, sheet 25). Within
  recordings, 53 cues could move under cyclic shifts. The mean
  loss was 8.72 ms, add-one upper tail .350 for the observed gain
  (999 draws, seed 42). These shifts preserve local order but disrupt
  immediate history too. Two dates cannot establish population uncertainty.
- Only **4 on May 20 and 2 on May 23** pass the [#108](early-entry.md) shape test, all
  with over 100 ms lead. None beat Last. The minimum was 20 over both
  dates. This is **inconclusive for distinct animals**. The same test
  also separates two nominal B calls once in 59 tries (rows 18 and 19
  in `sw140b_Coda_13`). These retrospective checks use the return itself.
  They cannot verify direct paths, earlier motion, hearing or intent.

## How many mistakes could change the verdict?

After scoring, give Update its best chance. Choose any three of the 213
worksheet rows using all errors. Remove every forecast touching a discarded
row. The smallest possible losses against Context after one, two and
three deletions are **5.17, 2.07 and 0.63 ms**. The best three are
sheet 25 row 71 and May 23 sheet 7 rows 24 and 55 (six forecasts lost).
Optimizing separately against Last still leaves **10.34 ms** more error.
Even allowing arbitrary forecast exclusions, at least 16 are needed
to beat Last. For each possible retained count per date keep the most
favorable cases. Dropping 15 still loses 0.72 ms, dropping 16 can save
0.25 ms. These are bounds on exclusions only. Systematic mislabeling
or rebuilding the sequence could have different effects.

Two further checks follow [#3](https://github.com/DenisSergeevitch/whales2human/pull/3)
and [#48](https://github.com/DenisSergeevitch/whales2human/pull/48).

- Three possible cross-tag duplicates met the 2 ms gap test. Each
  counterpart was already outside the forecast inventory. Using only
  140a or only 140b for May 20, retaining May 23, gives losses of
  6.69 and 8.31 ms against Context.
- Within ±2 ms of 137/436 marks the audio reaches a digital limit,
  versus 1 and 0 at the shifted times. No consecutive samples sat at
  the same limit. Clipping is unproven. Among the 59 forecasts, limits
  occur in 48 histories, one current A and 41 returning Bs (52 in all).
  Dropping these and potential cross-tag matches leaves seven cases
  on May 20 only (46.89 vs 43.95 ms). Two pass the shape test, as does
  one same-role comparison. This cannot settle source assignment.

Codex designed and ran the audit. A separate calculation searched between
successive B starts, used decimal times, direct-form filtering and
convolution, and agreed on all 61 cases, 436 peak decisions, losses and
rotations. FFmpeg decoding reproduced the raw checks. Exhaustive row
deletions and a separate dynamic program on the printed errors reproduced
the bounds to four decimals. These are calculation checks on the same
recordings. Next use new synchronized tags with blind source labels
and sufficient recording headroom to resolve the overlapping arrivals.
