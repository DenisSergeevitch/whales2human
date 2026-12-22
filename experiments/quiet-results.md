# T-579 · Do quiet click trains go unmarked more often during overlap?

[PR #579](https://github.com/DenisSergeevitch/whales2human/pull/579) · [Source use](../SOURCES.md#use-log)

**We could not separate an effect of overlap from the conditions around it.** A search of 33 recordings found a large difference between quiet overlapping trains and all isolated trains. Matching on received level, click count and duration reduced the difference. Giving each recording equal weight reduced it further. When even the isolated train had a louder neighbour within one second, the two groups differed by just one unmarked candidate in each search.

[Interpretation](../theories/failed/quiet-overlap.md) · [Reproduce](#reproduce) · [All files](#all-33-files) · [Timing example](#three-motivating-cases)

Exploratory measurement audit by @storozhukkk with OpenAI Codex. We had inspected these files before. We recorded the [comparison](quiet-plan.md) and froze [both searches](https://github.com/storozhukkk/whales2human/commit/20b45e7b7d82855f6987e795d27838ae2643162b) before comparing their full candidate tables with the annotation sheets. The first five commits replay the local audit in order, including its [initial plan](https://github.com/storozhukkk/whales2human/commit/b14187d892214e8ea35ccbc23aa4e8fe266769f4). The [follow-up plan](quiet-audit-plan.md) came after the first comparison. There is no held-out biological replication.

## What we counted

A candidate is a train of four to seven clicks found in the audio. A quiet overlap spans part of another detected train at least 6 dB louder. Isolated means no detected train overlaps it. A candidate is **unmarked** if no click in it falls within 1 ms of any mark in the file, including marks in other rows. Partial coverage counts as marked. A single chance match can therefore prevent a candidate from counting as unmarked. An unmarked candidate could be an echo, part of an echolocation sequence or outside the annotation scope. These percentages cannot estimate annotator error rates.

| Comparison using waveform search A | Overlapping | Isolated | Difference |
| --- | ---: | ---: | ---: |
| Quiet overlaps vs all isolated trains | 94/117 (80.3%) | 216/615 (35.1%) | +45.2 points |
| Matched within file, equal weight per pair | 85/107 (79.4%) | 75/107 (70.1%) | +9.35 points |
| **Same pairs, equal weight per file** | **66.75%** | **64.12%** | **+2.64 points** |
| Rematched to isolated trains near a loud neighbour, per pair | 46/55 (83.6%) | 45/55 (81.8%) | +1.82 points |

The unmatched median levels differed by 9.1 dB. In the 107 pairs the medians were 42.19 and 42.50 dB relative to one digital count, five clicks and 0.65 s on both sides. Partial coverage occurred in 10 vs 21 trains, full coverage in 12 vs 11. Only the overlapping train lacked marks in 18 pairs, only the isolated train in eight. In 81 pairs the status agreed.

**Primary analysis.** Compute the difference in unmarked fractions within each file, then average those differences. Four files were positive, two negative and four tied. Another 22 had no quiet overlap in A and one (086) had no eligible match. The 95% file bootstrap interval was −5.81 to +11.38 percentage points. The one-sided sign-flip probability was 0.3125. Dropping each file in turn gave −0.25 to +5.15 points. Omitting 203 reversed the sign.

**Spectral search B.** Of 146 quiet and 560 isolated candidates, 126 and 241 were unmarked. After matching, 104 vs 86 of 123 were unmarked, with 26 vs eight discordant pairs. Partial coverage was 10 vs 16, full coverage nine vs 21. Across 14 files (six positive, two negative, six tied), the means were 80.09% vs 71.83%, a difference of +8.25 points (95% interval −5.78 to +21.86, one-sided p = 0.1484). Leave-one-file-out estimates ranged from +5.04 to +12.73. Both searches used the same sound.

**Decision.** We required an excess of at least 10 points in A across at least 20 pairs and five files, one-sided p ≤ 0.05, a positive difference without each file and without both motivating recordings, direction agreement in B and credible candidates. A failed the effect size, sign stability and probability criteria. A moderate excess remains possible.

## Three motivating cases

All times are seconds from the start of each WAV. Only two of the three previously noticed unmarked trains met the quiet criterion. At 27.854 and 35.264 in [CETI23-223](https://drive.google.com/file/d/1_KFW5-DqgrPKNLXlaHE4D9M64oOnN8mc/view) they were 8.45 and 19.37 dB below their loudest neighbours in A. A recovered four clicks of the first train, B five. Both found five in the second.

At 107.592 in [CETI22-027](https://drive.google.com/file/d/19GOAtf2w9UgkTKJZpMuEHp0PxyRRVzEk/view) the unmarked train was **2.42 dB louder** than its marked neighbour. It did not enter the quiet-overlap group. The [case replay](quiet_gap.py) shows why coverage still matters for timing.

* The replay selects this case retrospectively. It uses two local reference rows from before the decision, replacing the earlier whole-file grouping. Their within-click lags are 3.172 ms (row 42) and 2.391 ms (row 41). Odd and even clicks must agree within 0.10 ms and uniquely match the same reference within that tolerance. This is a proxy for two sound patterns. One receiver cannot establish individuals, direct paths, travel time or who heard whom.
* For the first pattern, rows 47, 46, 44 and 42 give onset intervals of 3.717, 3.448 and 3.717 s. Adding their median to row 42's onset gives a due time of 107.307. The nominal decision at 106.028 is halfway from the end of row 42 to that deadline. Row 40 arrives 0.220 s after the deadline but matches the other pattern. The next matching marked row, 38, starts at 111.487, **4.180 s late**.
* A finds one entirely unmarked candidate starting between the end of row 42 and row 38. It overlaps row 40 for 0.979 s and passes the simple delayed-copy veto. Its five clicks have the first lag pattern. Its normalized inter-click intervals differ from row 42 by a summed absolute difference of 0.030 (limit 0.25). **If assigned to that pattern**, the next onset at 107.592 is **0.285 s late**. The size changes by 3.895 s. Both outcomes remain above the 0.250 s late threshold. This reconstruction cannot establish a reply and does not modify the original worksheet.

Excluding both motivating files leaves A with 42 vs 39 unmarked in 52 pairs across eight files (+3.34 points, p = 0.3125) and B with 51 vs 43 in 62 pairs across 12 files (+8.09 points, p = 0.2031).

## Challenges to an overlap effect

**Nearby sound without overlap.** Among isolated candidates, those with a neighbour at least 6 dB louder within one second between nearest edges had 59 unmarked vs 50 of 70 matched to isolated candidates without such a neighbour. B had 69 vs 53 of 78. We therefore rematched quiet overlaps directly to isolated trains with a nearby loud neighbour. The pooled results were 46 vs 45 of 55 in A and 53 vs 52 of 59 in B. Giving each of eight files equal weight yielded −9.53 and −1.22 points respectively. A's interval spans −36.46 to +17.01. Sound density, local differences in sheet coverage and search errors remain possible explanations. This small comparison cannot establish equivalence.

**Dependence.** Files 222 and 223 supply 75 of 107 A pairs. File 223 alone accounts for eight of the ten excess unmarked candidates when pooling pairs. Without both files A has 19 vs 18 of 32 and +0.77 points across eight files. Give connected episodes of overlapping spans equal weight within file, then files equal weight, and A gives +1.41 points (94 episodes). Grouping by the loudest neighbour instead gives +1.36 (96 neighbours). B gives +8.99 for both groupings (106 each).

**Selection by the searches.** Only 39 of 117 quiet overlaps in A match a train in B. Rematching only targets and controls supported by both searches gives 19 vs 19 of 33. Requiring agreement on the overlapping louder neighbour and isolation for the control gives 11 vs 13 of 22 in A and 10 vs 12 of 21 in B. This favours easy detections. Seven of ten excess cases in the initial A comparison and 14 of 18 in B came from pairs where only the isolated side was recovered by the other search.

Here are all four discordant A pairs under that stricter agreement rule. Fractions are marked clicks over detected clicks.

| File | Overlap onset | Marked | Quieter by | Isolated onset | Marked |
| --- | ---: | ---: | ---: | ---: | ---: |
| CETI22-027 | 104.112 | 5/5 | 9.62 dB | 332.455 | 0/5 |
| CETI23-203c | 21.568 | 4/5 | 7.97 dB | 53.800 | 0/4 |
| CETI23-222 | 190.213 | 4/5 | 7.91 dB | 316.920 | 0/5 |
| CETI23-223 | 244.000 | 0/4 | 7.45 dB | 443.512 | 3/4 |

**Possible short echoes.** Look for peaks with at least twice the RMS amplitude 2–25 ms before each click. Flag a train if offsets cluster within 1.5 ms for at least 60% of clicks and at least three. Neither side of any A pair was flagged. B flagged 45 overlapping and 29 isolated candidates. Removing affected pairs leaves B at 50 vs 41 of 68, +1.13 points by file. This is a warning about potential copies, not a verified source assignment.

**A tempting subset.** Excluding nearly regular trains (interval coefficient of variation ≤ 0.08) and possible continuations (another train within 450 ms, lag within 0.15 ms and level within 9 dB) gave B +20.07 points, nominal p = 0.0391. A gave +0.33. Also removing short-echo suspects on both sides before rematching reduced B to +1.78. This was one of many exploratory cuts.

**Within the same overlap.** Retaining the quiet candidate with the longest shared span per loudest neighbour gives 102 comparisons in A. Only the quiet side was unmarked in 54, only the louder side in one, both in 27 and neither in 20. A difference in received level alone could produce this asymmetry.

## Can our own searches miss an overlap?

For the [offline probe](quiet_probe.py), we used 26 five-click templates isolated in A and also detected by B. We chose the highest waveform agreement per eligible source file with span up to 1.15 s. We cut each click from −2 to +8 ms, retaining intervals and relative levels. In each of 33 files, the background was the three seconds with the lowest mean squared first difference among seven evenly spaced segments. We mixed templates from other files in memory at 20, 26 and 32 dB above median background. The competing train was 12 dB stronger and its pulse lag differed by at least 0.25 ms.

Each trial kept the background and target fixed. Recovery required at least four of five planted clicks in one detected train within 1 ms of their known times.

| Condition | Target found by A | Target found by B |
| --- | ---: | ---: |
| Target alone | 83/99 | 74/99 |
| Spans overlap, all cross-train clicks ≥20 ms apart | 83/99 | 74/99 |
| First loud click 5 ms before first quiet click | 71/99 | 64/99 |
| Louder train only, testing for false target detections | 0/99 | 0/99 |

With clicks separated by at least 20 ms, even the specific successes were unchanged. Both trains with the required ≥6 dB contrast were recovered in 80 and 71 trials. With the close first clicks, A lost 12 and B lost ten previously recovered targets and neither gained any. A rejects weaker peaks after a strong precursor 2–13 ms earlier and B requires 6 ms peak separation. The loss is consistent with those design choices. This tells us about selection into our comparison. It does not establish a natural masking threshold or explain the original labelling process. In a separate echo check, a delayed quieter copy at 65 ms yielded two detections with the required contrast in zero and one trial respectively. Other delays remain possible. Backgrounds and templates repeat across these 99 trials.

## Sensitivity checks

Differences in percentage points with equal file weight unless indicated. Each row changes one rule from the initial comparison unless specified. Follow-up diagnostics include the direct comparison with nearby isolated controls, stricter role agreement, signal-to-noise matching, grouping by episode and short-copy screening. No multiplicity adjustment. These checks share the same recordings.

| Rule | A | B |
| --- | ---: | ---: |
| Primary comparison | +2.64 | +8.25 |
| Match levels within 2 dB | +7.58 | +2.71 |
| Also match signal-to-noise ratio within 2 dB | +4.78 | +10.62 |
| Match pulse lag within 0.15 ms | +6.58 | +9.32 |
| At least 3 dB below neighbour | +1.79 | +6.63 |
| At least 10 dB below neighbour | +7.31 | +15.72 |
| Exactly one overlapping rival | −1.30 | +10.05 |
| Five clicks on both sides | +12.19 | +5.94 |
| Any overlap at or below file median level vs isolated at or below median | +6.84 | +10.95 |
| Any train ≥6 dB above an overlapping neighbour vs matched isolated | +8.68 | −1.45 |
| Pulse lag differs from loudest rival by >0.15 ms | +9.60 | +2.54 |
| All clicks >10 ms from loudest rival's clicks | +2.23 | −6.20 |
| Exclude parallel patterns within a 12 ms offset range vs loudest rival | +1.67 | −7.57 |
| Previous three checks together for every rival | +4.25 | +0.79 |
| Between first and last mark in the file | +4.30 | +3.79 |
| Mark tolerance 2 ms | +2.64 | +8.38 |
| Mark tolerance 5 ms | +3.23 | +9.58 |
| No single row contains at least half of the train | −3.31 | +13.05 |
| Average after false time offsets ±370 and ±570 ms | −4.42 | −0.88 |
| Omit 222 and 223 | +0.77 | +7.29 |
| Omit 205–225 | +4.37 | +11.11 |
| Omit 205–225 and both motivating files | +8.57 | +12.50 |
| Equal weight per broad group | +2.38 | +15.94 |

**Dates.** The [S120](../SOURCES.md#s120-dominica-pulse-intervals) [name cross-check](../theories/current/coda-sonar.md#check-the-time-origin-before-interpreting-a-score) covers only 12 of 33 file names. Matched files among those include 192 (10 March 2023) and 225 (13 March) in A and B, plus 157 (7 March) and 232 (15 March) in B. No other instrument's marks were transferred. We cannot assign independent dates to all files, including 222–224. We pooled pairs by numeric file stem within year, additionally combining ranges 037–038, 086–093, 109–116, 157–164, 184–192, 205–225 and 232–239. These are sensitivity groups only. Equal weight per group left six groups for A (p = 0.375) and eight for B (p = 0.0625).

## All 33 files

Quiet and isolated fractions are unmarked over detected before matching in A. Pair columns show matched count followed by unmarked overlapping / unmarked isolated counts in parentheses. A dash means no eligible observations. Totals include louder and similar-level trains.

| File | All A | Quiet A | Isolated A | Pairs A | All B | Pairs B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CETI22-027 | 72 | 1/6 | 11/44 | 6 (1 / 2) | 81 | 7 (2 / 2) |
| CETI23-037 | 10 | — | 2/10 | — | 21 | 3 (3 / 3) |
| CETI23-038 | 11 | 1/1 | 3/7 | 1 (1 / 1) | 2 | — |
| CETI23-070 | 6 | — | 0/6 | — | 9 | — |
| CETI23-086 | 7 | 0/1 | 0/3 | — | 9 | — |
| CETI23-093 | 8 | — | 2/8 | — | 7 | 1 (1 / 1) |
| CETI23-093b | 5 | — | 0/5 | — | 2 | — |
| CETI23-104 | 2 | — | 0/2 | — | 5 | — |
| CETI23-109 | 12 | — | 1/10 | — | 13 | — |
| CETI23-116 | 5 | — | 0/5 | — | 7 | — |
| CETI23-131 | 6 | — | 0/6 | — | 8 | — |
| CETI23-157 | 12 | — | 1/12 | — | 15 | 2 (1 / 0) |
| CETI23-163 | 6 | — | 0/4 | — | 8 | — |
| CETI23-163b | 3 | — | 0/3 | — | 3 | — |
| CETI23-163c | 7 | — | 1/7 | — | 6 | — |
| CETI23-164 | 5 | — | 1/5 | — | 6 | — |
| CETI23-181 | 3 | — | 0/3 | — | 2 | — |
| CETI23-184 | 7 | — | 0/7 | — | 8 | — |
| CETI23-190 | 7 | — | 2/7 | — | 6 | — |
| CETI23-192 | 13 | 3/3 | 2/6 | 1 (1 / 1) | 10 | 2 (2 / 2) |
| CETI23-203 | 66 | 4/7 | 19/50 | 7 (4 / 2) | 70 | 12 (9 / 6) |
| CETI23-203b | 12 | — | 5/12 | — | 15 | 1 (1 / 1) |
| CETI23-203c | 42 | 6/7 | 15/25 | 7 (6 / 5) | 26 | 4 (3 / 4) |
| CETI23-205 | 10 | — | 1/10 | — | 7 | — |
| CETI23-213 | 16 | — | 1/12 | — | 25 | 2 (1 / 2) |
| CETI23-213b | 6 | — | 3/6 | — | 6 | — |
| CETI23-221 | 12 | — | 2/8 | — | 7 | — |
| CETI23-222 | 208 | 25/27 | 65/122 | 26 (24 / 23) | 198 | 21 (18 / 16) |
| CETI23-223 | 316 | 47/54 | 55/125 | 49 (42 / 34) | 280 | 54 (51 / 41) |
| CETI23-224 | 34 | 3/5 | 4/21 | 4 (2 / 2) | 37 | 4 (3 / 3) |
| CETI23-225 | 61 | 4/5 | 20/45 | 5 (4 / 5) | 63 | 8 (7 / 4) |
| CETI23-232 | 9 | — | 0/9 | — | 14 | 2 (2 / 1) |
| CETI23-239 | 14 | 0/1 | 0/10 | 1 (0 / 0) | 17 | — |
| **Total** | **1,013** | **94/117** | **216/615** | **107 (85 / 75)** | **993** | **123 (104 / 86)** |

## Reproduce

**Inputs.** [S62R](../SOURCES.md#s62r-remote-codas), Project CETI and the Dominica Sperm Whale Project, 2022–2023, with University of Haifa annotations. Use the 33 [WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) (61.74 minutes) and 33 [XLS sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) named under Remote in the [SHA-256 manifest](paired-opening.sha256). No separate dataset licence identified. Link only. [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z) describe detector-assisted annotation. We cannot establish complete coverage for these specific sheets. We used the first channel and first worksheet and removed 78 exact duplicate rows from 1,184, leaving 1,106 rows containing 5,820 click positions.

**Searches.** [A](quiet_detect.py) uses 3–24 kHz RMS peaks, short waveform similarity, level and pulse repetition lag within clicks. Inter-click gaps are 60–450 ms and total duration ≤2 s. From 30,714 peaks it proposed 1,127 trains and retained 1,013 with 5,013 clicks after screening for weaker parallel copies. [B](quiet_spectral.py) uses spectral similarity and a different grouping rule. It retained 993 trains with 4,853 clicks. B lacks A's two-second limit, leaving two longer isolated candidates in 232. Each search uses a peak only once. Agreement requires matches within 1 ms for at least 75% of the larger click count. A uses the median of click levels in dB and B converts median RMS to dB. These are received levels only.

**Matching and uncertainty.** [Comparison](quiet_compare.py) defines overlap as positive intersection between first-to-last click spans. Use each quiet train once, taking the loudest rival for level contrast. Missing a rival can contaminate the isolated group. Maximum-cardinality within-file matching without replacement allows at most 4 dB, one click and a twofold duration ratio. Among these matches minimize total `|ΔdB|/4 + |Δn| + |ln(d1/d2)| + min(1, |Δstart|/30)` in seconds without using label outcomes. We enumerate sign flips of whole file differences assuming sign symmetry and use percentiles of 40,000 bootstrap resamples of files with replacement (seed 6203). Few files and possible shared encounters limit both calculations.

**Verification.** The [separate recount](quiet_check.py) reads the first worksheets anew, uses integer nanoseconds, solves the matching by augmenting paths and counts sign flips with rational arithmetic. It confirmed both main results and both exclusions of the two motivating files. It shares the original candidate lists. The [diagnostics](quiet_diagnostics.py) reconstruct background levels, connected episodes and short-delay flags. No biological forecast is scored here.

From the repository root with a fresh Python 3.11 environment (tested with 3.11.1), place all named inputs directly in a separate `../remote` directory with original case. Use a new output directory outside the checkout. The first search and comparison verify input hashes. SciPy may warn that it skipped a non-audio WAV chunk.

```sh
python -m pip install numpy==2.2.6 pandas==2.3.3 scipy==1.15.3 xlrd==2.0.2
mkdir ../quiet-run
python -I experiments/quiet_detect.py ../remote ../quiet-run/detect-a.csv
python -I experiments/quiet_spectral.py ../remote ../quiet-run/detect-b.csv
python -B -s experiments/quiet_compare.py ../remote ../quiet-run/detect-a.csv ../quiet-run/detect-b.csv ../quiet-run
python -B -s experiments/quiet_check.py ../remote ../quiet-run/detect-a.csv ../quiet-run/detect-b.csv
python -B -s experiments/quiet_diagnostics.py ../remote ../quiet-run/detect-a.csv ../quiet-run/detect-b.csv
python -I experiments/quiet_probe.py ../remote ../quiet-run/detect-a.csv ../quiet-run/detect-b.csv ../quiet-run/probe.csv
python -B -s experiments/quiet_gap.py ../remote
python -B -s experiments/quiet_tests.py ../quiet-run
```

Expect 107 and 123 pairs with 85/75 and 104/86 unmarked, mixed-template recovery 83/83/71 and 74/74/64, conditional delays +4.180 and +0.285 s, and five passing tests. For just the timing example, the two CETI22-027 files and the `quiet_gap.py` command suffice after installing dependencies. Output tables ending in `-trains.csv` and `-pairs.csv` contain candidate and match details. The prefixes `test_` and `base_` indicate the overlapping and isolated sides. Keep intermediate tables outside the public tree.
