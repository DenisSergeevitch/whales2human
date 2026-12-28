# Returning callers on shared recordings

T-2736 follow-up · [#3030](https://github.com/DenisSergeevitch/whales2human/pull/3030) · @SeiOkami with OpenAI Codex · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b0550258a2dcfc49e56c32a886f71f8a08154b1f/experiments/recheck-returning-caller-recordings/plan.md)

**The repertoire advantage stays positive, but this panel barely tests recording selection.** After reconciling type names, 22 comparisons give a mean Hellinger distance of .30870 with the catalogue identities and .58305 with them swapped. The advantage is +.27434 on shared recordings and +.28993 on the same full days. Only three margins change, all in unit F and all involving caller 5722. The reviewer @DenisSergeevitch independently identified the type-name problem and the limited leverage of the recording comparison.

## Which recordings made the comparison?

[T-2736](../../theories/current/vocal-preferences.md) found that an animal's type mix stays closer to its earlier mix than to an average unit mate's. Shared recording dates still allow one caller to be on different recordings from another. This check compares two possible identity assignments for the same pair and two dates at least two calendar years apart. Each candidate uses the same set of recordings as its rival within each date in the shared arm. Each recording gets equal weight. In the full-day arm each candidate uses its own complete set of joined recordings on those dates.

| Type rule and recording coverage | Comparisons | Dates | Pairs | Own distance | Swapped distance | Advantage | Wins / ties / misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen, affected by literal type names, shared recordings | 19 | 14 | 6 | .20717 | .43294 | +.22577 | 8 / 9 / 2 |
| Frozen, affected by literal type names, all recordings on the same cases | 19 | 14 | 6 | .19872 | .42450 | +.22577 | 8 / 9 / 2 |
| Frozen, affected by literal type names, all recordings on every eligible case | 25 | 16 | 7 | .22032 | .43393 | +.21361 | 12 / 9 / 4 |
| Corrected names, shared recordings | 22 | 17 | 8 | .30870 | .58305 | +.27434 | 14 / 6 / 2 |
| Corrected names, all recordings on the same cases | 22 | 17 | 8 | .29702 | .58695 | +.28993 | 14 / 6 / 2 |
| Corrected names, all recordings on every eligible case | 30 | 19 | 9 | .31781 | .57395 | +.25614 | 20 / 6 / 4 |
| After scoring, S01 types on shared recordings | 22 | 17 | 8 | .32991 | .59568 | +.26577 | 14 / 5 / 3 |
| After scoring, S01 types on all recordings on the same cases | 22 | 17 | 8 | .31491 | .59652 | +.28160 | 14 / 5 / 3 |
| After scoring, S01 types on all recordings on every eligible case | 30 | 19 | 9 | .33551 | .58310 | +.24759 | 20 / 5 / 5 |

The programme reconstructs the parent analysis roster of 1,260 classified calls in 71 caller-date cells on 35 dates. Those cells give 30 pair-by-date-pair opportunities. The frozen join removes four calls as same-day repeated interval vectors and 452 whose type names fail a literal string match between the releases. All other join checks pass for the remaining 804. Five opportunities lack three linked calls per caller in at least one date even before recording matching, and six more fail that requirement on shared recordings. The 19 remaining comparisons span eight caller IDs in F, J and U. Eight comparisons had no calls to remove. Of the 11 that lost calls, only two changed any caller-date type distribution and neither changed the margin. Literal name matching left only two of the 278 otherwise eligible calls from caller 5722. The calls occupy 41 shared-recording instances across the two dates of each comparison, with repeat appearances of the same recording counted once per comparison. Pooling calls within each date on the matched cases instead of weighting its recordings equally gives .20638 versus .43216, also +.22577.

The two frozen misses both involve the same pair in J and the same earlier date, with different later dates. Each gives own .68301 versus swapped .50000. The mean advantage is +.19257 in F (3 cases), +.48475 in J (13 cases), and .00000 in U (3 cases). One date takes part in 9 of 19 comparisons and the largest share for any date is one-third of the total case weight. Omitting a date gives advantages +.16158 to +.33866, omitting an individual +.06419 to +.33866 and omitting a unit +.09628 to +.33866. These are influence ranges. The comparisons reuse dates, tapes and animals.

The planned five-click check retains the same cases, with own .20556 versus swapped .43133, again +.22577. The parent-only type sensitivity uses S82R for recording metadata and keeps every other agreement screen. It restores the 452 calls and adds three shared-recording cases while preserving all five-click scores. In this check shared support changes the margin in three of 22 comparisons and reduces the aggregate by .01584. All single-date, caller and unit omissions retain positive shared margins, with minima +.20948, +.12491 and +.19268 respectively.

## Type-name correction and recording coverage

After review we reconciled nine exact pairs of names, counted after the duplicate screen. The mapping is from the S01 type to the last S82R ELKI2name token. The corrected analysis retains the S01 type as the profile label. Date, unit, caller, click count, gaps, recording availability and duplicate checks retain their original rules.

| S01 name | S82R name | Rows restored |
| --- | --- | ---: |
| 4D | 1+3D | 190 |
| 7D1 | 7D | 116 |
| 6i | 61 | 37 |
| 7i | 7I | 29 |
| 8i | 8I | 27 |
| 9i | 9I | 19 |
| 10i | 10I | 8 |
| 6R | 62 | 3 |
| 1+32 | 1+31 | 1 |

The nine aliases restore 430 rows. The remaining 22 label disagreements stay excluded, including 19 marked NOISE or Noise in S82R. Four duplicate rows also stay excluded. The corrected roster has 1,234 linked calls. Eight of 30 full-day comparisons lack sufficient shared support. Of the 22 retained cases, eight had no calls to remove, 14 lost calls and five changed at least one profile. In two of those five the own and swapped distances moved equally, leaving three cases with changed margins. All three are in F and involve caller 5722. The margins move from +.77795 to +.71854, +.31354 to +.31980 and +.46019 to +.19855, from all recordings to shared ones. The unit F mean falls from +.38476 to +.33798. Means in J and U stay at +.43489 and +.05016. The corrected shared margin stays positive across single-date, single-caller and single-unit omissions, with respective minima +.21826, +.12938 and +.19407.

The positive average describes these reused catalogue assignments. The 19-case frozen result remains visible as an analysis affected by literal type matching. The 22-case corrected comparison has little leverage to distinguish identity from differences in recording opportunities. The two releases describe the same historical events. Shared recording identity alone cannot establish comparable activity, age, independent caller localization, opportunities during unrecorded time or who was present and silent. A next comparison would use independently localized, age-matched unit mates observed in the same activity on different encounters. No discovery or progress criterion changes.

## Replay

Use Python 3.11 and openpyxl 3.1 with the original [S01 CSV](../../SOURCES.md#s01-dominica-dialogues) and [S82R workbook](../../SOURCES.md#s82r-recording-identifiers) outside the repository. The scripts verify both SHA-256 digests from the plan. The CSV supplies classifications and caller cells. The workbook supplies recording IDs and the join checks. Credit Sharma et al., Project CETI, Gero, the Dominica Sperm Whale Project, and Diamant et al. Only aggregate results are published.

```sh
python -I experiments/recheck-returning-caller-recordings/score.py DominicaCodas.csv Results.xlsx --crosswalk
python -I experiments/recheck-returning-caller-recordings/check.py DominicaCodas.csv Results.xlsx --crosswalk
python -I experiments/recheck-returning-caller-recordings/score.py DominicaCodas.csv Results.xlsx
python -I experiments/recheck-returning-caller-recordings/check.py DominicaCodas.csv Results.xlsx
python -I experiments/recheck-returning-caller-recordings/score.py DominicaCodas.csv Results.xlsx --s01-types
python -I experiments/recheck-returning-caller-recordings/check.py DominicaCodas.csv Results.xlsx --s01-types
```

Substitute local input paths. The scorer prints JSON. For local inspection add `--cases` and a private output path to record every miss and abstention. The independent scorer derives the panel, joins and pairs separately and uses rational profile weights and the Bhattacharyya coefficient for the Hellinger calculation. It reproduced 30 opportunities in each mode, their eligibility and per-case scores, and the weighted summaries, with maximum discrepancy about 2.3 × 10⁻¹⁶. Both implementations use openpyxl for cell access.
