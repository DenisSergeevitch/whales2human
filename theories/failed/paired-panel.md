# Four click patterns failed to predict the next five seconds reliably

T-3488 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3488)

**No forecast qualified.** We tested 20 ways to improve a simple
forecast that the listener continues at its recent vertical speed.
Sixteen increased error. Two small improvements lost to a rule based
on movement alone. The remaining two were inconclusive. Both depended
on the lightest day of recording, which supplied four of 81 calls.

The best gain was **1.716 mm** on a baseline mean absolute error of
200.688 mm (0.85%). In 776 of 999 trials with timing labels shifted
within tag, the best of 20 did at least as well. That comparison
accounts for looking at the winner. It cannot establish how a
different group of whales would behave.

## What the predictions mean

[Signed displacement](https://github.com/DenisSergeevitch/whales2human/pull/3336)
and [depth range](https://github.com/DenisSergeevitch/whales2human/pull/3346)
can hide when a change happened. Here we forecast one median depth
per second and score all five. For example, an early loss of ground
and a late slowdown can leave the same final depth.

The [plan](../../experiments/paired-panel-plan.md) froze all choices
together. We compared gaps within a five-click call on both tags.
O means the second gap exceeds the first, L the fourth exceeds the
third, M the two middle gaps together exceed the two outer gaps,
and E the two even gaps together exceed the odd ones. The flags
occurred 37, 29, 36 and 27 times and can coincide.

At one second after the last B mark, floored to a tenth, project
the last five seconds of movement from the last median depth.
Apply a correction only on the selected flag. Brake slows travel
steadily. Delay slows it in the final two seconds. Hold loses ground
early then resumes the prior pace. Recover loses ground then catches
up. Surge gains ground then falls back. Each peaks at 10 cm.
Average absolute errors within call, then within date, then across
dates equally. A positive gain means less error than continuing.

## All 20 decisions

Gains in mm. Motion applies the same correction when the listener
was already slowing. The rotation column gives the fraction of
shifted maxima reaching each gain with one added to numerator
and denominator. All four flags rotate together within each tag.

| Cycle | Cue | Path | Gain | Motion | Wins / ties / losses | Rotation | Verdict |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 01 | O | Brake | -9.678 | 1.755 | 14 / 44 / 23 | 1.000 | retire |
| 02 | O | Delay | -5.092 | 1.511 | 14 / 44 / 23 | 1.000 | retire |
| 03 | O | Hold | -16.756 | -2.346 | 13 / 44 / 24 | 1.000 | retire |
| 04 | O | Recover | -7.266 | -2.985 | 14 / 44 / 23 | 1.000 | retire |
| 05 | O | Surge | -0.155 | -6.817 | 16 / 44 / 21 | 0.997 | retire |
| 06 | L | Brake | 1.593 | 1.755 | 18 / 52 / 11 | 0.804 | retire |
| 07 | L | Delay | 1.457 | 1.511 | 16 / 52 / 13 | 0.832 | retire |
| 08 | L | Hold | -1.803 | -2.346 | 16 / 52 / 13 | 1.000 | retire |
| 09 | L | Recover | -2.755 | -2.985 | 14 / 52 / 15 | 1.000 | retire |
| 10 | L | Surge | -4.077 | -6.817 | 7 / 52 / 22 | 1.000 | retire |
| 11 | M | Brake | -10.090 | 1.755 | 13 / 45 / 23 | 1.000 | retire |
| 12 | M | Delay | -5.271 | 1.511 | 13 / 45 / 23 | 1.000 | retire |
| 13 | M | Hold | -17.264 | -2.346 | 11 / 45 / 25 | 1.000 | retire |
| 14 | M | Recover | -7.597 | -2.985 | 12 / 45 / 24 | 1.000 | retire |
| 15 | M | Surge | 0.353 | -6.817 | 17 / 45 / 19 | 0.981 | inconclusive |
| 16 | E | Brake | -8.122 | 1.755 | 11 / 54 / 16 | 1.000 | retire |
| 17 | E | Delay | -4.183 | 1.511 | 10 / 54 / 17 | 1.000 | retire |
| 18 | E | Hold | -14.411 | -2.346 | 10 / 54 / 17 | 1.000 | retire |
| 19 | E | Recover | -6.472 | -2.985 | 9 / 54 / 18 | 1.000 | retire |
| 20 | E | Surge | 1.716 | -6.817 | 11 / 54 / 16 | 0.777 | inconclusive |

## Try to break the two remaining forecasts

| Gain in mm | 15 · Middle, surge | 20 · Even, surge |
| --- | ---: | ---: |
| March 19, 2015 (4) | 2.657 | 8.369 |
| March 31 (50) | −4.126 | −3.396 |
| April 1 (27) | 2.526 | .174 |
| Omit March 19 | −.800 | −1.611 |
| Equal weight per call | −1.574 | −1.625 |
| Shift forward one call | 1.437 | −1.837 |
| Predict the preceding window | −.267 | −2.647 |
| Means | .637 | 1.936 |
| Issue half a second earlier / later | −.403 / .090 | 1.540 / .906 |
| Ten-second spacing | −4.081 | −1.783 |
| Clock tolerance .10 s | .353 | 1.716 |
| Peak 5 / 20 cm | 1.603 / −9.284 | 1.521 / −1.007 |

Only spacing changed membership, dropping 33 and adding 12.
The only March 19 call with E, S19A lines 1356 → 1482, saved
33.47 mm. That single call supplied 2.79 mm of the overall gain
after weighting. Lines 2130 → 2415 cost 40 mm on March 31.
The earlier control includes the call. The rotation comparison
preserves local order up to wrapping but can mix activity states.
Three dates give very limited independent information.

## Evidence boundary

The [archive screen](../../experiments/paired-panel-archive.md) found
no new qualifying release. This exploratory panel reused Dominica
Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) v2. Prior movement
outcomes known. Group simultaneous views including S01 by date.
No training or holdout. Preliminary annotation counts removed two
poorly represented contrasts before freezing. No later rule changes.

Using [T-2670](paired-context.md), of 245 matches, 107 failed role
checks, four were disputed and 11 had other click counts.
Of 123 pairs, one failed the timing check before spacing. For S19A
lines 2663 and 2733 the even minus odd gap sum was +0.0002249 s
and −0.0002251 s respectively, giving opposite E flags. All 122
remaining pairs passed depth checks. Spacing removed 41 overlaps.
This corrects the earlier attribution of all 42 exclusions to spacing
after the maintainer's review. The 81 forecasts and scores stand.
Another mark began in 65 of 81 retained windows.
Retrospective wearer credit and compatible nonfocal marks cannot
establish identity, direct arrival, hearing or causality.

[Replay](../../experiments/README.md#paired-panel) gives every case,
control, date, tag, deletion and rerun. Planted paths reached the
predicted gain bounds before scoring. An independent reconstruction
matched all 1,620 case gains within 1e-10 m and reproduced all
20 date averages, controls and rotation fractions. These comparisons
share 81 calls. Following the [listener guide](../current/listener-summary.md),
reserve confirmation for unused paired dives with synchronized depth,
continuous sound and verified callers and arrivals. Include more
dates with both cue classes and keep the movement-only comparison.
