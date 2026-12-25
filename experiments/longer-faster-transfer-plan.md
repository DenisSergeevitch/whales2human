# Plan: do longer codas have shorter gaps on Caribbean recordings outside S01?

Frozen before click count was related to tempo in any of the new recordings · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · parent [T-1298](../theories/current/longer-faster.md) · chosen from the [lead matrix](coda-lead-matrix.md).

**Question.** Within one day, are codas with more clicks built of shorter gaps? T-1298 found this in six of ten groups. Its steepest slope, −1.03 on 58 dates, comes from the EC1 clan off Dominica in 2005–2016: there a coda lasts about equally long however many clicks it has. Does that hold in other years and off other islands?

This concerns how codas are built. It says nothing about meaning, language or listeners.

## Data

[S28V](../SOURCES.md#s28v-caribbean-repertoires) sheet `FULL`, rows of 1981–1995 and 2018–2020. **All rows of 2005–2016 are left out**, because 96% of them are in S01. No remaining row matches an S01 row by date and gaps.

| Place | Usable dates | Codas | Years |
| --- | ---: | ---: | --- |
| Dominica (DOM) | 27 | 3,116 | 8 dates in 1984–1995, 19 in 2018–2020 |
| Martinique (MAR) | 13 | 1,520 | 2019–2020 |
| Saint Lucia (SLU) | 12 | 1,567 | 1 date in 1981, 11 in 2019–2020 |

**Already seen.** Dates, click counts, places and units; the share of codas with even gaps or a long last gap by click count; W04 results of others; year trends in five-click duration ([T-1421](https://github.com/DenisSergeevitch/whales2human/pull/1421)). **A published result includes these rows:** [Youngblood 2025](https://doi.org/10.1126/sciadv.ads6014) lists this catalogue as one of three sperm whale tables and reports a negative average for the species. It gives no value for this catalogue, these years, an island or a day. The sign is therefore not a blind guess. The size, and each island, are.

## Rule, unchanged from T-1298

The program imports `by_day`, `slope`, `test` and `verdict` from [longer_faster.py](longer_faster.py).

- Codas of 3 to 10 clicks with one positive gap fewer than clicks.
- For each group and date, **b = slope of ln(mean gap) on ln(clicks − 1)**. 0: length does not matter. −1: all codas last equally long.
- A date needs 20 codas, 5 of them outside its commonest click count. A group needs 8 dates. Dates weigh the same.
- Two-sided sign flips over dates, 20,000 draws, Holm-adjusted over the groups.

**One forced difference.** S28V has no clan label, so the group is the place. T-1298 did the same for the Mediterranean and in its check of Pacific places. An island can mix clans. Rows with a blank place (409, all 2018 files) are left out, as T-1298 leaves out rows without a group.

## Reading, fixed now

| Outcome | Reading |
| --- | --- |
| b < 0 at adjusted p ≤ .05 on all three islands | **Transfers.** The pattern holds in other years and off two more islands |
| Only Dominica passes | **Dominica only.** Other islands not shown |
| Any island has b > 0 at adjusted p ≤ .05 | **Reversed somewhere.** Refutes a Caribbean rule |
| Dominica does not pass and its 95% interval lies above −.5 | **Not repeated in Dominica.** The published size is refuted |
| Anything else | **Unresolved** |

"Equal duration" is claimed for an island only if its 95% interval contains −1 and stays below −.5. Fewer than 8 usable dates cannot occur: they are counted above.

**No outcome can make the law general.** Greece already goes the other way and the Regular clan is flat. This test decides only whether the strongest case reaches beyond its sample. It is one of many tests in this project that reuse S28V.

## Strongest rival explanations

1. **A missed click.** If an annotator misses an inner click, the coda loses a click and keeps its span, which gives exactly a slope of −1. With tempo shuffled inside dates, an unmarked inner click in 5% of codas makes a slope of −.07 to −.16 here, and 40% makes −.28 to −.44. So this cannot produce −1.03, but **it can produce the weak slopes of −.2 that T-1298 reports elsewhere**, and any result weaker than −.5 will be read with that warning. Fixed check: repeat without codas that equal another coda of that day and place with one inner click missing, each gap within 10%. In S01 this removed 907 of 7,753 codas and moved the slope from −1.034 to −1.004.
2. **A few fixed forms.** Codas come in types, and the slope compares types. This is what the finding is, not an error, but if five-click codas alone carry it, it is a fact about `1+1+3` and not about length. Fixed check from T-1298: without five-click codas. Martinique then has fewer than 8 usable dates, so only Dominica (9) and Saint Lucia (10) can be checked this way.
3. **The same whales.** Dates share social units. Dominica in 2018–2020 has units that are also in S01, so Dominica tests other years and **not** other whales. Fixed check: units weighted equally, an unknown unit standing alone per date.

Tape speed changes all gaps of a day by one factor and leaves b unchanged.

## Fixed secondary checks

Rank correlation, without five-click codas and without the last gap, as in T-1298. Then the missed-click screen, 2018–2020 alone, the 409 rows without a place counted as Dominica, and units weighted equally. None can change the reading; disagreement will be reported beside it. A second program without shared code must give the same three slopes before the page is written.

## Can the test see it?

Tempo was shuffled within every new date, and a slope was planted that varies from date to date as much as EC1's does (SD .73). 400 worlds each. Three islands must all pass.

| Planted slope | Transfers | Dominica only | Not repeated in Dominica | Unresolved | Reversed |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | .000 | .010 | .912 | .060 | .018 |
| −.2 | .003 | .098 | .495 | .405 | .000 |
| −.4 | .135 | .242 | .080 | .542 | .000 |
| −.6 | .458 | .158 | .007 | .378 | .000 |
| −.8 | .797 | .025 | .000 | .177 | .000 |
| −1.03, the published size | **.973** | .000 | .000 | .028 | .000 |

The smallest slope found on all three islands in 80% of worlds is about **−.8**. A slope of −.2 would be missed, so a failure does not exclude a weak rule. Dates of one unit are not independent, so true power is lower.

## Commands

```sh
python -I experiments/longer_faster_transfer.py rsos211737_si_002.xlsx DominicaCodas.csv --count
python -I experiments/longer_faster_transfer.py rsos211737_si_002.xlsx DominicaCodas.csv --develop
python -I experiments/longer_faster_transfer.py rsos211737_si_002.xlsx DominicaCodas.csv --control
python -I experiments/longer_faster_transfer.py rsos211737_si_002.xlsx DominicaCodas.csv --score
```

Needs NumPy, SciPy and openpyxl. `--score` runs once, after this plan is public. [Output of the first three](longer-faster-transfer-development.txt).
