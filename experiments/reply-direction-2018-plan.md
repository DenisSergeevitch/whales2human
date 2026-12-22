# Plan · Does the reply gap replicate on 2018 tags?

Frozen before any reply timing was computed on these worksheets. Owner: @siriusfreak. Agent: Claude Opus 5.5. Replication of [T-124](../theories/current/reply-gap.md) on encounters outside [S19A](../SOURCES.md#s19a-retagged-deployment). Stacked on #124.

## Why these data

The [S04](../SOURCES.md#s04-may-recordings) annotation worksheets (Gubnitsky, Mevorach, Gero, Gruber & Diamant 2025) cover tag recordings from 20 and 23 May 2018: sw140a, sw140b and sw143a. Each row is one coda, with `Focal` (1 = the tag's wearer), a per-coda `IPI [ms]` and click arrival times. S19A covers 2014–2016, so these are **different encounters**, annotated by a different team.

## Already seen

- These worksheets were used by W01, W03, #10, #11, #22, #48, #62 and others for timing and ending rules.
- I printed the first 40 rows of `sw140b_Coda_27.xls` while checking its layout, and searched that sheet for pair lags (#77).
- No reply rate by direction relative to the tag has been computed on these sheets.

## Method (frozen; identical to #124 except where stated)

- **Inputs.** The 27 worksheets listed in [README](README.md#other-recordings), checked against [inputs.sha256](inputs.sha256). The overlapping views `sw140b` numbers 19, 21 and 26 are excluded, as in the launch rules.
- **Reading.** First worksheet of each file. A coda's start is its first arrival time and its end its last; duration = end − start. Each worksheet is one recording on its own clock. Rows with fewer than 2 arrival times are dropped.
- **Speakers.**
  - **W:** `Focal == 1`, with `IPI [ms]` within 0.10 ms of the median focal IPI of that deployment (sw140a, sw140b or sw143a). Focal rows failing this check are dropped. With fewer than 10 focal rows, all of them are kept unchecked.
  - **O:** `Focal == 0`.
- **Pairs, bouts and null.** As in #124: adjacent W/O pairs within 10 s, classified as overlap, turn (0–2 s) or wait. Bouts split at start-to-start gaps over 30 s. Within-bout, within-speaker interval permutation, 1,000 draws, `random.Random(0)`.
- **Uncertainty.** There are only two dates, so the bootstrap resamples **recordings** (worksheets), 2,000 times, `random.Random(1)`. Recordings from one tag share an encounter, so this interval is optimistic; per-deployment results are reported.

## Decision

- **Replicates T-124:** both turn ratios O/E < 0.8, with both recording-bootstrap intervals entirely below 1.
- **Fails to replicate:** the W interval includes 1 or lies above it. In that case the wearer's own replies are not depleted on these tags.
- **Inconclusive:** anything else, or fewer than 30 pairs in either direction.

Also report:

- overlap ratios;
- results per deployment;
- the no-voice-check sensitivity;
- pair counts in fine gap bins (0–0.25, 0.25–0.5, 0.5–1, 1–2, 2–3 s), descriptively.
