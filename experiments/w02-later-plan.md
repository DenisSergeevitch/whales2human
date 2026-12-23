# Plan: does the W02 five-click rule hold on the six later dialogue dates?

Owner @aklto · agent Claude Opus 5.5 (Claude Code) · written 2026-12-21, before any W02 event, opening tempo or 20-minute outcome on these dates was computed.

## Question

[W02](../discoveries/dive.md) found that the tagged caller's first eligible coda of an excursion predicted whether it stayed below 10 m for 20 minutes. A first-to-fifth-click span under 0.5 s went with a long stay on 19 of 20 trips. A slower span went with a long stay on only 2 of 25. The rule was chosen on the seven development dates (2014-04-16 to 2015-03-31) and has not been applied to the six later dialogue dates. [F04](../theories/failed/dive-state.md) used those six dates for a different outcome (coda type against dive state). This test applies the W02 rule unchanged to them. It is the **held** check of the CALLER stage in `assets/progress.json`.

Earlier swimming speed predicted the development trips just as well (43/45). The rival is that the whale's movement, not the coda, carries the information. This plan reports that rival but does not claim to settle it.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV (SHA-256 `1856c8bf…5da2`, the release pinned by `experiments/dive.py`), rows with `Whale` = 1, `nClicks` ≥ 5 and `REC` prefix equal to the tag.
- [S06](../SOURCES.md#s06-depth-and-posture) v2 prh pressure `p` and `fs` for every later-date tag with wearer rows: sw091a, sw091b, sw097a, sw100a, sw100b, sw115b, sw133a, sw133b and sw134a. Hashes as in `experiments/inputs.sha256` or the Mendeley API listing (097a, 115b and 134a are new here).
- [S19A](../SOURCES.md#s19a-retagged-deployment) only to read each tag's recording date (`Date`) by matching `REC`, `TsTo` and `nClicks`.

## Rule (copied from W02 and `experiments/dive.py`)

1. **Depth.** The pressure series is smoothed with a trailing median over the last 0.5 s (five samples at 10 Hz; `round(0.5·fs)` samples otherwise). The first sample is replaced by the second, as in `dive.py`.
2. **Visit.** A visit to the shallow band starts at the first of 5 s of consecutive samples at ≤ 10 m.
3. **Eligible call.** The call is a wearer row with at least 5 clicks, with the four first gaps finite. At the fifth click (`TsTo` + sum of the first four gaps), the smoothed depth must be > 10 m. The record must also extend 1,205 s past the fifth click, inside the attachment window (below). Exclusions:
   - **duplicate:** a wearer row matched on another tag of the same date (same `nClicks`, first four gaps within 3 ms, time within ±2 s of that pair's clock offset; offset from the modal 2 s bin of all such matches, at least 5 matches). Both copies are excluded.
   - **conflicting click times:** a wearer row that overlaps another wearer row on the same tag (its start lies before the other row's last click).
4. **Excursion.** Calls belong to the same excursion if no visit starts between them. Take the first eligible call of each excursion. A call in an excursion whose first eligible call is excluded is not substituted.
5. **Forecast.** *Fast* means the first-to-fifth-click span (the first four gaps) is < 0.5 s. Predict *away* (no visit starting within 1,200 s of the fifth click) after fast, and *back* after slower.
6. **Movement rival.** *Descending* means the smoothed depth rose by at least 0.9 m/s between 6 s and 1 s before the first click. Predict away if descending.

**Attachment window.** W02 cut its development tags 30 s before a suspected release. The later tags have no flag. Fixed now: the attachment window ends 60 s after the last sample deeper than 10 m. An outcome window that reaches past it is excluded for coverage. Sensitivity: exclude events whose 1,205 s window ends within the last 30 min of the window.

## Scores and decision (fixed now)

- Count events, fast and slower, and away after each. Score the number of correct sound forecasts. Compare it with the exact within-tag exchange distribution, computed as in `dive.py`. Also report movement-forecast accuracy, disagreements and a per-date table.
- **Insufficient** if there are fewer than 10 events, fewer than 3 fast or 3 slower, or fewer than 3 dates.
- **Held** if all three conditions hold:
  1. the away share after fast minus the away share after slower is ≥ 0.50;
  2. at least 80 % of sound forecasts are correct;
  3. Fisher's exact test (one-sided, fast → away) gives p ≤ 0.05.
- **Failed** if the difference is < 0.25, or if Fisher p > 0.20.
- Otherwise **weakened**.
- The within-tag exchange p is reported but does not decide, because tags with only one tempo give it no power.
- **Rival (reported, not decisive).** Among events that are *not* descending at the call, report away after fast against after slower. If fast still predicts away there, the movement explanation is weakened. If no such fast events exist, the rival cannot be addressed.

## Amendments before scoring the later dates (fixed on development tags only)

The scorer was first run with `--dev` on the twelve development tags, using W02's release flags. Its selections were compared with `experiments/dive-events.csv`. No later-date event, tempo or outcome had been computed. Three implementation details were changed so that the code reproduces the published manifest:

1. **Substitution.** If the first eligible call of an excursion is excluded, the next eligible call is taken. This reverses step 4 above. The manifest does this, for example at rows 1309, 2303 and 2398.
2. **Conflicting click times.** A wearer row is excluded if any of its clicks lies within 1 ms of a click of *any* other annotated row on the same tag. Examples are rows 1306 (its first click is 1305's second), 2300 (it shares a start with 2301) and 2392. Overlap with another wearer row alone was not the manifest's rule, and excluding every overlap with any voice removed 14 manifest rows.
3. **Dates.** Some S19A `Date` values spell the month in Hebrew. These are mapped to month numbers.

With these, the development run selects 45 events: 44 of the 45 manifest rows with identical decisions, and row 1550 instead of 1553 (same excursion at the start of sw085a, both slow and back). It reproduces every W02 count: fast 19/20 away, slower 2/25, sound 42/45, movement 43/45. No threshold, horizon or decision rule was changed.

## Addendum A1 (written after the later-date verdict HELD, before any sw103a trip was computed)

sw103a (2016) is in S19A but not in the S01 dialogue CSV, so the main run could not see it. It has an S06 v2 prh file (`sw16_103aprh10.mat`, SHA-256 `5a6a8e10…171d`, matching the API listing). [T-37](../theories/current/entry-motion.md) used it for two-second motion, not for this outcome.

- Apply the same rule and code to sw103a, reading S19A rows (`Tag` = sw103a; `Focal` = 1 as the wearer; `TsTo`, `nClicks`, `ICI1–ICI40`). Row numbers are S19A CSV lines.
- Report its trips. Recompute the frozen verdict on the later dates plus sw103a.
- If the pooled verdict differs from HELD, report the pooled verdict as the updated result and change the progress bar accordingly. If it is still HELD, nothing changes.

## What has been seen already

- In two earlier local studies (`companion-own-state`, `partner-departure-calls`) I examined 091a/b, 100a/b and 133a/b. I looked at coda regularity by descent state and at coda counts around deep-dive onsets, using depth and focal flags. Most annotated wearer codas fell 30–300 s after the whale's own dive onset. I did not compute opening span against time to return on any later date.
- F04 used these dates for coda type against dive state. Its counts are public. [#207](https://github.com/DenisSergeevitch/whales2human/pull/207) included sw133a in a motion translator, with a different outcome.
- The 0.5 s cutoff, 10 m band, 20-minute horizon and 0.9 m/s movement threshold come from the development dates. None is changed here.

## Closest open PRs (searched for: W02, long dive, 20 min, stays deep, fast opening, five clicks, dive state, later dates)

- [#802](https://github.com/DenisSergeevitch/whales2human/pull/802) (@zom-2018, draft): an equal-date sensitivity of the W02 sound forecast on the same 45 development trips. No new dates.
- [#599](https://github.com/DenisSergeevitch/whales2human/pull/599) (@TeaOwl): after fast clicks, approaching the caller's earlier vertical speed did no better than shuffled labels. That is a listener test.
- [#539](https://github.com/DenisSergeevitch/whales2human/pull/539) and [#541](https://github.com/DenisSergeevitch/whales2human/pull/541): companions' regular codas during the wearer's descent. This is not the W02 outcome.
- None applies the W02 rule to the later dates.
