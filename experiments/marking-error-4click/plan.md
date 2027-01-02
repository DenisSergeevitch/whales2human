# Plan · Can click-marking error alone make a fixed-percentage error look like fixed milliseconds?

2026-12-26 · Owner @lebedevilya, with Claude · Follow-up to [T-2124](../../theories/current/weber-mediterranean.md) and [T-1427](../../theories/current/weber.md). Frozen before any surrogate was drawn or scored.

## Question

In 4-click codas our scoring favours an error of a fixed number of milliseconds over a fixed percentage of the gap. Suppose the whale's own error is in truth a fixed percentage. How much error in marking the clicks would the unchanged scoring need to give the advantage we published?

**Strongest rival to the fixed-ms reading:** the whale errs by a fixed percentage, and careless marks add the same milliseconds to every gap.

## What was already seen

This study is **exploratory**. The real scores below, their subsets and the scatter were all published before this plan. From the published losses I also worked out, before freezing, that the pooled scatter is about 20.5 ms (Mediterranean) and 26.7 ms (Pacific), and that marking error alone would reach it near 12 to 13 and 16 ms per click. No surrogate score was seen.

| Table | Published percent minus ms (nats per gap) | Dates / groups / calls |
| --- | ---: | ---: |
| `MED` (**primary**): S782M, clean 4-click codas, [#2124](https://github.com/DenisSergeevitch/whales2human/pull/2124) | +0.34815 | 77 / 169 / 2,820 |
| `MED_NO_DATE`: the same without 2006-08-09 | +0.27097 | 76 / 165 / 2,780 |
| `PAC` (secondary): S02 4-click codas, open [#3184](https://github.com/DenisSergeevitch/whales2human/pull/3184) | +0.22734 | 104 / 172 / 2,576 |
| `PAC_NO_COARSE`: the same without coarsely timed rows, #3184 | +0.25595 | 95 dates, 2,347 calls |

[#3052](https://github.com/DenisSergeevitch/whales2human/pull/3052) bounded this score when each mark moves by at most a stated width. It did not ask what a fixed-percentage whale would look like. [#2060](https://github.com/DenisSergeevitch/whales2human/pull/2060) shuffled gaps and [#2220](https://github.com/DenisSergeevitch/whales2human/pull/2220) tested a filter on even calls. Neither simulates marking error here.

**How large is marking error?** [T-1374](../../theories/current/inner-clock.md) compared 508 calls marked on two Dominica tags. It gives **2.8 ms per click** (root mean square of the gap differences, divided by 2) from the middle 95% of differences and **7.4 ms per click** from all of them. One gap has two marks, so its error is √2 times larger. No such figure exists for the Mediterranean or the Pacific.

## Data and rows

- `data_MedSpermWhales_AnalysedCodas.csv` ([S782M](../../SOURCES.md#s782m-mediterranean-dialects)), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
- `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`

Rows are read in file order with the published rules.

1. S782M: `codacontam` is `clean` (any case) and `year`, `month`, `day` form a date. Place is `loc` in capitals and type is `codatype`. S02: `date` is a valid `YYYY-MM-DD`. Place is `clan_name` and type is `coda_type`.
2. Place and type are not empty, `NA`, `#N/A`, `N/A`, `UNK` or `UNKNOWN` (any case). `nclicks` is 4. `ICI1` to `ICI3` are each at least 0.015 s.
3. A call is dropped if all three gaps are within 0.002 s of an earlier kept call of the same date and place.
4. A group is one date, place and type with at least 5 calls left. Gaps are then multiplied by 1000.

`MED_NO_DATE` leaves out the date everywhere. `PAC_NO_COARSE` first removes rows dated 1992-06-01 to 1993-04-30 in which every positive `ICI` value is less than 0.051 ms from a multiple of 5 ms, before steps 1 to 4.

## Score, unchanged

For call i of a group and gap k, let G_k be the sum of gap k over the group's other calls. The prediction is p = (duration of call i) × G_k / (G_1+G_2+G_3), and z = 1.5 × (gap − p)². For each date, the other dates give v_ms = mean of z and v_pct = mean of z/p². The loss of a gap is ½[ln(2πv) + z/v] with v = v_ms or v = v_pct × p². The **score** is the mean loss under percent minus the mean loss under ms, over all gaps. Positive favours fixed ms. The unit is a gap, and dates are the folds.

**Gate.** The real score of each table must equal the published value to 5 decimals, with the counts above. Otherwise stop.

## Surrogates

Groups, dates, group sizes and types stay as they are. For a real call with duration T in a group whose mean gaps have shares f_1, f_2, f_3 of their sum, the intended gaps are μ_k = T × f_k. The surrogate gap is

    g_k = μ_k + e_k + d_(k+1) − d_k

with e_k ~ N(0, (c μ_k)²) and one marking error d_1 to d_4 ~ N(0, m²) per click. So a late mark makes one gap longer and the next shorter. If any g_k is under 15 ms, all seven numbers of that call are drawn again, because the real table has no such gaps. The number of redrawn calls is reported. Duplicates are not removed again.

**Choosing c.** The surrogate must have the real pooled scatter R = mean of z over all gaps. To first order the expected scatter is m²A + c²B, where A and B are the means over all gaps of

    1.5 × [ V_ik + T_i² × Σ_j V_jk / (Σ_j T_j)² ],   j = the other calls of the group.

- For A: V_ik = (1−f_k)² + 1 + f_k² for k = 1 and 3, and 2 + 2f_k² for k = 2.
- For B: V_ik = T_i² f_k² (1 − 2f_k + f_1² + f_2² + f_3²).

Then c² = (R − m²A)/B. If that is negative the level is **infeasible**: the marks alone would exceed the real scatter. The **limit** is m = √(R/A) with c = 0, that is, marking error and nothing else.

**Levels of m:** 0, 2.8, 7.4 and every whole number of ms from 1 up to the limit, then the limit itself.

**Controls.**

- *True percent:* the level m = 0. Its whole 95% range must be below 0.
- *True ms:* m = 0 and e_k ~ N(0, s²) with the same s for every gap, s² = R/C, where C is built like A with V_ik = 1 − 2f_k + 3f_k². Its whole 95% range must be above 0.

If either fails on a table, the method says nothing on that table, and the page says so.

**Number and seeds.** 1,000 surrogates per level and table. The generator for surrogate b = 0 to 999 is Python's `random.Random("20261226|TABLE|LEVEL|b")`, with LEVEL written as `0`, `2.8`, `limit` and so on, or `true_ms` for that control. Groups are taken in sorted order of (date, place, type) and calls in file order. For each call it draws d_1 to d_4, then e_1 to e_3, each as `gauss(0, 1)` times its standard deviation, also when that is 0. The 95% range runs from sorted value 25 to 975, counting from 0.

**Scatter check.** The median pooled scatter √(mean z) of the surrogates must be within 3% of the real one. A level that misses this is shown but cannot be the answer.

## Answer

For each table: **the smallest tested marking error at which the published score lies inside the 95% range of the surrogates, or "none of the tested levels".** Also give the share m²A/R of the scatter that would then come from the marks. The Mediterranean table decides. The others are reported beside it and do not vote.

| Smallest level, `MED` | Reading |
| --- | --- |
| up to 2.8 ms | Ordinary marking error is enough. The 4-click result is no evidence against a fixed percentage. |
| above 2.8, up to 7.4 ms | Marks as poor as the worst figure from Dominica are needed. Open until the Mediterranean marks are measured. |
| above 7.4 ms | More than either Dominica figure is needed. Unlikely if the marks are alike, but open, since they were never measured here. |
| none | Independent Gaussian marking error with one fixed percentage does not give this score at any tested level. |
| a control or the gate fails | No answer. |

"Ruled out" is used only for tested levels, and only for this shape of error: independent, Gaussian, the same for every click, with one percentage for all calls. To see whether 1,000 surrogates are enough, the answer is also given for the first and the last 500. If they differ, both are reported.

A result at any level does not show that marking error is the cause. It shows only that it could be. Heavy-tailed marks, several rhythms under one type label, percentages that differ between groups, and marking error that depends on the gap all stay open.

## Check

A second program that imports nothing from the first reads the source tables again and repeats every number, with the same seeds. No source rows are published.
