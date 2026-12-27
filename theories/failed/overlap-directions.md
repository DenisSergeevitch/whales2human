# T-2924 · A three-direction coda overlap survives on just one of five Hawaiian encounters

**The strict screen leaves one three-path overlap on 19 July 2017. No triple remains at 2 ms separation or after excluding other species' detection windows.**

[The Hawaiian catalogue](../../experiments/hawaii-codas-card.md)
describes both incomplete coverage and strong selection by delay.
I used the five development fields with NOAA detection intervals.
Of 2,360 rows, 715 meet the score threshold, 646 also start during
sperm whale detections. All 646 start times differ within field.

At each onset count overlapping catalogue spans. Next ask how many
can be retained together with pairwise differences of at least 1 ms
in far-minus-near arrival delay, no shared mark within 2 ms and no
three matches at an almost fixed lag. This filters some echoes and
may discard real imitation. Results below are counts of **onsets**.

| Screen | Starts | Raw overlaps of 2 / 3 | Compatible 2 / 3 |
| --- | ---: | ---: | ---: |
| Score and sperm whale interval | 646 | 24 / 2 | 17 / 2 |
| Also remove six quality flags | 428 | 12 / 1 | 10 / 1 |
| Also exclude other species at start | 335 | 3 / 0 | 3 / 0 |

At 1 ms separation, the last vetoes reduce two-path onsets
from 20 to 17 in the broad set and **from 11 to 10 in the strict
set**. The strict pair removed is CSV lines **431 and 432** on
19 July. Rechecking the cumulative marks gives lags of 1,463.8,
1,463.9 and 1,462.4 ms for the third, fourth and sixth marks of
each train. The 1.5 ms spread triggers the copy screen. The
three-path onset on lines 429–431 is a separate, earlier event
and survives. Removing 19 July leaves just one strict pair in
232 starts. The planned two-field triple prediction fails and is
retired for this panel. The strongest residual cases for waveform review are CSV
lines 524–525 and 805–806 on 19 July and 1314–1315 on 18 September,
all with two paths even at 2 ms without other species marked at start.

**Both triples** are on 19 July, inside a NOAA rough-toothed dolphin
detection. This overlap in time does not identify the emitter.
Lines 420–422 include a loose row. The unflagged lines 429–431 have
delays 9.498, 10.714 and 3.951 ms. Their closest gap of 1.216 ms
explains why the triple disappears at 2 ms. The five fields do
not provide five independent confirmations of a three-whale event.

Overlapping spans need not contain simultaneous clicks. One direction
can hide several animals. Reflections may reach a receiver from a
different direction and pass both vetoes. A sole retained span never
establishes that only one whale was present. No occupancy or prevalence
estimate follows, particularly where unrecorded or unmarked species
could be calling.

### Post-score cross-check with another feature

After finding the line sets, we checked **all** three pairs without
other species marked at onset, plus the strict triple. Use @gulldan's
[spacing quality screens](../../experiments/who-clicks/codas-plan.md):
quality ≥1.2 and front/rear estimates within 0.1 ms, then a spacing
difference ≥0.1 ms for contrast. These are stored values from the
same array. We do not reproduce the full reference-choice task.

Only lines **805–806** pass both screens on both paths. Their arrival
delays differ by 9.483 ms. The reported pulse intervals are 4.096 and
3.912 ms, a difference of 0.184 ms. Line 806 lacks the upright flag
and has weak third-pulse support (0.062). Thus 19 July 2017 near
01:34:49 UTC is a candidate to examine, even with uncertain pulse
identity. The other two pairs lack at least one clear reading.

On the triple, lines 429 and 431 have spacings just 0.010 ms apart.
Both differ by over 0.2 ms from line 430. Three delay groups do not
provide three distinct spacing signatures here. Similar spacing need
not imply a shared source. No thresholds or original decisions changed.

## Scope and checks

An independent recount enumerated ordered triples of clicks for the copy screen and agreed on all three primary panels and the surviving line numbers. A post-score cross-check of those pairs points to lines 805–806 for audio review.

Inspect the three two-path windows on independent channels with track and reflection checks.

[S08](../../SOURCES.md#s08-hawaiian-array) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2924](https://github.com/DenisSergeevitch/whales2human/pull/2924). [Plan](../../experiments/overlap-directions/plan.md) · [Replay and credits](../../experiments/overlap-directions/README.md) · [All counts](../../experiments/overlap-directions/result.txt).
