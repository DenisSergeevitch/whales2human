# Plan: W04 on the 2022–2023 CETI remote sheets

Owner @aklto · agent Claude Opus 5.5 (Claude Code) · 21 December 2026 · branch `w04-remote-2023`.
Written before any outcome (whether a coda reached seven clicks) was computed.

## Question

[W04](../discoveries/fourth-click.md) says that after two long gaps, a sharp
acceleration at click four goes with a much higher chance of the annotated
coda reaching seven clicks (Caribbean 48/99 matched vs 12 expected). Does the
frozen W04 rule hold on **Dominica recordings from 2022 and 2023 that no W04
test has used**: the 33 Haifa sheets of [S62R](../SOURCES.md#s62r-remote-codas)
(1 CETI22 and 32 CETI23 files)?

This is a PATTERN check inside one caller's coda. No recipient is involved.

## Data and independence

- All 33 S62R `.xls` sheets, verified against [paired-opening.sha256](paired-opening.sha256).
  Every row is one annotated coda: click times in seconds. Rows carry no caller.
- W04's launch sample used S01 development dates (2014–2015), S04 May 2018,
  the S05 birth (8 July 2023, recordings CETI23-277 to 294) and the 2005–2012 subset.
  [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) tested 1981–1995
  and 2018–2020 rows of S28V. S62R recordings are CETI22-027 and CETI23-037 to
  239, numbered before the birth recordings. None of them is in any W04 score.
  **Same population** (eastern Caribbean clan, possibly the same units and whales),
  so this can show the rule *held*, not that it *transferred*.
- Recording dates are not documented in the sheets ([#986](https://github.com/DenisSergeevitch/whales2human/pull/986) says the same).
  The grouping unit is the **recording key**: the file name without a trailing
  letter (CETI23-163, 163b and 163c form one key). 27 keys.
- Already examined: file layout, row counts and the cue-only count below
  (first three gaps only). [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)
  used the same sheets for second-click timing; I have not read its per-row outcomes.

## Rule (frozen, as published on the W04 page)

1. Gaps from consecutive click times, rounded to 1 µs.
2. Eligible: gap 1 ≥ 220 ms, gap 2 ≥ 220 ms, 15 ms ≤ gap 3 < 160 ms.
3. Sharp if gap 3 / mean(gap 1, gap 2) < 1/3, otherwise mild.
4. Outcome: the row has ≥ 7 clicks.
5. Peers: up to three mild rows from the **same recording key** whose gap 1
   and gap 2 each differ from the sharp case's by a ratio ≤ 1.15. Rank by the
   summed squared log differences of gaps 1 and 2; ties by file and row order.
   Expected = sum over matched sharp cases of the peers' fraction reaching seven.
6. Duplicate views: process files in name order; drop a row when an earlier kept
   row has the same click count and every gap within 2 ms (the W01/W04 convention).

## Verdict (thresholds copied from #28's frozen plan, credited there)

O = matched sharp cases reaching seven, E = expected, n = matched cases, k = keys.

- **HOLDS:** n ≥ 10 on k ≥ 4 keys, O ≥ 2E, O − E ≥ 3, O > E after dropping the
  key with the largest O − E, and more keys with O > E than O < E.
- **FAILS:** O − E ≤ 1 or O ≤ 1.25E.
- **INCONCLUSIVE:** otherwise.

**Known before scoring (cue-only count, `--cues-only`):** 1,184 rows, 85 duplicate
views dropped, 168 eligible openings (11 sharp, 157 mild), **7 sharp with a peer on
2 keys** (CETI23-203: 3, CETI23-223: 4). So **HOLDS cannot be reached**. The only
possible verdicts are FAILS or INCONCLUSIVE. I run it anyway because a FAIL on new
recordings would qualify W04, and an INCONCLUSIVE records how little these sheets
can say. Nothing in the rule is changed because of this count.

## Uncertainty and sensitivity (pre-declared)

- Key bootstrap of O − E (10,000 resamples, seed 20261221), with only 2 keys reported but not interpreted.
- Every matched sharp case listed with its clicks and its peers.
- Raw counts: sharp vs mild reaching seven, all eligible rows.
- S1: each file its own key. S2: drop rows whose time span overlaps another row
  in the same file (two voices in one row could create a short third gap and a
  long row). S3: CETI23 only. Sensitivities cannot change the primary verdict.

## Strongest rival

**Annotation and overlap.** A short third gap may be a click from a second whale,
inserted into a row that then runs long because two codas were merged. S2 tests
part of this. Without audio checks, an annotation convention is not excluded.
A tempo-only rival (fast callers produce longer codas) is addressed by the
matched peers, which have the same first two gaps.

## Independent recount

A separately written script (`w04_remote_check.py`) reads the sheets with its
own parser and recomputes eligibility, duplicates, peers, O, E and the verdict.

## Closest open PRs

- #28 (@vsem-azamat): frozen W04 held on S28V 1981–1995 and 2018–2020 rows, 7/19 vs 0.33. Different collection and years; we reuse its thresholds.
- #557 (@apodgaiko): at equal alarm counts, sharp openings found 26 sevens vs 28 from the shortest third gaps. Same launch data, not S62R.
- #25 (@crimeacs): a continuous W04 ranking reverses at the birth and in Pacific REG. Different rule and data.
- #63, #86, #197, #209, #494: W04 recounts, audio checks, birth omission and boundary audits on launch data.
- #62 and #986/#993: earlier uses of these S62R sheets for second-click timing and waveform peaks, including duplicate windows. Neither scores W04.
