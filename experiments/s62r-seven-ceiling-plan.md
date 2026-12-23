# Are the S62R rows cut at a seven-click ceiling?

22 December 2026 · owner @aklto · agent Claude Opus 5.5 (Claude Code) · **plan, written before any audio was measured for this question** · exploratory on these recordings (see "What was already seen")

Track: [T03 · Where a call ends](../theories/current/endings.md), Stage 1 (Hear). Related: [#1058](https://github.com/DenisSergeevitch/whales2human/pull/1058) (W04 on the S62R sheets, its sharp sevens), [#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178) ([are the sevens merged calls?](../theories/current/remote-sevens.md)), [T-1056](../theories/current/remote-shortage.md) (the IPI instrument).

## Why ask

The 33 Haifa sheets of [S62R](../SOURCES.md#s62r-remote-codas) hold 1,184 rows. By click count: 3: 2, 4: 164, 5: 730, 6: 120, **7: 162, 8: 0**, 9: 5, 10: 1. Twenty-three of the 33 sheets are exactly seven columns wide, seven are narrower and three (CETI23-203, 203b, 224) hold the six longer rows. In the Dominica tables of [S01](../SOURCES.md#s01-dominica-dialogues) eight-click codas are common next to sevens: `DominicaCodas.csv` has 405 sevens and 275 eights (ratio 0.68), and `sperm-whale-dialogues.csv` 88 and 91. At the catalogue ratio S62R would hold about 110 eights. It holds none.

If the annotation stops at seven clicks, a seven-click row can be the first seven clicks of a longer coda. Then the "end" of a seven is an annotation artefact, and every length-based test on S62R is affected: W04's sharp sevens in #1058, the merge question of #1178 (a truncated long coda is a third reading next to "one seven" and "two merged calls") and any ending test. This is a question about where a call ends in the annotation (Stage 1). It says nothing about a listener.

## Hypothesis and direction

**H1 (ceiling truncates trains).** After the last annotated click of a 7-click row, the WAV holds an unannotated click from the same source (same pulse interval, similar level) within the coda's continuation window **more often** than after the last click of a 6-click row. Expected direction: 7 > 6 (and 7 > 5).

**Rivals.** (a) The deficit is biological or a property of these encounters: no continuation, 7 ≈ 6. (b) The pipeline drops whole long codas rather than cutting them: also 7 ≈ 6, because nothing is left to continue. The audio test can separate H1 from (a)+(b) together, not (a) from (b). (c) The strongest confound for a positive result: sevens come from busier recordings (CETI23-222/223 hold 79 of 162), where other whales and echoes put more same-IPI peaks after any row. Controlled by the before-start decoy, by the 6-click comparison inside the same recordings and by encounter-group resampling. (d) Echoes or reverberation of the last click carry its IPI. They follow every row's last click, so they enter the 6-click baseline too; the level rule (≥ −6 dB of the row's median click) removes weak ones.

## Rows and units

- Rows: the kept rows of [`w04_remote.py`](w04_remote.py) `build()` (expected 1,099 after its duplicate-view and order rules), unchanged. Classes by annotated click count n = 4, 5, 6, 7; the six rows with 9–10 clicks are listed descriptively.
- Eligible: whole-row IPI reliable by the T-1056 rule (`remote_shortage.coda`: ≥ 4 clicks, ≥ 60% of clicks within 0.05 ms) and both search windows inside the file.
- Unit of analysis: the row. Rows of one recording share whales, so uncertainty uses **encounter groups**: T-1056's `merged()` grouping of recording keys (numbers at most 5 apart, chained). Report counts per group and a leave-one-group-out range.

## Instrument (fixed now, reused from #1178 without change of constants)

Mono band-passed signal (`remote_shortage.prep`, 2–24 kHz). For a row with clicks t1..tn, last gap set G:

- **After window** (t_n + 20 ms, t_n + L], L = min(1.0 s, 2 × max(G)). This is #1178's mirror window, chosen there before this question.
- **Candidates**: local maxima of the Hilbert envelope in the window; peak |y| within ±1 ms at least 0.5 × the median |y| at the row's direct pulses (−6 dB); greedy 10 ms non-maximum suppression; drop any within 5 ms of **any** annotated click in that sheet (all raw rows). A candidate **matches** if its single-click IPI (`remote_shortage.coda_ipi`) is within 0.10 ms of the row's IPI (T-1056's voice separation).
- **Continued** = at least one match in the after window. **Decoy** = the same search in (t1 − 20 ms − L, t1 − 20 ms].

This is the function `mirror()` of `s62r_seven_merge.py`, imported, applied to all eligible rows.

## Recall control (gate, run in the same pass)

For every eligible 5-, 6- and 7-click row, hide its last click: rebuild the row from clicks 1..n−1 (IPI recomputed and required reliable; L from its gaps), drop the hidden click from the exclusion list, run the after search, and count the hidden click **recovered** if a matching candidate lies within 5 ms of it. Recall must be **≥ 0.50** on hidden 7th clicks and on hidden 6th clicks. Otherwise the verdict is **NO VERDICT (instrument)**, whatever the rates show. Hidden clicks were annotated, so they are louder and more regular than a typical missed click; recall is an upper bound for unannotated continuations.

## Primary comparison and verdict

Rates r_n = continued / eligible, decoy rates d_n. Primary: **D = r7 − r6**. Secondary: DiD = (r7 − d7) − (r6 − d6), and r7 − r5. Uncertainty: 10,000 bootstrap draws over encounter groups (seed 20261222), percentile 95% interval; leave-one-group-out range.

Why 15 points. If the S62R sevens were the catalogue's mix, sevens plus longer codas cut at seven, about 58% of them ((275+196+96)/(405+275+196+96)) would continue. With recall near 0.5 that predicts D near +0.29 over a baseline. A 15-point threshold is half of that and leaves room for fewer long codas in these encounters.

- **TRUNCATION SUPPORTED**: gate passes; D ≥ 0.15 with bootstrap lower bound > 0; DiD > 0; and among encounter groups with ≥ 3 eligible sevens and ≥ 3 eligible sixes, D > 0 in at least two thirds.
- **NOT SUPPORTED**: gate passes and the bootstrap upper bound of D < 0.15. Recorded as: cut trains do not explain the missing eights; rivals (a) or (b) remain.
- Otherwise **INCONCLUSIVE**.

Planned sensitivities (do not change the verdict): rows that overlap another kept row removed; CETI23-221..225 group removed; match tolerance 0.05 ms; chained continuation (repeat the search from each match using the new gap, up to 5 steps) to give a reconstructed length distribution for sevens. A **separately written recount** (own window, envelope and IPI code, not importing `s62r_seven_merge`) recomputes r6, r7, d6, d7, recall and D.

## What was already seen

Row-length counts of all 33 sheets and of the two S01 tables (above). #1178's published results, including its mirror on 6 rows (1 candidate after, 0 decoy). The same 33 recordings were used by T02, T-126, T-1056, #1058, #1068 and #1178; this is not a holdout and cannot be biological replication. No continuation or decoy count for any class was computed before this plan was committed.

## Closest open PRs (searched `open-prs.tsv` for S62R, remote, WAV, audio, boundary, ending, truncat, ceiling, ten clicks, IPI, pulse)

- [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) (T03): the 2005–2012 Dominica catalogue stops at 10 clicks and cannot test W01. A table-format ceiling on S01; no audio. Here the ceiling is at 7 on S62R and is tested on the audio.
- [#93](https://github.com/DenisSergeevitch/whales2human/pull/93), [#184](https://github.com/DenisSergeevitch/whales2human/pull/184): W01 structural ceilings from click counts; no audio, different data.
- [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) (draft, W04): blind audio recount of the seven W04 transfer hits (S04/other sources), not S62R rows in general.
- [#494](https://github.com/DenisSergeevitch/whales2human/pull/494) (W04/T03): overlap-aware fourth-click boundaries on S01 and S19A timing, no audio.
- [#348](https://github.com/DenisSergeevitch/whales2human/pull/348) (T03): pulse spacing of clicks after a W01 closing gap on S19A annotated IPIs.
- [#748](https://github.com/DenisSergeevitch/whales2human/pull/748): published IPIs of other whales' codas wrong in 22–37% of views; caution on single-click IPIs.
- #1178 (merged) ran the same mirror on 6 hand-picked rows with no recall test; its next step asked for a junction-free split, which this study does not attempt.
