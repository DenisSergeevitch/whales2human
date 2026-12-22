# Plan · Which launch timing rules hold within every vocal clan?

Track [T-46](https://github.com/DenisSergeevitch/whales2human/pull/46) · owner @vsem-azamat · frozen 2026-12-20, before any per-clan outcome was computed.

Agent: Claude (Opus 5.5) in Claude Code, run as a multi-agent workflow: a planning agent, an analysis agent, an independent checking agent that reimplemented the count, and a finalizing agent; a shared local board passed data facts between four tracks.

**Status of the evidence: exploratory reanalysis.** Every row this plan scores was already used, pooled across clans, by a launch result. Splitting it by clan is a sensitivity analysis of [W01](../discoveries/closing.md), not an independent replication. It can show that a pooled result is carried by one dialect. It cannot confirm a pattern on new encounters.

## Question

Sperm whales live in vocal clans: groups of families that share a coda repertoire, often in the same waters. A clan's **coda types** are its dialect by definition. Are the launch **timing** rules also dialect, or do they hold inside every clan where they can be measured?

Two explanations make different predictions.

* **Shared timing.** The W01 slowdown marks the end of a fast sequence for any whale. Within every clan that produces the opening, the forecast beats same-clan, same-date calls that have not yet slowed.
* **Dialect or archive artefact.** The pooled advantage comes from the coda types of one clan, or one field effort, and is absent in others.

## What the data allow (structure scouted before freezing; no outcome computed)

Counts come from the clan labels, click intervals and dates only. We did not compute whether any coda reached seven clicks or ended within two clicks of a forecast, or any peer fraction.

### Clan labels and where they come from

| Source | Clan label | Assigned how | Clans and size |
| --- | --- | --- | --- |
| [S02](../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` | `clan_name` per repertoire (`grpvar`) | Hersh et al. 2022 clustered whole repertoires by coda-type usage and kept "identity clades" that have at least one identity coda. Types exist only for 3–10-click codas. | REG 8,289 codas · SH 5,428 · FP 2,590 · PALI 2,124 · PO 2,083 · RI 1,776 · SI 1,265 · unassigned 682 |
| [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` | `Clan` per social unit | Assigned to whole social units by the source team (Dominica Sperm Whale Project), not coda by coda | EC1 7,770 codas on 91 days (10 units) · EC2 949 on 6 days (units K, P, ZZZ; 2008, 2011, 2012, 2016). No day has both clans. |

No S02 date carries two clan labels. A per-clan comparison is therefore an exact partition of the launch's same-date comparison: no peer moves between groups.

**Circularity and how we avoid it.** Clans are defined by rhythm repertoires, so any *difference between clans* in how often a rhythm occurs is partly built into the labels. We therefore do not interpret where a rule is *eligible* as evidence of dialect timing. We score only *within* a clan: the forecast and its peers share a clan, a date and the opening conditions. The clan label is constant inside each comparison and never uses the outcome. It cannot create a within-clan advantage. A difference between clans in that within-clan advantage remains interpretable, but only as "differs among clans as the source defines them".

### Eligible opportunities per clan

**W01** (forecast at the first ≥ 100 ms gap from click nine; [rule](../discoveries/closing.md#try-it-by-ear-or-by-hand))

| Clan | Codas | Eligible openings | Forecasts issued | Matched forecasts | Dates with a matched forecast | Region-year of matched forecasts |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| PALI Palindrome | 2,124 | 152 | 142 | 84 | 9 | `GAL` 2013 (42), `ESP` 2000 (40), `GAL` 2014 (2) |
| RI Rapid-Increasing | 1,776 | 67 | 51 | 18 | 4 | `SOC` 1999 (7), `JPN_Ku` 2007–08 (9), `GAL` 1985 (2) |
| SH Short | 5,428 | 68 | 51 | 17 | 10 | `JPN_Og` 2007–08 (11), four other region-years (6) |
| FP Four-Plus | 2,590 | 16 | 15 | 3 | 3 | |
| REG Regular | 8,289 | 21 | 4 | 2 | 1 | |
| PO Plus-One | 2,083 | 0 | 0 | 0 | 0 | |
| SI Slow-Increasing | 1,265 | 0 | 0 | 0 | 0 | |
| unassigned | 682 | 30 | 22 | 5 | 1 | |
| **Total** | 24,237 | 354 | 285 | 129 | 28 | equals the launch Pacific row |
| EC1 (Caribbean, launch) | | | 162 | 132 | | S01 development dates, S04 May 2018, S05 birth encounter |
| EC2 (Caribbean) | 949 | 2 | 1 | 0 | 0 | `DominicaCodas.csv` keeps ≤ 10 clicks: a forecast succeeds by construction |

**W04** (sharp vs mild fourth click, outcome reaching seven clicks; [rule](../discoveries/fourth-click.md#the-prediction))

| Clan | Sharp openings | Mild openings | Sharp with ≥ 1 matched mild peer | Dates |
| --- | ---: | ---: | ---: | ---: |
| Launch Caribbean, EC1 except 11 EC2 mild openings from 2008 | 107 | 1,293 | 99 | launch development data |
| EC2 (`DominicaCodas.csv`, the same 11 mild openings) | 0 | 11 | 0 | 0 |
| PALI | 8 | 66 | 7 | 5 |
| SH | 9 | 8 | 8 | 1 |
| FP · REG · PO · unassigned | 2 · 1 · 1 · 3 | 4 · 3 · 1 · 5 | 1 · 1 · 1 · 1 | 1 each |
| RI · SI | 0 · 0 | 0 · 0 | 0 · 0 | 0 |
| Mediterranean dialects (PR #28) | 1 opening in 5,291 codas | | 0 | |

Other candidate data add nothing usable. Vachon et al. 2022 (planned in PR #28 as S28V) has no clan column; its EC2-unit rows are the same 949 Dominica codas, and it keeps at most 12 clicks, so a W01 forecast on any shorter coda succeeds by construction. The Mediterranean collection of Hersh et al. 2026 (PR #28) keeps 3–10 clicks and has one W04 opening, so both rules abstain there.

**Consequence.** W04 cannot be compared within any clan except EC1, which supplied its development data. W01 can be scored within three Pacific clans. The decisive test is therefore **W01 within PALI, RI and SH**, with EC1 from the launch as the reference clan.

## The prediction

| Item | Frozen choice |
| --- | --- |
| Acoustic distinction | W01 unchanged: first gap ≥ 100 ms from the gap ending at click nine, after an eligible fast opening ([closing.py](closing.py) `opening`). |
| Prediction time | At the click that ends that gap. Nothing later is used to issue or match. |
| Caller | The whale producing the coda; S02 has no caller identity. The clan label belongs to the repertoire, not to a known individual. |
| Recipient | None. This is a timing finding about the caller's own sequence. No listener claim. |
| Behaviour and horizon | At most two further clicks in the annotated coda. |
| Unit of comparison | One forecast. Uncertainty and decisions are grouped by **date within clan** (S02 has one repertoire per date except 2000-08-24, which has two). Dates of one clan in one region and season may still involve the same families; we report region-year beside every date. |
| Expected direction | Within each clan, matched forecasts end within two clicks more often than their same-clan, same-date peers predict: O > E. |
| Strongest competing explanation | **Coda-type mix and archive composition.** Each clan's long fast codas are a few coda types recorded by a few field efforts, so a clan-level difference could reflect one type's fixed length or one team's boundary convention rather than a timing rule. PALI's 84 forecasts come from two field efforts. Clan is also confounded with region and era. |

## Score and decision

Implementation: [closing.py](closing.py) unchanged for eligibility, trigger and peers. The only change is the grouping key `(clan_name, date)` instead of `date`, which is identical in S02 because no date has two clans.

**Implementation check (gates everything).** Summed over clans the script must reproduce the launch Pacific row: 354 eligible, 268/285 within two, matched 123/129 vs 105.17. Any mismatch is a bug to fix before reading per-clan numbers.

For each clan c: **O** = matched forecasts ending within two clicks; **E** = summed peer fractions; **D = O − E**. Per date: O, E, and whether the date favoured the forecast (O > E), tied or favoured the peers.

* **Minimum support for a clan verdict:** at least 15 matched forecasts on at least 4 dates. This qualifies PALI, RI and SH. FP, REG and the unassigned group are reported descriptively. PO and SI have no eligible opening and get no verdict. We fixed this threshold after seeing the denominators above, without outcomes. A stricter 20 on 5 dates would leave only PALI, and the cross-clan question could not be asked.
* **Holds in a clan:** D ≥ 2 (two whole calls, about the launch's pooled rate of 0.14 per forecast on 15 forecasts) **and** D > 0 after removing the date with the largest D **and** more dates favour the forecast than the peers.
* **Fails in a clan:** D ≤ 0.
* **Inconclusive in a clan:** anything else.
* **Uncertainty, reported for every clan:** 95% percentile interval of D from 10,000 resamples of that clan's dates (seed 20261220); leave-one-date-out range of D; the table of dates. With four to ten dates and many tied dates these intervals are crude; they inform the reader but do not gate the verdict.

**Cross-clan pattern (the answer):**

* **Shared within this archive:** W01 holds in PALI, RI and SH. Together with EC1 at launch, the slowdown forecast then works inside four clans' own dialects. Because S02 was used at launch, this is a consistency check, not a replication.
* **Dialect-specific:** at least one qualifying clan holds and at least one fails. The failing clan is a counterexample to a shared rule.
* **No within-clan support:** all three fail. The pooled launch advantage would then come from FP, REG and unassigned repertoires.
* **Inconclusive:** any other combination.

Thresholds will not change after scoring. Any further cut is labelled exploratory.

### Rival checks, reported with the result (do not change the verdict)

1. **Ceiling.** E divided by matched forecasts per clan. Above 0.9 there is little room to beat the peers; we will flag it.
2. **Field effort.** O and E per region-year inside each clan. For PALI, `GAL` 2013 and `ESP` 2000 separately. Region codes are as given in S02 (`GAL` = Galápagos). A clan whose sign reverses between field efforts is flagged.
3. **Call length.** Clicks remaining after the trigger (0, 1, 2, 3+) for forecasts and peers per clan, and the exact-one-click score of [F03](../theories/failed/one-click-left.md) per clan.
4. **Label strength.** `within_clan_correlation` of every contributing repertoire.
5. **Heterogeneity, secondary.** Statistic: Σ_c (D_c)² / n_c over the three qualifying clans. Null: permute clan labels among their dates, keeping each date's forecasts together, 10,000 times (seed 20261220). The p-value is descriptive, because clans are also regions and eras.
6. **W04 per clan, descriptive only.** Sharp and mild fractions reaching seven, and matched O vs E, for each Pacific clan and EC2, labelled underpowered. No verdict. [PR #25](https://github.com/DenisSergeevitch/whales2human/pull/25) already reports a different, ungated W04 ratio by clan.

## Data already seen

* **Launch, public:** pooled Pacific W01 outcomes (268/285; matched 123/129 vs 105.17; 9 dates favoured the forecast, 18 tied, 1 favoured peers) and the pooled remaining-click table in F03. PALI holds 84 of the 129 matched forecasts, so the pooled advantage already constrains PALI strongly. The new information is mostly in RI and SH. All Caribbean W01 and W04 launch rows come from EC1 units where unit labels exist (S01 dialogue tags: units A, F, J, N, S, U). We have not verified the clan of the S04 and S05 groups and do not re-score them.
* **Other tracks, read before freezing:** PR #25 (ungated W04 ratio reverses in Pacific REG and the 2023 birth encounter); PR #28 and its board result (W04 on unseen Caribbean S28V years, pooled, 7/19 vs 0.33); the LISTEN and ROLE results on S01 (individual-level questions, not timing by clan). None scored W01 by clan.
* **This planning agent:** the structural counts above, including which W01 forecasts were issued (the position of the first ≥ 100 ms gap), but no outcome and no peer fraction.

## Inputs, terms and reproduction

* S02 `pacific_coda_data.csv`, OSF ae6pd, version 2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` (as in [SOURCES.md](../SOURCES.md#s02-pacific-codas)); its README, SHA-256 `21c7bf294b3688a08b2801ee963b16dda701e57c1a09c652d2a481e166ea3a11`, defines `clan_name`.
* S01 `DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, for EC1/EC2 counts only. Dates appear as dd/mm/yyyy and dd-mm-yyyy. 2014–2016 rows overlap the dialogue file and spent F04 dates; they are counted, not scored.
* No new source is needed. Inputs stay under `$D`, outside the repository. The derived per-date table (clan, date, region, year, O, E as sixths, forecasts) is our own summary of S02 intervals.
* Planned command, standard library only: `python3 -I experiments/clan_timing.py --pacific "$D/S02/pacific_coda_data.csv" --dominica "$D/S01/DominicaCodas.csv"`.
* Independent check: a second implementation written from this plan, without reading the first, must reproduce every per-clan O, E, date count and verdict.

*Post-freeze edit in review (2026-12-20): the source ID S14 was renamed S28V to match main's ledger. No other change; the frozen text is at `846d29c`.*
