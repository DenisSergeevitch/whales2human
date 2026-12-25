# T-46 · Does the ending slowdown beat its peers inside every vocal clan?

**Status: exploratory reanalysis, failed as frozen.** Every row scored here was already used, pooled across clans, by the launch result [W01](../../discoveries/closing.md). Splitting those rows by clan is a sensitivity analysis. It is not a replication. Track [T-46](https://github.com/DenisSergeevitch/whales2human/pull/46) · owner @vsem-azamat.

## The question

Sperm whales live in vocal clans. Families in the same clan share a repertoire of coda types, and clans often meet in the same waters. A clan's coda types are its dialect by definition. We asked whether a timing rule might be shared below the level of type. The rule was W01: in a fast sequence, the first gap of at least 100 ms from click nine onward leaves at most two more clicks.

We froze the test before computing any per-clan outcome ([plan](../../experiments/clan-timing-plan.md), commit `846d29c`). The rule, its trigger and its comparison are W01 unchanged. Each forecast is compared with up to three calls from **the same clan and the same date** that had not yet slowed down at the same click number. Clan labels come from the [Pacific archive of Hersh et al. 2022](../../SOURCES.md#s02-pacific-codas). That archive assigns a whole repertoire to a clan by clustering its coda-type usage. No date in it carries two clan labels.

The plan fixed the following rules in advance.

* **Qualifies:** at least 15 matched forecasts on at least 4 dates. This qualifies Palindrome (PALI), Rapid-Increasing (RI) and Short (SH).
* **Holds:** observed minus expected (D) is at least 2, D stays above zero without the best date, and more dates favour the forecast than the peers.
* **Fails:** D ≤ 0.
* **Shared:** all three clans hold. **Dialect-specific:** at least one holds and one fails. This is a decision label of the plan; when the failing clan's comparator sits near its ceiling (the plan flags expected per forecast above 0.9), the label does not establish a difference between clans.

## What happened

First, the script reproduced the launch Pacific row exactly: 354 eligible, 268/285 within two, and matched 123/129 against 105.17 expected on 28 dates. Splitting by clan gives the following.

| Clan | Eligible | Within two / forecasts | Matched within two | Expected | D | Expected per forecast | Dates up / tied / down | Frozen verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| PALI | 152 | 141 / 142 | 84 / 84 | 74.00 | +10.00 | 0.88 | 3 / 6 / 0 | **holds** |
| RI | 67 | 46 / 51 | 17 / 18 | 17.00 | 0.00 | 0.94 | 0 / 4 / 0 | **fails** |
| SH | 68 | 42 / 51 | 13 / 17 | 5.83 | +7.17 | 0.34 | 4 / 6 / 0 | **holds** |
| FP, descriptive | 16 | 14 / 15 | 2 / 3 | 2.00 | 0.00 | 0.67 | 1 / 1 / 1 | below support |
| REG, descriptive | 21 | 4 / 4 | 2 / 2 | 1.33 | +0.67 | 0.67 | 1 / 0 / 0 | below support |
| Unassigned, descriptive | 30 | 21 / 22 | 5 / 5 | 5.00 | 0.00 | 1.00 | 0 / 1 / 0 | below support |
| PO, SI | 0 | — | — | — | — | — | — | no eligible opening |

**Frozen answer: dialect-specific, a label that here rests on an RI comparator near its ceiling** (expected 17.00 on 18 matched forecasts, 0.94 per forecast, so even 18/18 would give D = +1.00, below the frozen +2 needed to hold), **so it records the frozen decision rule and is not an established difference between clans.** PALI and SH hold. RI fails because the forecast exactly ties its same-clan peers. Thus the frozen prediction that W01 beats its peers inside every measurable clan is **not supported**.

The plan's uncertainty measures were reported but did not gate the verdict. PALI: D +1.67 without its best date, leave-one-date-out range +1.67 to +10.00, and a 95% date bootstrap interval of 0.00 to 26.67. SH: D +4.00 without its best date, and a bootstrap interval of 2.00 to 14.33. RI: every date ties, so every interval is zero.

## Why the failure says little about dialect

Read the RI failure as a lack of room, not as a counterexample. On 17 of the 18 matched RI forecasts, every peer also ended within two clicks, so the forecast could at best tie. Sixteen of them did. Only two RI forecasts differ from their peers, and both come from one date in Galápagos in 1985. One succeeded where all of its matched peers ran on (expected 0). The other was a 13-click call that continued four clicks after the trigger, while all three peers ended. The two cancel. The plan named this ceiling as a rival (expected per forecast above 0.9) but did not let it change the verdict. We keep the verdict and report the reason.

The same ceiling explains much of PALI. Its 40 matched forecasts from 2000 in region `ESP` (offshore eastern tropical Pacific, about 5° S 107° W) score 40/40 against 40.00. Its whole advantage comes from Galápagos in 2013, with 42/42 against 32.00. SH draws all of its advantage from Ogasawara, Japan (`JPN_Og`), in 2007–2008, with 8/11 against 0.83. Its other matched field efforts score 5/6 against 5.00. Outside those two field efforts, the three clans together score 64/66 against 64.00.

| Clan | Field effort (region, year) | Matched within two | Expected |
| --- | --- | ---: | ---: |
| PALI | `ESP` 2000 | 40 / 40 | 40.00 |
| PALI | Galápagos 2013 | 42 / 42 | 32.00 |
| PALI | Galápagos 2014 | 2 / 2 | 2.00 |
| RI | Galápagos 1985 · `SOC` 1999 (Gulf of California, about 27° N 111° W) · `JPN_Ku` 2007 and 2008 (off Japan, about 34° N 136° E) | 17 / 18 | 17.00 |
| SH | Japan (Ogasawara) 2007 and 2008 | 8 / 11 | 0.83 |
| SH | Five other region-years | 5 / 6 | 5.00 |

Region codes are those of S02. Where we add a place name or approximate position, it comes from the archive's latitude and longitude columns.

Three further checks point the same way.

* **No detectable difference between clans, with little power.** The plan's heterogeneity statistic, Σ D²/n over the three clans, is 4.21. Shuffling clan labels among whole dates gives a value at least this large in 28% of 10,000 permutations (p = 0.28). The test has 23 dates in 13 field efforts, most of them tied, so it could miss a real difference. It is not evidence that the clans behave alike. The statistic is descriptive because clans are also regions and eras.
* **Follow-up, post hoc and not in the plan.** We kept only the forecasts where at least one peer ran three or more clicks past the trigger. This choice uses the peers only, never the forecast's outcome. The forecast then wins inside every clan that has such cases: PALI 18/18 against 8.00 (all from Galápagos 2013), SH 9/12 against 0.83, RI 1/1 against 0, FP 1/1 against 0 and REG 1/1 against 0.33. These numbers came from the same rows after the frozen result was seen. They indicate where a future test could have room. They do not rescue the frozen prediction.
* **The exact-one forecast of [F03](one-click-left.md)** splits by clan in the same way. PALI scores 26/84 against 56.17 and RI 6/18 against 11.50. Both are worse than their peers and drive the pooled Pacific reversal of 38/129 against 73.17. SH scores 6/17 against 0.00. In SH, peers almost never end one click after that point, because 11.17 of their 17 expected outcomes continue three or more clicks.

## Counterexamples

Six matched forecasts ran three or more clicks past the trigger. Four come from SH: Ogasawara on 15 October 2007 (16 clicks), 23 September 2008 (17) and 25 September 2008 (23), and region `MID` (about 27° N 173° W) on 22 May 2013 (14). The others are RI from Galápagos on 16 April 1985 (13 clicks) and FP from Galápagos on 10 April 2013 (12). All are long calls. In the three Ogasawara examples, the peers also ran on.

## Rivals we cannot exclude

* **Coda-type mix.** A clan's long, fast calls are a few coda types. The matched RI calls have 9 to 13 clicks, mostly 9 or 10. SH forecasts span 9 to 23 clicks, and 10 of 17 have no type because they exceed 10 clicks. A repertoire with fixed long-call lengths leaves no room for a timing cue. The difference between clans may therefore reflect their coda-length mix rather than a different use of the slowdown. A test restricted to one coda type would need to define type from the full call, which uses the outcome. We did not do that.
* **Recording team and annotation.** Every advantage comes from two field efforts, Galápagos 2013 and Ogasawara 2007–2008. Within each clan, clan cannot be separated from region, era and the team that marked the call boundaries ([T03](../current/endings.md)).
* **Few independent groups.** The matched forecasts of the three qualifying clans fall on 23 dates in 13 field efforts (region-years): 3 for PALI, 4 for RI and 6 for SH. Dates within one effort may record the same families. The repertoire-level `within_clan_correlation` ranges from 0.20 to 0.88 for RI and from 0.05 to 0.72 for SH, so some SH repertoires fit their clan only loosely.
* **Circularity.** Clan labels come from rhythm repertoires. We used clan only as a grouping key inside which the forecast and its peers are compared, never as an outcome. Which clans have eligible openings (none in PO or SI) is a consequence of the labels and is not evidence about timing.

## The fourth-click rule and the Caribbean, descriptive only

[W04](../../discoveries/fourth-click.md) cannot be compared within any clan except EC1, its development clan. Summed over Pacific clans, the script reproduces the launch row: sharp 9/24, mild 9/87, matched 5/19 against 4. The per-clan Pacific numbers that follow re-split that launch row; they are the same rows, not new data. PALI gives sharp 4/8 against mild 2/66, matched 3/7 against 1.00. SH gives sharp 0/9 against mild 2/8 on one date. Every other clan has at most three sharp openings. In [DominicaCodas](../../SOURCES.md#s01-dominica-dialogues), EC2 has no sharp opening and 0/11 mild. EC1 from 2005–2012 gives sharp 4/11 and mild 6/260, matched 4/7 against 1. Together with EC2's 11 mild openings these re-split the launch older-Dominica row (4/11, 6/271, matched 4/7 against 1): same rows, not new data. W01 cannot be scored in that file because it keeps at most ten clicks: 151 EC1 and 2 EC2 openings are eligible, but any forecast succeeds by construction. [PR #25](https://github.com/DenisSergeevitch/whales2human/pull/25) reports a related W04 reversal in Pacific REG. [PR #28](https://github.com/DenisSergeevitch/whales2human/pull/28) reports W04 on unseen Caribbean years and shows that the Mediterranean dialects have no eligible opening.

## What to preserve and test next

W01 was usually right inside each of the three qualifying clans: PALI 141/142, RI 46/51 and SH 42/51 (descriptively also FP 14/15 and REG 4/4). It beat its peers only where peers ran on. We do not yet know whether the slowdown marks an ending regardless of clan or whether clans use it differently. The decisive test needs **independent encounters**, not in S02, in which a second clan's long calls leave room. The best candidates are new SH or RI recordings from a team other than the ones above. Freeze a ceiling gate in advance, such as expected per forecast at most 0.9 on at least 10 matched forecasts, along with a minimum number of field efforts. This analysis cannot set that threshold retroactively.

## Reproduce

```sh
python3 -I experiments/clan_timing.py --pacific "$D/S02/pacific_coda_data.csv" --dominica "$D/S01/DominicaCodas.csv"
python3 -I experiments/clan_timing_check.py "$D/S02/pacific_coda_data.csv"
```

Place the S02 table (SHA-256 `96bbf264…`) at `$D/S02/`; both scripts refuse a file with another hash. The second script is the independent check, described [with the expected output](../../experiments/README.md#clan-timing).

[Expected output and inputs](../../experiments/README.md#clan-timing) · [Per-date counts](../../experiments/clan-timing-by-date.csv) · [Frozen plan](../../experiments/clan-timing-plan.md) · Sources [S01](../../SOURCES.md#s01-dominica-dialogues) and [S02](../../SOURCES.md#s02-pacific-codas). Related PRs: [#25](https://github.com/DenisSergeevitch/whales2human/pull/25), [#28](https://github.com/DenisSergeevitch/whales2human/pull/28), [#44](https://github.com/DenisSergeevitch/whales2human/pull/44), [#42](https://github.com/DenisSergeevitch/whales2human/pull/42), [#20](https://github.com/DenisSergeevitch/whales2human/pull/20) and [#7](https://github.com/DenisSergeevitch/whales2human/pull/7).
