# 973 ten-second windows pointed to 167 distinct pressure signals

**None of the 254 earliest eligible decisions preceded a signal by ten seconds or less.** About two positives would be expected at the pooled rate. Taking another decision every second instead gave 973 positive windows. They shared just 167 signals, one per visit, or 5.83 windows per signal. The [registered threshold](https://github.com/eugeneasib/whales2human/blob/9aadb5988113b9a84a0d34da7288ec380f619ae7/experiments/departure-support/plan.md) of two held after every specified deletion.

@eugeneasib with OpenAI Codex · exploratory study design · [code](check.py) · [tag counts and sensitivity checks](result.txt)

## What is one opportunity?

Start with pressure alone on all 27 deployments, including those with no listed codas. A visit starts with five consecutive one-second medians at ≤5 m. Another visit requires five seconds above 10 m depth or a break in observation. A first pressure signal requires an increase of ≥1.5 m in three seconds with every step ≥0.2 m. This is a coarse proxy for downward movement. Waves, changes in posture and shallow excursions could produce it. A missed signal leaves the actual movement uncertain.

Of 272 visits, 268 lasted at least 60 seconds. On 263 we found a full minute at ≤5 m and on 254 that minute ended before any pressure signal. All 254 also had a decision with a final ten-second depth range ≤1 m and ten further observed seconds. The latter check cost zero whole visits. Read the counts cumulatively. A visit can supply many eligible decisions or none.

| Pressure sample | Eligible visits | Decisions | Positive windows | Distinct signals | Windows per signal |
|---|---:|---:|---:|---:|---:|
| All 14 dates | 254 | 124,414 | 973 | 167 | 5.83 |
| Seven W02 dates | 179 | 86,441 | 674 | 116 | 5.81 |
| Other seven dates | 75 | 37,973 | 299 | 51 | 5.86 |
| Exclude presumed young | 243 | 116,866 | 953 | 163 | 5.85 |
| Require observed deeper water before entry | 241 | 121,192 | 920 | 157 | 5.86 |

- **Timing.** For 183 positive windows the signal used at least one bin already observed by the decision. The other 790 used only later bins and still represented all 167 signals. Of 254 eligible visits, 87 had no qualifying window with a signal and 130 had multiple such windows.
- **Clustering.** The ratio ranged from 5.65 to 5.90 leaving out each of 11 blocks of nearby dates, and from 5.60 to 6.00 omitting each of 18 possible wearer groups. Unresolved wearers are treated as separate tags. All dates have been used before. An encounter can involve several visits or tags.
- **Implication.** A fixed decision at the earliest qualifying minute gives no positive example at this horizon. Repeated decisions may capture later movement. Evaluate them by visit and held-out date, and report how often forecasts point to the same event.

**Base rate, after [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3912#issuecomment-8122753017).** We recomputed an illustrative comparison from the 27 printed tag rows. Across all decisions, p = 973/124,414 = 0.782%. With 254 independent opportunities at that same rate, the expected count is 254p = 1.99 and the probability of zero is (1 − p)²⁵⁴ = 0.136. Using each tag’s rate and multiplying the zero probabilities over tags gives 2.10 expected and 0.121 for zero. The repeated windows overlap, visits cluster, and the earliest decisions need not have the pooled rate. This post hoc calculation explains why zero alone is weak evidence for a distinct early phase. It is not a significance test.

## Listing coverage at the earliest decision

Only after fixing pressure opportunities did we look for a listed onset in the preceding minute. S01 covered 22 tag identifiers and S19A covered 23. Of 254 decisions, 24 had an onset in both, 191 in neither despite both recorders being represented in the tables, and seven had the join withheld after the 078c skip. Another five had only an S19A recorder entry, one with an onset. The other 27 lacked a recorder entry in either table. We kept the common pressure and coda time on 091a and subtracted 7446.3355 seconds from 133a in S01.

These tables reuse observations. Missing marks cannot establish silence, and a listed onset does not identify a sender or establish hearing. We made no comparison of movement after marked and unmarked minutes. This leaves the prediction about another whale's coda for new encounters.

## Inputs and replay

Credit the Dominica Sperm Whale Project for fieldwork. Keep originals outside the repository.

- [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), CC BY 4.0. Use p and fs from the 27 [pinned MAT files](../behaviour-labels/inputs.sha256), including the two sampled at 12.5 Hz. We aggregate and mask the pressure records using [S1821W wear estimates](../behaviour-labels/deployments.csv) by @yesetsissenov and the [project fault and end tables](../../tools/s06.md). Possible wearer exclusions use [@vectorvp's comparison](../tag-names/names.txt).
- [S01 dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), Sharma et al. (2024), Project CETI. [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), Assayag, Gero, Paradise and Diamant (2026). Separate dataset licenses unclear. Counts only.

Run with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the repository root. Set `D` to the external data directory and `R` to the [pinned project tree](https://github.com/DenisSergeevitch/whales2human/tree/201be8534aa2094f9a4818a552efc3858b634100). The script accepts additional MAT folders if needed. It requires exactly one copy of each file.

```sh
p=experiments/departure-support
python3 -I "$p/check.py" "$R" "$D/S01/sperm-whale-dialogues.csv" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" | diff -u "$p/result.txt" -
```

Codex independently reread the files using scalar second medians, a running count of shallow and deep seconds, and direct look-ahead over valid seconds. All per-tag counts and overlaps between annotation sources agreed. The flat-to-descent control triggered at second 68. Masking the prehistory eliminated eligibility. Duplicating every window doubled raw counts and left visits and distinct signals unchanged.
