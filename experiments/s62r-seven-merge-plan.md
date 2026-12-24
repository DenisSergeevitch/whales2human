# Plan: are the S62R seven-click rows one coda or two merged calls?

Owner @aklto · Claude Opus 5.5 (Claude Code) · 22 December 2026 · track T03 / W04 audit · branch `s62r-seven-merge`

Written and committed before any audio measurement was made on any row. Only WAV headers (rate, channels, length) were read.

## Question

[#1058](https://github.com/DenisSergeevitch/whales2human/pull/1058) ([page](../theories/current/fourth-remote.md)) found that on the 33 S62R remote sheets, matched sharp W04 openings reached seven clicks 6 of 7 times against 0.00 expected. It named the leading rival: a 7-click row may be two calls merged into one. Its next step was this audio check. Stage 1 ("Hear": who made each call and where a call ends) is the stage this addresses. This plan asks:

1. **Primary.** Do the 9 sharp 7-click rows (CETI23-104:5, 104:6, 203b:18, 203b:31, 222:57, 223:35, 223:47, 223:52, 223:205) show a change of source at the junction implied by the merge rival?
2. **Secondary.** Same test on the 4 eligible mild 7-click rows; a mirror check for unannotated continuations after the matched mild peers and the two short sharp rows (203:43, 203:56); a rescore of the frozen W04 match with corrected outcomes; and a descriptive break rate on all kept 7-click rows against all kept 6-click rows.

This is about one row's source continuity. It says nothing about a listener.

## Data

- [S62R](../SOURCES.md#s62r-remote-codas): the 33 Haifa first-sheet XLS files and the 33 matching WAVs (mono 96 kHz PCM16 for CETI23; CETI22-027 is 2-channel and is averaged as in T-1056), all verified against [paired-opening.sha256](paired-opening.sha256). Data stay outside the repository.
- Row set: the kept rows of [`w04_remote.py`](w04_remote.py) `build()` (1,099 rows after duplicate removal), with its `opening()` and `peers_for()` used unchanged to name sharp, mild and matched-peer rows.
- Dates: 12 files dated in March 2023 via T-126; the rest inferred by file number ([fourth-remote.md](../theories/current/fourth-remote.md)). The 9 primary rows come from 4 recording keys (104, 203 with 203b, 222, 223), on 3 March, 10–13 March (inferred) and 13 March (222 and 223 inferred). They are not independent encounters: 222 and 223 are consecutive files, and the four 223 rows form two peer-sharing groups.

## Instrument (fixed)

The pulse-interval (IPI) instrument of T-1056 in [`remote_shortage.py`](remote_shortage.py), imported unchanged: 2–24 kHz band-pass, direct pulse = largest |sample| from −2 to +4 ms of the annotated click, envelope autocorrelation from −0.5 to +8 ms, IPI lag 1.8–5.0 ms, a click agrees if its own peak is within 0.05 ms of the set's IPI, a set is **reliable** if agreement ≥ 0.6. T-1056 reports a split-half precision of 0.0055 ms on these recordings and uses 0.10 ms as the separation between voices.

Per click: **level** = 20·log10 of the direct-pulse absolute peak of the band-passed signal (dB, arbitrary reference, same file).

## Break test for one row (n clicks, split after click k)

Segments A = clicks 1..k and B = clicks k+1..n.

- **IPI statistic** of any partition (S, S′) of the n clicks into sizes k and n−k: |IPI(S) − IPI(S′)| from `coda_ipi` on each subset. **IPI break at k** if both block segments are reliable, the block statistic is ≥ 0.10 ms, and the block partition is the *unique* maximum of the statistic over all C(n, k) partitions (for n = 7, k = 3 or 4: 35 partitions; chance of unique maximum under exchangeable clicks ≤ 1/35).
- **Level statistic**: |median level(S) − median level(S′)|. **Level break at k** if the block statistic is ≥ 6 dB and the block partition is the unique maximum over all partitions.
- **Two-source** if an IPI break or a level break occurs at k = 3 or k = 4. (The merge rival puts the junction at gap 3; k = 4 allows a 4 + 3 merge.)
- **Single-source** if not two-source, and at both k = 3 and k = 4 both block segments are reliable with |IPI(A) − IPI(B)| < 0.10 ms.
- **Unresolved** otherwise (no break, but IPI not measurable on some segment).

Under exchangeable clicks the false two-source rate per row is at most about 4/35 (two splits × two features), about 1 in 9 rows.

### Amendment 1 (22 December 2026, after a synthetic self-test, before any measurement on a real row)

The first scorer's self-test built a 7-click train from two synthetic sources (IPI 3.0 ms for clicks 1–3, 3.5 ms for 4–7). The block statistic was 0.50 ms but *not* the unique maximum: `coda_ipi` on a subset averages the autocorrelations, so its peak follows whichever source holds the majority of the subset, and mixed partitions such as {1,2,4} | {3,5,6,7} also give 3.0 | 3.5. Medians of levels tie in the same way. The ranking statistics therefore change to:

- **IPI ranking statistic**: |mean single-click IPI over S − mean over S′|, where the single-click IPI is `coda_ipi` on that one click. The block's ≥ 0.10 ms condition and its reliability still use `coda_ipi` on each block segment, unchanged.
- **Level statistic**: |mean level(S) − mean level(S′)|, for both the 6 dB condition and the ranking.

Everything else is unchanged. The failed version is kept in the commit history.

## Controls (run on the same files before reading the primary rows' verdicts; reported regardless)

- **Power (synthetic merges from real rows).** In each of the analysed files, pair two kept rows R1 and R2 that do not overlap in time, R1 with ≥ 3 clicks and R2 with ≥ 4, both with a reliable whole-row IPI. Build a 7-click list from R1 clicks 1–3 then R2 clicks 1–4 and apply the break test (timing plays no role in the test). *Different-voice pairs*: whole-row IPIs ≥ 0.10 ms apart. *Same-voice-like pairs*: within 0.02 ms. At most 200 pairs per class, drawn with seed 20261222. Report the two-source rate per class, and IPI and level parts separately.
- **Power gate.** If fewer than half of different-voice synthetic merges are two-source, the test lacks power to call a row single-source; then single-source rows are reported as unresolved for the verdict.

## Verdict on the primary question (thresholds from #1058's next step, chosen there after seeing these sheets)

- **≥ 5 of 9 sharp sevens two-source**: record that merged calls explain the S62R sharp sevens.
- **≥ 5 of 9 single-source**: the sharp sevens are mostly one source by this instrument. The merge rival is weakened, not excluded (a second whale with the same IPI within 0.10 ms and similar level would pass).
- Otherwise **unresolved**.

## Secondary analyses

1. **Mild sevens.** The same test on the 4 eligible mild 7-click rows (reported, no verdict).
2. **Mirror: unannotated continuations.** For each matched mild peer (8 rows) and 203:43 and 203:56, if the row's whole-row IPI is reliable (else abstain): window W = (last click + 20 ms, last click + min(1.0 s, 2 × longest gap of the row)]. Candidates are local maxima of the band-passed Hilbert envelope in W with peak ≥ 0.5 × the median direct-pulse peak of the row's clicks, at least 10 ms apart (keep the larger), at least 5 ms from every annotated click of every row in the file, with single-click IPI (`coda_ipi` on that time) within 0.10 ms of the row's IPI. The row reaches seven if n + candidates ≥ 7. **Decoy**: the same rule in a window of equal length ending 20 ms before the row's first click.
3. **Rescore.** Rerun `w04_remote.score` on the frozen matches with corrected outcomes: a two-source seven does not reach seven; a mirror-extended row does. Primary corrected version keeps unresolved rows as annotated; sensitivity counts every unresolved seven as not reaching seven.
4. **All rows (descriptive).** The break test on every kept 7-click row (k = 3, 4) and every kept 6-click row (k = 3 only, 20 partitions, unique-maximum chance 1/20). Report the two-source fraction per class, per recording key, and a recording-key bootstrap of the difference (2,000 draws, seed 20261222). No verdict.
5. **Short later gaps (reported only).** For each primary row with a later gap < 70 ms, the level change across that gap (an echo would be weaker and share the IPI).

## What would make the primary claim fail or be uninformative

- Sevens with breaks at ≥ 5 of 9: the W04 remote 6/7 is an annotation effect.
- The power gate failing: no single-source claim can be made.
- If the synthetic same-voice-like class shows ≥ 25% two-source, the test over-calls breaks and a two-source result is weak.

## Strongest rival named

A merge of two whales with nearly equal IPI and level, or a click plus its echo, would pass as single-source. Mono audio gives no direction cue. A single coda whose level drifts by ≥ 6 dB could be called two-source.

## Already examined before this plan

#1058's page, which lists the gaps of the sharp sevens and peers; T-1056's summary statistics for the instrument on these recordings (precision, counts, not per-row values); WAV headers. No audio sample was read for any row.

## Closest open PRs (searched titles and bodies for seven-click, merged, S62R, CETI23, remote, audio, W04)

- [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) (@vsem-azamat, draft): a blind audio recount of whether #28's W04 sevens are real seven-click codas. It found no public audio aligning with #28's hits (Watkins tapes). Different sample; same question. This plan uses S62R, where audio and sheets are released together, and an algorithmic rule instead of a human listener.
- [#28](https://github.com/DenisSergeevitch/whales2human/pull/28): W04 on other Caribbean data (7/19 vs 0.33). Not re-measured here.
- [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033): S62R loudness asymmetry and joining. Uses levels on S62R, not row boundaries.
- [#1143](https://github.com/DenisSergeevitch/whales2human/pull/1143) (draft): whether a late peak can be trusted as another click, on S04 May audio. Related to the mirror check, different recordings.
- [#220](https://github.com/DenisSergeevitch/whales2human/pull/220): CETI23-016 marker matching; a file not in these 33.
- T-1056 (#1056, merged) supplies the instrument; T-983 (#983) flagged short ending gaps on S62R 109, 205 and 225 for an audio pulse check, not done here.

## Split and independence

No fitting. All thresholds are fixed above (0.10 ms from T-1056; 6 dB and the unique-maximum rule set here before any measurement). Unit of report: row, with recording key, peer-sharing group and (inferred) date shown. Biological replication is not claimed: this is a re-measurement of the same recordings.
