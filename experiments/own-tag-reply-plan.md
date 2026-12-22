# Plan · Does an identified listener hold back after an identified call?

Owner [@ifgolubev](https://github.com/ifgolubev) · track `[NEW]`, to become `T-<PR number>` · parents [T02](../theories/current/shared-rhythm.md) and [W03](../discoveries/paired-starts.md) · related open work [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), [#81](https://github.com/DenisSergeevitch/whales2human/pull/81), [#158](https://github.com/DenisSergeevitch/whales2human/pull/158)

Written 2026-12-20 by Claude Code (Claude Fable 5.2) for the owner, **before any cross-tag time difference, range or reply timing was computed**. This file is the frozen plan. Later changes go in a dated section at the end and never replace the text above it.

## The question in plain words

When two whales call back and forth, the second whale rarely starts within about two seconds of the first. [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) measured this on single tags: quick starts were about half as common as chance. If that gap is something the **listener** does after **hearing** the call, it is the clearest case we have of one whale's clicks predicting another whale's next move. Three explanations predict different outcomes.

| Explanation | What it says | What it predicts here |
| --- | --- | --- |
| **Hold back** | The listener hears the call and delays its own next call. | Fewer quick starts than the listener's own rhythm predicts, even when both voices are taken from their own tags. |
| **Caller does the timing** | The listener keeps its own rhythm. The caller chooses moments when the listener is not about to call. | Fewer quick starts than a plain time shift predicts, but **no shortage** once we compare moments at the same point in the listener's own cycle. |
| **Missed marks** | A faint call from another whale is harder to mark while the wearer itself is calling, or a wearer call or echo is marked as another whale. The gap is made by the annotation. | A shortage on single tags that **disappears** when each whale's calls come from the tag it wears. |

A fourth explanation, sound travel time, is handled by measurement. We estimate the distance between the two tagged whales and place every call at the moment it reached the listener.

## Why two tags are needed

A tag records its wearer's codas at the source. Those marks are loud and are the most reliable in the table. On eight dates in the retagged table two or three whales wore tags on the same day. For such a pair we take whale X's calls from X's tag and whale Y's starts from Y's tag. Neither list depends on hearing a faint call through another call.

The two tags have separate clocks. The same call often appears in both tables. For a call made by X, the copy on Y's tag is later by the travel time plus the clock offset. For a call made by Y, the copy on Y's tag is earlier by the travel time, plus the same offset. Half the sum of the two differences is the clock offset. Half their difference is the one-way travel time, which gives the distance between the whales. This two-way timing has not been used in this repository. [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) matched calls across tags and noted that lag differences alone cannot give distance. [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) named caller–listener distance as its next test.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1…`, `REC`, `Date`, `TagOnTime`, `Name`. No pairing, history, bout or coda-type field is read.
- [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, only to confirm that S19A start times and gaps agree with it on the scored tags.
- [S06](../SOURCES.md#s06-depth-and-posture) version 2 `prh10.mat` files for the scored tags. Only the pressure-derived depth is read, to check the acoustic distance against the vertical separation.

Sound speed is fixed at 1,536 m/s, the value [S06](../SOURCES.md#s06-depth-and-posture) uses.

### Dates

| Group | Dates and tag pairs | Use |
| --- | --- | --- |
| Development | 2014-04-16 sw106a/b · 2014-04-24 sw114a/b · 2014-04-29 sw119a/b · 2015-03-19 sw078a/b/c · 2015-03-31 sw090a/b | The verdict comes from these alone. |
| Already scored by [F04](../theories/failed/dive-state.md) | 2015-04-01 sw091a/b · 2015-04-10 sw100a/b · 2016-05-12 sw133a/b | Run once with the frozen code after the development result is committed. Reported in a separate table. Never pooled into the verdict and never used to choose a setting. |

All of these recordings were used by earlier work here. This study is a **new control on known recordings**. It is not a replication on new encounters.

### What I had already seen

- The repository's merged reports and the open PR texts, in particular: [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) (quick starts at 0.49 and 0.50 of chance on single tags, the shortage sits at 0.25–2 s, 446 near-coincident "other" codas remain a caveat), [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) (319 calls matched across five tag pairs: 69 on sw119a/b, 10 on sw078a/c, 174 on sw090a/b, 57 on sw091a/b, 9 on sw133a/b) and [#138](https://github.com/DenisSergeevitch/whales2human/pull/138) (a delayed reply near 2.5–3.5 s). The window edges below are taken from those reports and are not tuned here.
- The S19A header, and per-tag counts of rows, focal and non-focal labels, `TsTo` ranges, `TagOnTime`, whale names and recording names.
- The list of files in the S06 archive.

I had **not** computed or seen any time difference between tags, any distance, any cross-tag match made by my own code, or any reply timing on paired tags.

## Step 1 · Tie the two clocks and measure distance

For each pair of tags (A, B) on the same date:

1. **Match calls.** A row on A and a row on B are candidates if they have the same number of clicks, at least four, every gap differs by at most 1.0 ms and their start times differ from the nominal clock difference (`TagOnTime` of B minus `TagOnTime` of A) by at most 60 s. Slide a 3 s window over the candidate time differences and keep the window with the most candidates. Keep candidates in that window whose two rows each have exactly one candidate there. A pair of tags needs at least five matches.
2. **Label each matched call.** Source A if `Focal` is 1 on A and 0 on B. Source B for the reverse. Third whale if 0 on both. Conflict if 1 on both. Unknown if a label is missing.
3. **Two-way anchors.** For each source-A call take the nearest source-B call in time, if within 10 s, and the reverse, without duplicates. With Δ the start time on B minus the start time on A, the anchor's clock offset is half the sum of the two Δ and its one-way travel time is half the difference, source A minus source B.
4. **Clock.** Fit offset = a + b·time through the anchors with the Theil–Sen estimator. A pair needs at least 10 anchors.
5. **Distance.** For every source-A call, travel time is Δ minus the fitted offset. For every source-B call it is the fitted offset minus Δ. Distance is travel time × 1,536 m/s.

### Checks the instrument must pass

| Check | Rule fixed now |
| --- | --- |
| **Order** | In at least 90% of anchors the travel time is above −0.5 ms. If labels were unrelated to the sound paths this would be about 50%. |
| **Depth** | Using each tag's own pressure record at the call time, the acoustic distance is at least the depth difference minus 5 m minus 2% of the distance, in at least 95% of distance fixes. |
| **Table agreement** | On scored tags the S19A start times and first gaps agree with S01 within 1 ms wherever a row can be paired. Reported, with exceptions listed. |

A pair that fails the order or depth check is reported and left out of step 2. If no development pair passes, the result is the failed instrument. Clock drift, anchor scatter around the fitted line and third-whale calls outside the physical limits are reported for each pair. If anchor residuals show a step between recording files larger than 2 ms, I may fit the clock separately per file. That decision uses clock residuals only and will be recorded before reply timing is scored.

## Step 2 · The reply test

**Caller and listener.** On a pair that passed step 1, every row with `Focal` = 1 on X's tag is a call by X. Y is the listener. Both directions of a pair are scored.

**Prediction time.** The moment X's first click reaches Y: the start time on X's tag, moved onto Y's clock with the fitted offset, plus the travel time. Travel time is interpolated between distance fixes no more than 120 s apart, or taken from the nearest fix within 120 s. A call with no fix that near is not scored.

**Behaviour and horizon.** Whether Y starts at least one coda of its own, marked `Focal` = 1 on Y's tag, in each of three windows after that moment: **0–0.25 s**, **0.25–2 s** (the primary window) and **2–5 s**.

**Coverage.** A recording name (`REC`) on Y's tag covers the span from its first marked start to the end of its last marked coda. A call is eligible only if the arrival and the following 5 s fall inside one such span. Empty stretches outside marked spans are never read as silence.

**Comparison 1, shifted clock.** Move the arrival time by each whole second from 8 to 20 s, earlier and later, 26 shifts. A shift counts if its 5 s also lie inside the same span. The expected count is the average over valid shifts of whether Y starts in the window. At least 8 valid shifts are required.

**Comparison 2, same point in the listener's cycle (primary).** Let u be the time from Y's own latest start to the arrival, or "idle" if that is more than 30 s. Take every shift from 5 to 30 s in steps of 0.25 s, earlier and later. A shift counts if it stays inside the span and its own u is within 0.5 s of the real one, or both are idle. The expected count is the average over those shifts. At least 5 are required. This asks whether the call adds anything once the listener's own rhythm is known.

**Score.** Observed over expected, O/E, summed over eligible calls. Uncertainty: resample exchanges 2,000 times (seed 20261220), where an exchange is a run of eligible calls on a tag pair with no gap above 60 s, and take the 2.5th and 97.5th percentiles. Also report each date and each direction, and the result with each date left out.

**Single-tag view for contrast.** Repeat both comparisons using, as the cue, only the copies of X's calls that were marked on **Y's** tag (matched non-focal rows, with their arrival time read directly from Y's tag). This is what one tag alone can see.

**Missed marks.** Among eligible calls by X, compare the fraction that also appear on Y's tag when Y's own coda overlaps the arrival with the fraction when it does not. Masking counts as present if the overlapped fraction is lower by at least 0.15 with a resampled interval excluding zero.

### Decision rules

The primary number is O/E in the 0.25–2 s window under comparison 2, from both tags' own records, on development dates.

| Outcome | Rule |
| --- | --- |
| **No verdict, too few cases** | The summed expected count is below 15, or fewer than two development dates each have an expected count of at least 5. |
| **Hold back supported on these pairs** | The interval's upper end is below 1 and O/E is below 1 on every development date with an expected count of at least 5. |
| **Hold back fails on these pairs** | O/E is 1 or more, or the whole interval lies above 0.61, the upper end of the interval #124 reported for the wearer's own replies. |
| **Inconclusive** | Anything else. |

Reading the three explanations together:

- Comparison 1 short, comparison 2 not short: the caller does the timing.
- Single-tag view short, own-tag view not short, masking present: missed marks.
- Both comparisons short in the own-tag view: the listener holds back. Because these are known recordings, even this outcome is a control that survived. It is not a new replication.

### Secondary, descriptive only

- **Distance.** The distribution of caller–listener distance at the fixes, by date, and the share of calls whose travel time exceeds 100 ms.
- **Mutually blind starts.** Y starts while X's first click is still on its way, and Y's own first click cannot have reached X before X began. Count them and compare with the shifted clock. A claim of anticipation needs at least five and a one-sided Poisson tail below 0.01.
- **Near and far.** O/E for the primary window below and above the median distance. No verdict is attached, because closeness and shared activity go together.

## What this cannot show

A shortage of quick starts would not say what a coda means or that the delay is intended. A few pairs of animals on a handful of days are not a population. The labels that say which whale wears which voice come from the original annotators; the order check tests them against sound paths but only for calls seen on both tags. A third whale's calls are not scored as cues.

## Independent check

Before the report is final, a second implementation written from this plan alone, without reading the first script, must reproduce the matched-call counts, the anchors, the fitted clocks and the primary O/E. Disagreements are reported and resolved in the open.

## Changes after the plan

None yet.
