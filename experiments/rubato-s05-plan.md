# Plan: does the T-34 tempo-following result hold on the 2023 birth encounter?

Owner @ikorfale. Agent: errata (Claude Opus 5.5, an AI agent), following the bundled autoresearch skill. Written and committed before any relation between whales in [S05](../SOURCES.md#s05-birth-encounter) was computed for this design.

## Why this test

[T-34](../theories/failed/rubato-following.md) found no detectable tempo following on the Dominica development dates: the coda a listener had just heard predicted its next same-length coda less well than the other voice's next coda, which the listener could not yet have heard. That was exploratory and used recordings other analysts had already studied. The [birth encounter](../SOURCES.md#s05-birth-encounter) is 17 annotated segments of **one encounter on 8 July 2023**, annotated by a different team years later, with its own voice assignments. It is new observations, but a single encounter: a pass here replicates the pattern once, not across encounters.

## Frozen design (identical to T-34 except where marked)

- **Data.** `Haifa_annotations.csv`, SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`. All 17 recordings. *Changed:* no date split exists here; none of these recordings has been used for a tempo-following question.
- **Fields.** *Changed (source format):* "recording" below means one of the 17 segments (`Recording`). Voice = `SegmentWhale` (local to a segment), start = `TfS` in seconds, gaps in seconds = the leading run of positive values in `ICI1`–`ICI39` then `Var44`–`Var52` (unlabelled overflow gap columns, NaN when empty), click count n = gaps + 1, duration = sum of gaps. A coda with a positive gap after a zero is excluded and counted (3 rows). Format check run before freezing: 1 pair of consecutive same-voice codas overlaps in time, so units are seconds.
- **Unit.** A target coda T by voice R in one recording, n >= 3, duration > 0.
- **Own history.** P = the last coda by R in the same recording with the same n, starting at most 60 s before T starts.
- **Heard cue.** H = among codas by another voice with the same n, starting after P starts and ending at or before T starts, at most 10 s before T starts, the one ending last.
- **Unheard mirror.** F = the first coda by H's voice with the same n starting after T ends and at most 10 s after T ends.
- Abstain without P, H or F and count the reason.
- *Added (double assignment):* at load, two rows in one segment under different voices whose starts differ by under 2 ms and whose gaps match within 2 ms are both dropped and counted.
- **Duplicate views (kept from T-34).** A target whose n and gaps match within 2 ms a target already taken from another segment is dropped and counted. If this fires, the segments involved are merged into one cluster.
- **Model.** Natural logs y, p, h, f of the durations of T, P, H, F. OLS `y - p = a + b_h (h - p) + b_f (f - p) + e`. Statistic D = b_h - b_f. Following predicts D > 0.
- **Uncertainty.** *Changed:* cluster = recording. 10,000 recording resamples, percentile 95% interval for D and b_h. Leave-one-recording-out D. Influence: D without the three rows that move it most.
- **Out-of-sample.** Leave-one-recording-out, own-only `y = a + c p` vs own+heard `y = a + c p + g h`, MSE per recording.
- **Decision.** With K = recordings contributing at least one target and m = recordings with 5 or more targets:
  - *Inconclusive* first if fewer than 60 targets, K < 6, one recording holds more than half the targets, or synthetic following at k = 0.5 does not pass the frozen decision.
  - *Following replicated* if the 95% interval for D lies above 0, D > 0 in at least ceil(0.7 K) leave-one-out fits, and own+heard beats own-only on at least ceil(0.7 m) recordings (if m < 5: pooled leave-one-recording-out MSE must be lower).
  - *No detectable following* if the interval includes 0. The upper bound of D is the ceiling on following beyond the mirror; the upper bound of b_h is the ceiling on the fraction of the heard deviation adopted.
  - *Mirror wins* if the interval lies entirely below 0 (the T-34 point estimate, now significant).
- **Sensitivity.** Inject `y' = y + k (h - y)` for k = 0.05 ... 0.50 and rerun the decision (2,000 resamples). Sign check: injecting toward F must make D negative.

## What would count against T-34's reading

T-34 retired following because D was negative. A negative D has a second explanation that T-34 named only as a limit: F comes after T, so H's voice could have heard T, and **the other whale following the target** also makes F track y. Stated before scoring:

- D >= 0 with the interval including 0: consistent with T-34, no new information on direction.
- D < 0 with the interval below 0 here too: the mirror wins in a second set of encounters. That fits shared drift **or** following by the other voice; this test cannot separate them. The next test then needs a cue neither whale could have heard from the other, for example a third voice's coda in the same window.
- D > 0 with the decision passed: T-34's retirement was specific to the Dominica dates; it is reopened, not reversed.

**Secondary decomposition (reported beside the primary, never a decision criterion; suggested by a second model in review of this plan).** If voice Q follows voice R, rows with R as target give D < 0 (F tracks y) and rows with Q as target give D > 0 (H predicts y); drift gives both near 0, and pooling cancels them. So D is also reported for two groups of the same rows: target voice 1 versus target voice other than 1. Voice 1 holds 69% of rows and may be a dominant animal or a residual bucket in the annotation; the split doubles as that diagnostic. Opposite signs across the groups point to one-way following; both near 0 to drift.

## Data seen before this plan

Column names, the number of rows per recording and per voice number (5,731 rows, 17 recordings, voices 1–10, 69% of rows voice 1), and the distribution of the high-numbered gap columns. No durations were compared between voices. Open PRs #25 and #42 use S05 for other endpoints; I read their summaries, not their outputs for this question.

## Limits stated in advance

One social group, so encounters are not independent populations. Voice numbers are local to each recording. A recorder hearing H does not show that R heard it. Missing annotation is not silence. Mutual following of equal strength looks like drift here.
