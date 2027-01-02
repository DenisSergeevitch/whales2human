# Recorded unit is an assumption for 2,415 unnamed calls

[Plan d78e693c92](id-contextunit-plan.md) · [Code](id_contextunit.py) · [Counts](id-contextunit.txt) · [Day and unit coverage](id-contextunit-days.csv)

**Zero independently verified source units** among the 2,415 S24G calls with WhaleID zero. These span 51 dates and nine units. The same-unit limits in calfbounds remain conditional. The audit cannot estimate a misassignment rate.

The [local source notes](../SOURCES.md#s24g-identity-cues) credit the Dominica Sperm Whale Project and Gero, Whitehead and Rendell. The [caller screen](caller-truth-screen.md) documents photographed presence plus acoustic size for individual assignments. Neither the workbook nor local descriptions provide an auditable per-call rule or source localization for assigning unnamed calls when several units are possible. A follow-up check of [the original field methods and individual assignment procedure, sections 2.1 and 2.2.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4736920/) and [supplement, Assigning Codas to Individuals](https://pmc-oa-opendata.s3.amazonaws.com/PMC4736920.1/rsos150372supp1.docx) found that social units were defined from multiyear associations. Individual attribution used pulse intervals from photographed whales and comparisons among animals present. Neither document provides an independent source fix for these unnamed rows. The supplement matches the SHA-256 in [S24G](../SOURCES.md#s24g-identity-cues). [S01 methods](../SOURCES.md#s01-dominica-dialogues) mention directional and acoustic evidence generally. No per-event evidence here establishes those checks on these unnamed records.

All 2,415 have unique timing matches to S01. Four ambiguous rows elsewhere were excluded. The 1,787 numerical mismatches across all unique links reflect different codebooks. Workbook units 1–9 consistently map to A, D, F, J, N, R, T, U, V. As previously found, 2,331 remain unnamed and 84 have S01 labels. A post hoc roster check of these 84 gives two qualified labels and 82 four-digit labels, of which 29 have matching roster units and 53 lack a unique roster entry. Both catalogues reuse recordings and annotations.

## Presence evidence

We used [Konrad et al. photographs](../SOURCES.md#s1663b-dominica-photographs) and [roster linkage](unit-drift/association.py). Of 6,583 eligible photo rows on all workbook dates, 1,927 lacked a unique unit. Counts below are unnamed calls exposed to each condition, with distinct dates in parentheses. A day can contribute to several categories.

| Condition | Separate F and U | F and U combined |
|---|---:|---:|
| Multiple units in S24G that day |467 (6)|464 (5)|
| Only recorded unit in mapped photos |1,311 (27)|1,339 (31)|
| Recorded and other units |1,003 (22)|975 (18)|
| Only other units |46 (2)|46 (2)|
| No mapped photo evidence |55 (2)|55 (2)|
| Any mixed photo cluster that day |290 (8)|124 (5)|
| No same-unit four-digit peer that day |2,123 (42)|2,123 (42)|

Eleven dated photo clusters include multiple units, seven after grouping F and U. Even a cluster does not timestamp a coda. Absence from the roster or a photograph does not exclude an animal. No estimate here confirms simultaneous calling. Independent per-call localization to tracked individuals with documented membership would test the restriction.

Run twice from the repository root with the local input directory to check the aggregate outputs.

```sh
../inputs/env/bin/python -IB experiments/id_contextunit.py ../inputs | diff - experiments/id-contextunit.txt
git diff --exit-code -- experiments/id-contextunit-days.csv
```
