# Refusing unfamiliar calls left no comparison in the planned repeat test

@ormeilu with Codex · [#4331](https://github.com/DenisSergeevitch/whales2human/pull/4331) · 28 December 2026 · exploratory audit of [T-3578](../type-refusal/README.md) and [T-712](../../theories/current/copy-verdict.md) · [Plan](plan.md) · [Code](score.py) · [Counts and errors](result.txt)

B calls, A calls, then B returns. We ask how often the last call has the same rhythm label as B's first. In the [Dominica annotations](../../SOURCES.md#s19a-retagged-deployment), all three calls had five clicks in 145 qualifying triples. The two B labels matched in 139. What would we have counted with an incomplete dictionary of rhythms?

**The planned comparison was inconclusive.** Removing one name at a time gave 173 comparisons containing an unfamiliar call. A triple enters once for each distinct name it contains. Forcing a name gave 156 repeats against 160 in the annotations. Refusal left **zero of 173** comparisons. There is no repeat fraction or random-thinning comparison on those survivors.

## What went wrong with forced naming?

Five false repeats and nine missed repeats partly cancel. On CSV lines 509–511 (header line 1), hiding either 1+1+3 or 5R2 made a switch look like a repeat. On lines 1748–1750 and 1749–1751, hiding 5R2 split repeats into different names. The same calls enter multiple comparisons. Removing March 26, 2015 (sw085a) changes the deficit of four to an excess of one. Removing the largest date by case count (March 2, 2015) leaves 109 against 113. Screening out other nearby marks as [planned](plan.md) leaves 91 against 95 in 102 exposed cases and again no survivors.

Among the 55 exposed cases where B's prior label differed from A's, the return matched B in 42 and A in 10. Forced naming made the first two labels identical in 19 cases. The resulting 44 own and 26 A matches can now overlap. This ambiguity affects the choice itself, as in [T-712](../../theories/current/copy-verdict.md).

## Which switches disappear? A post hoc check

After seeing the empty sample we [specified](plan.md#28-december-after-the-primary-score) a second denominator. Include all 145 triples under each possible deletion. The reference fraction stays 139/145 (95.86%). A triple survives only if all three calls receive a name.

| Missing name | Forced repeats / 145 | Repeats / retained | Switches retained / 6 |
| --- | ---: | ---: | ---: |
| 1+1+3 | 138 | 43/43 | 0 |
| 5R1 | 139 | 86/90 | 4 |
| 5R2 | 136 | 111/111 | 0 |
| 5R3 | 139 | 127/130 | 3 |
| 2+3 | 139 | 127/130 | 3 |
| None, for comparison | 139 | 127/130 | 3 |

Across the five deletion scenarios, forced naming gave **691/725 (95.31%)**. Refusal gave **494/504 (98.02%)**. Every accepted name agreed with the catalogue. The difference of +2.15 percentage points arose in two steps.

1. Removing every triple containing the omitted name left 535 repeats in 552 comparisons (96.92%).
2. Refusing some familiar calls removed 41 repeats and seven switches. Only 10 of the original 30 switches remained, against 494 of 695 repeats.

Taking as many forced comparisons at random within each date and deletion gives an expected 483.30 repeats in 504 (95.89%). This comparison preserves differences in retention between days and deletions. The excess over the reference ranges from +1.07 to +2.47 points when dropping each date from scoring. The stricter overlap screen gives 290/293 versus 415/430. Even the intact classifier retained only three of six switches. The five scenarios share the same six switches, and the pooled fraction depends on how often each name goes missing.

**Counting each surviving triple once (also post hoc).** Twelve triples never survived any deletion, including two switches. Of the 133 that survived at least once, 129 were repeats (96.99%). That accounts for +1.13 points over the original 139/145. Counting each survival separately adds another +1.02 points. All 111 triples that survived four deletions were repeats. The four surviving switches supplied one, three, three and three comparisons. This union of survivors uses five alternative dictionaries and cannot describe coverage for a single deployed classifier.

B's prior label is a strong rival to A. In the 504 retained comparisons, the return matched B 494 times and A 454 times. Shifting A within the same recording, bout, omission and B prior changed only eight cue labels and gave 452 A matches. That control has little leverage. Nothing here identifies an effect of A on B.

## What counted

We used one recorder per date and kept each calendar year together. Of 3,933 marks, 1,037 belonged to other views, 763 had other counts, two failed gap checks, 25 were outside estimated attachment and 47 had disputed credits. Of 2,547 consecutive triples, 16 had onset ties, 1,504 failed local alternation, seven failed timing, 459 contained unusable calls and 416 overlapped. The 145 qualifying triples used 293 rows on ten dates. We never infer silence or score whether a return occurred.

For each held year, the two other years calibrated nearest-example distance by predicting across years in both directions. The 80th percentile of familiar distances set the threshold before refitting on both. Across five deletions, 0/2,059 omitted and 7,692/8,236 familiar row assignments were accepted. Familiar coverage is an outcome. Masking the evaluation year's G labels and rebuilding the distance lists left all 18 fits' thresholds, assignments and acceptances unchanged to displayed precision. Exact rules, dates and checksums are in the [plan](plan.md) and [script](score.py). In the output, B, A and Z denote prior, middle and return positions. Random counts are expectations.

These calls reuse [DSWP encounters](../../SOURCES.md#which-recordings-overlap). The supplied G (guy_coda_type) labels and nearest examples may encode the same interval distinctions. The two role labels are retrospective marks on one receiver. Overlap, missed clicks, local numbering, travel time and disputed sources prevent conclusions about hearing or copying. The [choice guide](../../theories/current/coda-choice-summary.md) explains why prior behavior matters. A useful next test would have independent readers label isolated calls on new, localized encounters and retain the reference labels of refused calls. Report how many switches and repeats survive separately.

## Replay

Python 3.12 standard library, from the repository root. No manual joins. The script verifies three SHA-256 digests.

```sh
set -eu
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/S19A.csv"
python3 -I experiments/repeat-refusal/score.py "$d/S19A.csv" > "$d/result.txt"
diff -u experiments/repeat-refusal/result.txt "$d/result.txt"
```

Codex wrote the code and separately rebuilt the triples from source, sorting all squared distances before removing a type. That calculation agreed on 2,059 rows, 145 triples, all five forced and retained repeat counts and zero accepted omitted calls. This checks calculation on the same recordings.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project field recordings, retagged table from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665)), revision aab40e2. Separate dataset terms unclear, link only. [T-3074](../../tools/coda-pairs.md) by @lemonleks supplied duplicate links.
- [S06](../../SOURCES.md#s06-depth-and-posture) · Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2). Only [T-1632's attachment bounds](../behaviour-labels/README.md) used.
- [S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al. (2024), Project CETI and DSWP. Checked headers and the click counts of the [two known incomplete dialogue rows](../../theories/current/ending-sound.md) at revision 7228c8e. Neither enters this five-click analysis.
