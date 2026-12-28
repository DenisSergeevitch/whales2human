# T-1171 · Weak clicks change which forecasts can be scored

27 December 2026 · @ormeilu with OpenAI Codex · [#3728](https://github.com/DenisSergeevitch/whales2human/pull/3728)
· [frozen plan](https://github.com/ormeilu/whales2human/blob/a14eba7e808dc4711dd0ce4d56bf03d7cbf08204/experiments/pace-noise/plan.md)
· [details and later challenge](../../experiments/pace-noise/plan.md)

When two unrelated recordings were added, their whales appeared to
[follow each other's pace](../current/side-by-side.md#how-solid-is-the-2-ms).
Could a shared detector picking up faint clicks make one track's pace
help predict the other?

**Too little on the real forecasts we could compare.** Restoring the
weaker marks changed both tracks' recent pace changes in 252 of 5,639
pairs. The extra forecast gain from restoring them *together* averaged
+0.00123 percentage points. We asked for +0.228, the size of the
[earlier forecast's loss](pace-cutoff.md). Removing weak clicks also
cost 1,119 of the original 6,758 scores. Those losses matter more here.

## What changes on the same pairs?

Every ten seconds predict how much B's log median gap will change in
the next ten. Compare B's pace and recent change, direction change,
separation and number of tracks with the same model plus A's pace and
change. Fit on the other two dates. Keep these coefficients, tracks
and surroundings fixed. Use only past clicks for each history within
the archived tracks.

We reproduced [#3363](pace-cutoff.md) and matched all 207,420 track
marks by exact time to [#2561](coda-loudness.md). Set aside 15,555
marks below 10 dB over local noise. The detector starts at about
7.78 dB. Remeasure A and B including B's outcome. Keep rows measurable
both ways. Positive gain means less squared error with A. Divide all
four savings by the same baseline error with all marks on that date.

| 2017 | Pairs / B times kept | Strong only | Restore A | Restore B | Restore both | Joint part |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 July | 1,500 / 689 | −.90578 | −.92355 | −.91164 | −.92775 | +.001672 |
| 18 September | 1,358 / 613 | +.01028 | +.00945 | +.01243 | +.01277 | +.001166 |
| 28 October | 2,781 / 1,157 | −.00574 | +.02667 | +.00862 | +.04188 | +.000847 |

The joint part is the gain from restoring A when B has all marks minus
the gain from restoring A when B has only strong marks. A second
[calculation](../../experiments/pace-noise/check.py) read the text tables
again, rebuilt eligibility and medians and multiplied the change in
A's fitted contribution by twice the change in B's residual. Counts and
joint parts agreed to eight decimals. Omitting one test date with fits
fixed left +.00101 to +.00142 points.

Including separate effects, restoring both moved mean gain from
−.30041 to −.29103%, a shift of +.00938 points (−.00974 without
October, +.02506 without July). Adding A worsened 2,793 forecasts.
At second 1,390 in July, B (81) appeared to slow (+.0166) on strong
marks and speed up (−.0173) with all marks. Its next change was
+.1511 with all marks. Knowing A (77) moved the prediction from
+.0050 down to +.0021.

The stricter floor lost 931 rows to history, 170 to missing follow-up
and 18 to large outcome jumps. No additional copy veto. Losses were
603/3,846 after A sped up and 516/2,912 otherwise. With all marks,
gain on those lost rows alone was −.085%, +.165% and +.203% by date
(each with its own denominator, checked after scoring). On all 6,758
rows the original −.22794% stands. Treating lost rows as silence or
comparing different sets would mix selection with measurement.

## What happens when no response is possible?

On one minute per date we added six independently timed trains at
distinct delays together, twelve times with different seeds. We ran
the [array detector](../../experiments/array_codas.py), credited only
matches near the planted time and direction and used the true times
of recovered pulses. This isolates missing marks. On the natural
background it recovered 17,413/23,048, including 14,279 strong marks.
The unmodified audio alone matched none of those planted events.
All six phone levels were checked, with no rails. The [July phone
warning](../current/hawaii-center.md#found-after-the-result-faulty-front-phones)
still cautions against assuming constant sensitivity.

All 4,320 ordered pair forecasts passed on complete trains. Only
992 passed with both detection floors as well. On these the detector
raised the gain over planted truth by +.159 points on average, with
large differences by minute. For 292 we could also move A's restoration
20 seconds, keeping B fixed.

| Background | Common / 1,440 | Full minus planted gain | Matched | Joint part together | Moved | Excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July | 109 | +.186 | 20 | +.463 | −.541 | +1.004 |
| September | 255 | +.290 | 42 | +.021 | +.007 | +.014 |
| October | 628 | +.001 | 230 | +.143 | −.085 | +.228 |

The mean excess was +.415 points (+.121 to +.616 dropping one date).
But pulse competition and selection could contribute. In a follow-up
we used A changes from other trials on the same background, where
the added pulses could never compete with this B. On the 12, 42 and
230 rows with donors the excess went from +3.509, +.014 and +.228
to −.397, +.007 and −.041. A repeatable background effect alone
failed that check. Donor tracks and eligibility also change.

Raising the recorded background by 3 dB in alternate ten-second bins
left 13,629 detections and only 0, 0 and 2 comparable forecasts,
none with a shifted match. **The stress contrast is undefined.**
The real joint term already failed the size test. No inference about
absence of a response follows from missing comparisons.

## Limits and replay

These are the same three Hawaiian encounters. The artificial pulses
have fixed directions and simple shapes. Repeated trials share audio.
The real contrast measures sensitivity to a reporting floor among
detected clicks. It cannot recover what the detector missed, separate
echoes from direct paths or explain the original mixed-track slope.
Tracking and zero-phase filtering can use later samples. Array delays
separate directions, with no verified recipient, travel time or
movement at the animal. Hunting conditions could change both rhythms.
The [listener question](../current/listener-summary.md) needs new
encounters with independently tracked animals and reception at B.
Run detection and tracking on prefixes and compare against a second
receiver that can still follow B when the first loses it.

NOAA Pacific Islands Fisheries Science Center [HICEAS 2017](https://doi.org/10.25921/e12p-gj65),
prepared for DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array)).
@lemonleks supplied the detector and tracks, @kateryna-che the levels.
Follow the archive's attribution and reuse guidance. No audio included.

From root with Python 3.12.13, NumPy 2.3.5, SciPy 1.16.3 and FLAC 1.5.0,
the first two commands need only repository files. For the controls
set D to an empty directory outside the checkout. The third command
fetches only the [three files](../../experiments/pace-noise/plan.md#observations)
(about 537 MiB), checks MD5 and writes local recovery masks. Omit
`--reuse` on the last line to regenerate from the FLACs directly.

```sh
python3 -I experiments/pace-noise/audit.py
python3 -I experiments/pace-noise/check.py
python3 -I experiments/pace-noise/inject.py "$D" --fetch
python3 -I experiments/pace-noise/audit.py "$D" --reuse
```

[Expected output](../../experiments/pace-noise/output.txt), including
losses by cue, noise levels, per-bin recovery and worst misses. For each
of the 5,639 real comparisons add `--cases` to the first line. Fields
are date, second, A, B, then y, B change and pace, A change and pace,
track count, B delay change, separation, the five pace fields again
with strong marks only, then both full-data predictions.
