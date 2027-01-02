# Two additional dual credits lower the global error range by one

With one intact view per disputed event, the two additional 5726/5759 pairs on 1 April 2015 reduce the late panel from 192 to 190 retained 5R1 rows. The [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510) conclusion survives. **Local performance after refitting still changes sign across source choices. Global suggestions produce more errors than correct assignments in every history.** Neither timing nor catalogue agreement establishes which animal called.

## Keeping one view

For each candidate event keep its selected row's name and intervals together. Frozen templates retain the original history, including both disputed views. Refits remove the discarded row from all later histories and update after each whole day. Local templates use the supplied unit. Global templates combine units. Each right and wrong column gives separate count extrema. The margin is computed within each history as correct minus wrong.

| History | Scope | Eight pairs, right / wrong | Ten pairs, right / wrong | Ten pairs, holds | Ten pairs, margin |
|---|---|---:|---:|---:|---:|
| Frozen | Local | 3 / 4–5 | 3 / 4–5 | 182–183 | −2 to −1 |
| Frozen | Global | 1 / 16 | 1 / 15 | 174 | −14 |
| Refit | Local | 3–10 / 3–12 | 3–10 / 3–12 | 174–184 | −8 to +6 |
| Refit | Global | 1–5 / 15–23 | 1–5 / 14–22 | 166–174 | −21 to −10 |

Of 1,024 local refits, 188 give more correct assignments, 104 tie and 732 give more errors. The eight-pair counts were 54, 18 and 184 across 256 histories. The counts describe enumerated possibilities. No probabilities are assigned.

## When neither source can be chosen

Withhold all disputed events, leaving 180 rows. Frozen local results are 3 right, 4 wrong and 173 holds. Frozen global results are 1 right, 14 wrong and 165 holds. Refitting gives **7 right, 3 wrong and 170 holds locally** and **1 right, 15 wrong and 164 holds globally**. The eight-event refits gave 8 / 3 and 1 / 16 on 184 rows. Discarded events are outside the hold counts.

Allow either view or neither separately per event. Among 59,049 refits on 180–190 rows, local margins range from −10 to +7, with 16,110 positive, 9,594 zero and 33,345 negative. Global margins range from −21 to −7. Retained rows and template availability vary together. Other source errors and dependence within dates remain possible. This is a sensitivity analysis of existing rows.

## External replay

The original publication was [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510), merged at 2794acc8757280c7b642428a311730963e8f1053. Its [pairlabels report](https://github.com/DenisSergeevitch/whales2human/blob/2794acc8757280c7b642428a311730963e8f1053/experiments/id-pairlabels.md) contains the original eight-pair comparison. [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) supplied the candidate links. Its interval substitution does not enumerate intact row selections.

Run from a checkout containing these scripts and the archived #2510 inputs. Use Python 3.11 with the standard library only. Place [S01](../SOURCES.md#s01-dominica-dialogues) at `../inputs/S01/DominicaCodas.csv`, [S19A](../SOURCES.md#s19a-retagged-deployment) at `../inputs/S19A/retagged.csv` and the [pinned #3074 CSV](https://github.com/lemonleks/whales2human/blob/62225543d3c77d654e315952f20748811cf00e5d/tools/coda-pairs.csv) at `../inputs/coda-pairs-62225543.csv`. The script checks SHA-256 for all three and uses the original reciprocal linkage code verified against #2510. It checks all 183 rows of the earlier histogram and all four results withholding both views. No S58B or S24G input is needed for this narrower replay.

```sh
python3 -IB experiments/id_bandnull_oneview.py ../inputs ../inputs/coda-pairs-62225543.csv
python3 -IB experiments/id_bandnull_oneview_summary.py
git diff --exit-code -- experiments/id-bandnull-oneview.csv experiments/id-bandnull-oneview-summary.csv
```

[Plan](id-bandnull-oneview-plan.md) · [Enumeration](id_bandnull_oneview.py) · [Summary code](id_bandnull_oneview_summary.py) · [Joint counts by scope](id-bandnull-oneview.csv) · [Bounds](id-bandnull-oneview-summary.csv). Credit to DSWP, Sharma et al., Assayag et al. and @lemonleks.
