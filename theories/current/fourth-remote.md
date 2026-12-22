# W04 on new Dominica recordings from 2022 and 2023

Owner @aklto · Claude Opus 5.5 (Claude Code) · 21 December 2026 · [#1058](https://github.com/DenisSergeevitch/whales2human/pull/1058) · [frozen plan](../../experiments/w04-remote-plan.md)

**Inconclusive under the frozen rule.** W04 had never been tested on 33 annotated CETI remote recordings (1 from 2022, 32 from 2023). Matched sharp openings reached seven clicks **6 of 7** times, against **0.00** expected from mild openings with the same first two gaps. Those seven cases come from only **two recordings**, made on one or two days in March 2023 (inferred from file numbering). They form **four groups that share their mild peers** (eight distinct peers in all). The planned "holds" floor needs at least 10 matched cases on 4 recordings. We knew before scoring that this floor was out of reach. Without matching, 9 of 11 sharp openings reached seven clicks against 4 of 157 mild ones. In these sheets that difference is almost entirely a difference between 7-click rows and 5-click rows. The leading rival is the annotation itself: a 7-click row may be two calls merged into one. The result depends on the published 1/3 cutoff. At 0.40 the matched score falls to 4/13 vs 0.00.

This concerns the length of one caller's coda. It says nothing about a listener.

## What was tested

[W04](../../discoveries/fourth-click.md) uses a published rule. The first two gaps are each at least 220 ms, and the third is at least 15 ms and under 160 ms. If gap three is under a third of the mean of the first two, the opening is *sharp*; otherwise it is *mild*. The outcome is whether the annotated coda reaches seven clicks. Each sharp case is compared with up to three mild codas from the same recording whose first two gaps are each within ×1.15. W04 matches within a *date*. The frozen plan matched within a recording key instead, because the sheets carry no dates. Twelve of the files are dated elsewhere in this repository (see the correction below), and matching by date gives the same verdict. The verdict thresholds were copied from [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) before scoring.

Data: all 33 Haifa sheets of [S62R](../../SOURCES.md#s62r-remote-codas) (Gubnitsky, Mevorach, Gero, Gruber and Diamant, with Project CETI and DSWP). There are 1,184 rows. We removed 85 rows that repeat an earlier row: same click count and every gap within 2 ms. 83 are repeated rows within one sheet, 79 with the same start and 4 offset by 11–13 ms (post hoc section 16). Two repeat a row in another sheet and recording key (section 8). CETI23-184:2 (10 March) repeats 131:2 to within 1 ms: gaps of 110, 93, 74 and 63 ms against 109, 92, 73 and 63 ms. The date of 131 is inferred from its number as 4–7 March, so the two rows very probably come from different days. This is more likely a chance match of a short, stereotyped 5-click coda than one encounter recorded twice. 225:3 and 213:20 both fall on 13 March (213 inferred), so they may be either. That leaves 1,099 rows on 27 recording keys. The recordings are numbered before the July 2023 birth recordings (CETI23-277 to 294) that W04's launch already used.

Row locators such as 223:35 are 0-based xlrd row indices in the first sheet. The spreadsheet row is the index + 1.

**Correction after review: dates.** The frozen plan says the recording dates are not documented in the sheets. That is true of the sheets, but 12 of the 33 files are dated elsewhere, and the plan missed it. [T-126](coda-sonar.md) dates them all to March 2023 (dates via file-name match to [S120](../../SOURCES.md#s120-dominica-pulse-intervals) in T-126; matched on audio only for CETI23-225). CETI23-070 is from 1 March, 086 from 2 March, 104 from 3 March, 109 and 116 from 4 March, 157 from 7 March, 184 and 192 from 10 March, 205, 221 and 225 from 13 March, and 232 from 15 March. Open PR [#991](https://github.com/DenisSergeevitch/whales2human/pull/991) also uses eight March 2023 dates. They appear to come from the same name-matched set, so they are not independent support. The numbers run in date order. We therefore infer, without a record, that 190 is from 10 March, that 213, 213b and 222 to 224 are from 13 March, and that 203, 203b and 203c are from 10 to 13 March. The plan is left as committed.

**Already examined before the plan.** We had seen the file layout, including each sheet's column count (which equals its longest row), the row counts and the cue-only count. That count prints only the first three gaps, but its duplicate rule reads click counts. While checking the layout, the first row of each sheet (and CETI23-037 rows 1 and 2) was printed with its click times. Three of those rows are eligible mild 5-click rows (037:2, 116:0 and 192:0). None is a sharp case or a peer of one.

## Results

| Stage | Value |
| --- | --- |
| Eligible openings | 168: 11 sharp and 157 mild |
| Sharp without a mild peer (unscored) | 4: CETI23-104:5 and 104:6 (7 clicks each), 203:43 (6) and 222:57 (7) |
| Matched sharp reaching seven | **6/7 vs 0.00 expected**, on 2 recordings |
| CETI23-203 (with 203b) | 2/3 vs 0.00 |
| CETI23-223 | 4/4 vs 0.00 |
| Without CETI23-223 | 2 vs 0.00 |
| Frozen verdict | **INCONCLUSIVE** (n = 7 < 10, keys = 2 < 4) |

The key bootstrap printed by the scorer (O − E from 4.00 to 8.00) has only two keys to resample, so it takes only three values. It is not an uncertainty interval and should not be read as one. All sensitivities were INCONCLUSIVE. Each file as its own key gave 4/5 vs 0.00. Rows that overlap no other row (S2) gave 2/2 vs 0.00. That is one key and one peer-sharing group (223:35 and 223:205). CETI23 alone gave 6/7 vs 0.00.

The separate recount covers the primary score, S1–S3 and the overlap counts. All 6,221 click times lie on a 1 ms grid, so its integer milliseconds agree with the scorer by construction. Nine rows that otherwise meet the rule have a third gap of exactly 160 ms, so "< 160 ms" excludes them. Counted, all nine would be mild, 203:65 would become a peer of 203:43, and the score would be 6/8 vs 0.00, still INCONCLUSIVE (post hoc section 17).

**The rule had little power to fail here.** Mild peers almost never reached seven, so E is close to zero. FAILS needs O − E ≤ 1, which here means at most one of the seven reaching seven.

## Post hoc checks (after the frozen score)

[`w04_remote_posthoc.py`](../../experiments/w04_remote_posthoc.py) sections 1–4 were run after the score. Sections 5–7 were added after a self-review, sections 8–13 after an independent review and sections 14–17 after a second one. None of them is a test, and none changes the verdict. Sections 8–17 reuse the scorer's functions and have no separate recount here; an independent reviewer's code reproduced them.

- **Shared peers (section 5).** The seven matched cases use eight distinct mild peers and form four connected groups:
  - 203:56 alone: 0/1.
  - 203b:18 and 203b:31: 2/2. They share one peer, and their gaps are nearly identical (465/392/132 and 472/404/141 ms).
  - 223:35 and 223:205: 2/2, with three shared peers.
  - 223:47 and 223:52: 2/2, with one shared peer.

  As groups, that is three of four with every case reaching seven. Every peer had 4 or 5 clicks.
- **Matching by date (section 8).** Peers drawn from the same date instead of the same recording key give the same picture:
  - 203 files as their own key: 6/7 vs 0.00 on two keys (the 203 files and 13 March).
  - 203 files on 13 March: 6/8 vs 0.00, all on 13 March. 203:43 now finds peers.
  - 203 files on 10 March: 6/7 vs 0.00 on 10 and 13 March.

  All three are INCONCLUSIVE, and the matched cases come from one or two days (inferred). CETI23-104 (3 March) stays unmatched under every option. The only mild rows within ×1.15 of its two sharp rows are in 203 and 239.
- **Cutoff (sections 7 and 9, exploratory).**

  | Cutoff | Sharp reaching seven | Matched reaching seven vs expected | Keys | Frozen verdict |
  | --- | --- | --- | --- | --- |
  | 0.25 | 3/3 | 2/2 vs 0.83 | 1 | INCONCLUSIVE |
  | 0.30 | 7/8 | 4/4 vs 0.00 | 1 | INCONCLUSIVE |
  | **1/3 (frozen)** | **9/11** | **6/7 vs 0.00** | **2** | **INCONCLUSIVE** |
  | 0.40 | 9/25 | 4/13 vs 0.00 | 4 | INCONCLUSIVE |
  | 0.50 | 10/79 | 3/28 vs 0.00 | 5 | HOLDS with recording keys; INCONCLUSIVE with date keys |

  The HOLDS at 0.50 is post hoc and is not a result, and it holds only with recording keys. 12 of its 28 cases are from the undated CETI22-027. With date keys (203 files as their own key) the score is 3/29 vs 0.00 on 4 keys, with no success outside 13 March, so INCONCLUSIVE (section 14). The general point stands. When E ≈ 0, HOLDS needs only n ≥ 10, at least 4 keys, O ≥ 3 and one success outside the top key, so these thresholds cannot tell W04 from a weak effect. 3 of 28 (0.11) passes with recording keys, against W04's launch rate of 48 of 99. The near-zero-E point applies to any use of these thresholds, including #28 (7/19 vs 0.33). #28's 7/19 = 0.37 was not compared with a base rate, and the verdict on #28 is for #28.

  All rows added between 1/3 and 0.40 stop short of seven, so the raw contrast rests on the same nine rows. The matched score drops because peers turn sharp. At 0.40, 203b:18 and 203b:31 lose their only peer, 203:100, whose ratio of 0.355 makes it sharp. Two of 203:56's peers, 203:44 (0.382) and 203:54 (0.360), also become sharp. The 13 matched cases are the four 223 sevens and nine 5-click rows.
- **Coda length and merged calls, the leading rival (sections 6 and 10–12).**
  - Kept rows have 3 clicks ×2, 4 ×155, 5 ×663, 6 ×118, 7 ×157, 8 ×0, 9 ×3 and 10 ×1. 26 of the 33 files have a 7-click row, and in 23 of them it is the longest row. Only 203, 203b and 224 have longer rows.
  - The 8,719 codas in [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (2005–2016) include 405 with seven clicks and 275 with eight. These sheets have no 8-click row at all. For eligible rows, "reaches seven" means "is a 7-click row" (the four kept rows with 9 or 10 clicks are not eligible). The gap between the two collections could be a repertoire difference or an annotation convention. We cannot tell which. Whether the Haifa remote sheets are manual annotations or detector output is unclear from the sources in this repository (S62R cites both a detection paper and an automatic-annotation paper). That matters for reading the missing 8-click rows.
  - The W04 page itself notes that "at least one apparent seven could combine two shorter calls". Three of the six matched sharp sevens have a later gap of 48–60 ms after opening gaps of 230–395 ms. These are 223:47 (257 and 390 ms, then 149, 68 and 56), 223:52 (232 and 395, then 60, 94 and 140) and 223:205 (246 and 230, then 149, 48 and 161). The unmatched 222:57 has an even shorter later gap, 39 ms, after opening gaps of 528 and 250 ms (then 194, 39 and 280). Such a row could be two calls, or a call and an echo.
  - The sharp sevens are not one rhythm. In five, the later gaps stay within ×2 of each other (104:5, 104:6, 203b:18, 203b:31 and 223:35). In four they do not (222:57, 223:47, 223:52 and 223:205).
  - Rows with any later gap under 70 ms were then dropped. This cutoff was chosen after seeing these rows. Four sharp rows and one mild row drop out, and the matched score is 3/4 vs 0.00 on two keys. The verdict stays INCONCLUSIVE.
- **Base rates (sections 13 and 15, illustration only).** Among all kept rows with at least 5 clicks, 161/942 reach seven. Most of those rows are not eligible (148/777 reach seven). Eligible mild rows with at least 5 clicks reach seven 4/154 times. On 13 March, eligible mild rows reach seven 3/88 times, and in the 203 files 1/21.
- **Coda type.** Sharp versus mild here is mostly 7-click versus 5-click rows. For a forecast made at click four, that need not be a confound. The type is not yet known at click four, so an opening that marks a 7-click type would still forecast the length. That would be a possible mechanism for W04. It undermines W04 only if the 7-click rows are artefacts of annotation, which is the rival above. Separating the two needs audio.
- **Overlap (sections 1–2).** Sharp rows with no time overlap with another annotated row reached seven 6/6 times, against 4/93 for mild rows. This does **not** rule out a second voice. The flag only detects a separate row in the same file, so a second voice merged into the row itself would go unseen. The 6/6 also includes two ambiguous rows, CETI23-222:57 and 223:205. Their short gaps alternate (49 and 39 ms; 28 and 48 ms), which could come from two interleaved sources or echoes. It also includes three unmatched rows.
- **Raw counts by recording (section 3).** CETI23-104 had sharp 2/2 and no mild rows. 203: sharp 2/4 vs mild 1/21. 222: sharp 1/1 vs mild 2/23. 223: sharp 4/4 vs mild 0/48. The two sharp failures (203:43 with 6 clicks and 203:56 with 5) both overlap another row.

*Earlier wording of this page, now withdrawn.* Withdrawn after the self-review: "every count points the way W04 predicts", "a second voice inside the row does not explain the effect" and "the direction holds in each recording with both kinds". The first two claimed more than the counts show, and the third rested on recordings with one or two sharp rows. Withdrawn after the independent review:
- "The sheets carry no dates, so here the match is within a recording key" and "unknown dates". Twelve files are dated elsewhere (above).
- "Some keys may share an encounter", said of 184:2 and 131:2. Those files are on different dates.
- "The split largely separates two rhythm types". The sharp sevens are not one rhythm.
- Calling coda type "W04's own counting alone rival". That phrase belongs to W01.
- The next test "compare sharp and mild openings within 7-click rows". It had no stated outcome.

Withdrawn after the second independent review:
- The next-test rule with O/n ≥ 0.30 and a pooled base rate of 161/942. Its "at least 5 clicks" condition moved the forecast to click five. Its pooled base rate was mostly ineligible rows, and its bounds treated cases as independent.
- The 0.50 HOLDS as a general demonstration. It holds only with recording keys.

## What this cannot exclude

- **Same population.** These are eastern Caribbean recordings, possibly of the same units and whales as the launch sample. At best this would show the rule held on new recordings, not that it transferred. The progress bar does not move.
- **Too few groups.** There are two recording keys and four peer-sharing groups, from one or two days (inferred).
- **Annotation boundaries.** A 7-click row may be two merged calls (see above). The annotators' boundary rules were not checked on audio.
- **No caller identity.** A sharp row could include clicks from two whales.

## Next test

1. **Audio check on these sheets (tried 22 December 2026: [unresolved](remote-sevens.md) under that check's own rule, 1 two-source, 1 single-source and 7 unresolved of the 9 sharp sevens; see the note on the threshold below).** The S62R WAVs are already hashed in [paired-opening.sha256](../../experiments/paired-opening.sha256). The direct precedent is [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) (@vsem-azamat, draft), a blind audio recount of whether #28's W04 sevens are real seven-click codas. Coordinate with it and reuse its protocol where it fits. The rule must cover every row checked:
   - For the 9 sharp sevens and the 4 mild sevens, ask whether clicks 4–7 come from the same source as the opening, by pulse interval and received level. A seven with a click from a second source counts as not reaching seven.
   - For the 8 matched mild peers (4–5 clicks), the other mild rows in 203 and 223, and the two sharp rows that stop short (203:43 and 203:56), look for unannotated clicks after the last annotated click. This is the mirror rival: a mild row may be a seven annotated short. A row whose unannotated clicks take it to seven counts as reaching seven.
   - Hide the opening class. The checker hears only clicks 3 onward, with click 3 as the source reference, and sharp and mild rows shuffled. Gap 3 alone remains as a weak cue.
   - Rescore the frozen rule with the corrected outcomes. If fewer than 5 of the 9 sharp sevens are single-source, record that merged calls explain the S62R sharp sevens. This threshold and the row set were chosen after seeing these sheets.
   - *Note added 22 December 2026, after a second independent review of the [audio check](remote-sevens.md):* that check did not use the threshold above. Its plan used a three-way rule: ≥ 5 of 9 two-source for merged calls, ≥ 5 single-source for a weakened rival, otherwise unresolved. It found 1 single-source row of 9 (and 1 two-source), which the threshold above reads as "merged calls explain the S62R sharp sevens". The check records it as unresolved, because the other 7 rows are unresolved, not two-source. The threshold above is left as written.
2. **A new dated source (blocked; provisional).** We have not found a dated source that no W04 test has used. A future plan for one should be frozen before any outcome. It should forecast at click four, with no condition on later clicks. It should compare against the eligible-mild rate on the same dates as well as matched peers. It should use a criterion that still discriminates when E ≈ 0, with uncertainty bounded per date or peer group rather than per case. Any numbers it uses should be set before seeing that source.

Reproduce: [experiments/README.md#w04-on-the-2022-2023-remote-sheets](../../experiments/README.md#w04-on-the-2022-2023-remote-sheets).
