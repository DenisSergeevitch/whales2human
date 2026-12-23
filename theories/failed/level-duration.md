# T-542 · Received level and the length of a coda

21 December 2026 · @weals-theater with OpenAI Codex · [PR #542](https://github.com/DenisSergeevitch/whales2human/pull/542)
· [Plan before scoring](../../experiments/level-duration-plan.md)
· [Replay](../../experiments/README.md#received-level-and-coda-duration)

**Retire this rule.** A coda is a short series of clicks. Once a
tagged whale began one, simply repeating the length of its last coda
beat a forecast that lengthened or shortened it in proportion to the
change in recorded level of the two preceding nonwearer codas.
The adjustment lost on both days. It improved 13 forecasts, hurt 35
and tied twice. Among the 35 losses, 26 moved in the wrong direction
and nine went too far in the right direction.

## What was predictable at the first click?

Use the first sheet of each of the 27 launch clips from
[Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../../SOURCES.md#s04-may-recordings).
Take the original local Focal flags as given. The most recent start
before the wearer had to be a nonwearer within 8 seconds. Use the
last two nonwearer codas and last wearer coda started in the preceding
30 seconds and finished at least half a second before this onset.
Select by onset before checking completion. Never reach past a bad
reading. The target spans the first to last mark of the new coda.
This conditions on a retrospectively identified start. It cannot
predict whether a whale will start, or whether it has already prepared
the call.

The signed forecast adds 0.10 times the log₂ ratio of newer to older
outside voltage, limited to ±2 before scaling, to the last wearer
log₂ duration. Doubling the level increases the predicted duration
by about 7%. All forecasts are fixed, with no training or choice
between dates. The earlier [opening test](https://github.com/DenisSergeevitch/whales2human/pull/151)
shares 36 of these 50 targets. Here the cue is a change across two
completed outside calls, with the role fixed in one direction.
See also [prior tempo](https://github.com/DenisSergeevitch/whales2human/pull/277)
and the [paired level](https://github.com/DenisSergeevitch/whales2human/pull/389),
[clarity](https://github.com/DenisSergeevitch/whales2human/pull/530)
and [pulse](https://github.com/DenisSergeevitch/whales2human/pull/534) checks.
This is exploratory reuse of the same recordings.

## Where it failed

Mean absolute error in log₂ seconds, lower is better. The median uses
up to three completed wearer calls. The duration control replaces
voltage with the duration of each outside call. Reverse and absolute
change the sign or take the magnitude of the voltage cue.

| Date in 2018 | Rise / fall / tie | Last | Signed | Median | Duration | Reverse | Absolute | Audio |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | 18 / 17 / 2 | .104091 | .175865 | .097086 | .126420 | .141502 | .143711 | .175043 |
| May 23 | 7 / 6 / 0 | .192877 | .212085 | .217044 | .196838 | .244535 | .223660 | .212609 |
| Equal date weight | 25 / 23 / 2 | .148484 | .193975 | .157065 | .161629 | .193019 | .183685 | .193826 |

The minimum of ten and both signs held each day. The signed forecast
had to beat every control on each date and after each file deletion.
Its gain over last was −.045491. Independently rotating the cue within
each file in time order while keeping outcomes and wearer histories
fixed gave at least this much gain in 393,204 of 702,000 assignments
(.56012, four ties within 1e−12, including identity). The planned
upper limit was .05. This is an alignment check. With two reused days
and shared calls it gives no population uncertainty estimate.

| Check | May 20 + May 23 | Equal-date gain over last |
| --- | --- | ---: |
| All three histories strictly disjoint | 18 + 8 | −.054799 |
| Remove largest file, sw140b 25 | 24 + 13 | −.038420 |
| Omit each contributing file in turn | 11 omissions | −.055713 to −.038420 |
| Add sw140b 19, 21, 26, alternate views only | 46 + 13 | −.045085 |
| Replace voltage by waveform range | 37 + 13 | −.045342 |
| Same replacement below 0.999 full scale | 37 + 10 | −.048585 |
| Additional check after plan, omit sw140b 27 and sw143a 8 | 27 + 11 | −.041205 |

The last omission addresses two different issues, [interleaved
marks](../../discoveries/paired-starts.md) and a [possibly joined
series](../../discoveries/fourth-click.md). It leaves .175289 versus
.216494. No refitting. The procedure still loses on both days.

Two worst signed errors, using original one-based sheet rows including
the header, show different mistakes.

- May 20, sw140b 25, row 13. By time the earlier rows are 8, 12, 11.
  Outside voltage quadrupled. A 1.238 s wearer history became a
  1.422 s forecast. The actual coda lasted 0.816 s. The two most
  recent histories overlapped. Error rose from .602266 to .802266.
- May 23, sw143a 3, row 19. Outside rows 16 and 18 suggested an
  increase from row 17's 0.346 s to 0.378 s. The outcome was 0.710 s.
  The direction helped but still left .909414 error. Row 18 was
  near full scale.

## Coverage and the waveform check

Of 758 rows with 4,421 marks, 243 rows in eight files lacked roles,
241 were nonwearer and 274 wearer. In order, 135 wearer rows lacked
an immediately preceding nonwearer, seven exceeded 8 s, 18 lacked
history, and 64 failed its timing or availability check. All 50
remaining outcomes were measurable, with 312 marks in seven files on
May 20 and four files on May 23. Among the 27 primary sheets no two
wearer credits on different tags that day matched in count and every
gap within 2 ms. In the three extra views one nonpositive reading in
sw140b 21 row 6 removes row 7. Multiple views do not add days.

**Credit correction after the first replay.** Checking all 30 sheets
together finds nine disputed wearer pairs across tags. None is a
target or the latest wearer in a scored history. One earlier median
input in an alternate view is disputed. For sw140b 21 row 19,
remove row 14 (matches sw140a 16 row 18) and retain rows 16 and 18.
The all-view median error changes from [.158500](https://github.com/weals-theater/whales2human/commit/605b52a3966ebc6e2b2a929aecf12f50c945a483)
to .158192. No primary prediction, signed forecast or audio result changes.

The 100 outside inputs use 79 distinct rows with 441 marks. Twenty-one
rows enter twice and 16 targets later serve as wearer history.
For each outside row average its click ranges from 241 samples centered
on the nearest 60 kHz sample. Compare the sign of its change with
the worksheet's Intensity [V]. Before scoring, an eight-summary
predictor check on 11 files informed this choice and was repeated on
all 30 pairs without changing the window. No target audio enters the
forecast. Around sw140b 25 rows 26 and 27 two marked clicks are only
101 samples apart. The strict disjoint check removes target 28.

The signs agree in 43 cases. Rises become drops at sw140a 16 rows
5 and 9, sw140b 27 row 73, sw143a 7 row 24 and sw143a 8 row 12.
Worksheet ties become rises at sw140a 3 row 5 and sw140b 12 row 28.
The full-scale guard drops sw143a 3 row 19 and sw143a 8 rows 10
and 12. The proxy cannot recover the precise spreadsheet calculation.

Codex implemented the forecast. Two separate implementations selected
cases again from the pinned originals. All 59 worksheet histories and
six losses per row matched within 1e−12. An integer-sample audio
recount matched all 50 primary histories and clipping flags, with
differences below 5.1e−10 for shifts and errors printed to nine places.

A changing level at a tag can come from range, orientation, echoes,
recorder behavior or different callers. Source level, arrival by a
direct path, identity and hearing remain unresolved. This failure
only retires the specified update. A more decisive test needs new
synchronized tags with independently localized callers, verified
direct arrivals and measured changes in range and orientation.
