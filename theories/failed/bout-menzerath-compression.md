# T-3577 · Are codas shorter when a bout holds more of them?

**Off Dominica a little: about 3% shorter when the bout has twice as many codas. No slope is shown outside one coda type, `1+1+3`, and the order of the codas in a bout may explain a part of it. The planned second test, in the Mediterranean, did not show it, but it had to use another measure.**

**Planned verdict: `HETEROGENEOUS_OR_NULL`.** All the planned Dominica conditions were met (`s19a_neg_clear` is true). The verdict fails on the Mediterranean table (`s782m_neg_clear` is false). That table has no times, so its measure is the number of codas per file, and a file is not a bout.

@lebedevilya with Antigravity, corrected with an AI agent · [#3577](https://github.com/DenisSergeevitch/whales2human/pull/3577) · exploratory, reused recordings · [plan](../../experiments/bout-menzerath-compression/plan.md), frozen in `c25ccc132` before scoring · [scorer](../../experiments/bout-menzerath-compression/score.py) · [second program](../../experiments/bout-menzerath-compression/check.py) · [all numbers](../../experiments/bout-menzerath-compression/results.json) · [how to repeat](../../experiments/README.md#t-3577--bout-length-and-coda-duration)

*Corrected on 27 December 2026 after a review. The verdict and the first numbers are the same. [What changed](#what-changed-after-the-review).*

## What we compared

A bout is a row of codas on one tag with at most 10 s from the end of one coda to the start of the next. We keep bouts of two codas or more. We ask if a coda is shorter when its bout holds more codas, among codas of the same date and the same type. The slope is for ln(duration) on ln(number of codas in the bout). A slope of −0.046 means about 3% shorter when the number doubles.

Limits come from drawing whole dates again (4,000 draws). For p we shuffle the bout lengths among the bouts of one date (4,000 draws).

The main run uses codas labelled `Focal == 1`, compared within a date. The label belongs to a tag and behaves like a label of loudness. It does not prove which whale called (`python3 -I tools/known_faults.py S19A`). On 8 of 14 dates the table holds two or three tags. On 7 dates two or more tags have codas with this label, and on 6 dates they have bouts in the main run. So a comparison within a date can mix whales.

## Sources and credit

| Source | Researchers | Rows | Used |
| :--- | :--- | ---: | :--- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica tags | Assayag, Gero, Paradise and Diamant (2026), recordings by the Dominica Sperm Whale Project | 3,933 | 1,410 valid rows with `Focal == 1` of 3,871 valid rows, 14 dates. 62 rows with a gap under 15 ms left out |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Dominica dialogues | Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), with Project CETI and the Dominica Sperm Whale Project | 3,840 | 1,387 rows with `Whale == 1`, 13 dates. Mostly the same codas as S19A, so not a second sample |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Mediterranean | Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) | 5,291 | 4,861 clean rows. 412 contaminated rows and 17 clean exact copies left out (19 copies in the raw table) |
| [S03](../../SOURCES.md#s03-galapagos-codas), Galapagos | Beguš (2026) | 687 | No slope. The table has no times and no recording names (676 valid rows, 23 dates) |

## Planned results

### Dominica, S19A

| Run | Codas | Bouts | Dates | Slope (95% limits) | p | Equal-date slope (95% limits) | p | Dates below 0 | Leave one date out |
| :--- | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| **Main run: `Focal == 1`, 10 s, same date and `guy_coda_type`** | 1,290 | 201 | 14 | −0.0462 (−0.0562 to −0.0371) | 0.0262 | −0.0288 (−0.0657 to +0.0282) | 0.3569 | 13 of 14 | −0.0482 to −0.0440 |
| Mean gap between clicks in place of duration | 1,290 | 201 | 14 | −0.0454 (−0.0561 to −0.0355) | 0.0315 | −0.0279 (−0.0654 to +0.0292) | 0.3732 | 13 of 14 | −0.0474 to −0.0431 |
| Bouts cut at 5 s | 1,181 | 240 | 14 | −0.0634 (−0.0902 to −0.0353) | 0.0055 | −0.0440 (−0.0910 to +0.0196) | 0.1730 | 12 of 14 | −0.0692 to −0.0552 |
| Bouts cut at 20 s | 1,294 | 148 | 13 | −0.0214 (−0.0625 to +0.0150) | 0.3017 | −0.0114 (−0.0587 to +0.0530) | 0.7756 | 10 of 13 | −0.0352 to −0.0098 |
| 10 s from start to start | 1,294 | 212 | 14 | −0.0563 (−0.0721 to −0.0417) | 0.0095 | −0.0350 (−0.0735 to +0.0227) | 0.2677 | 13 of 14 | −0.0629 to −0.0485 |
| Single codas kept as bouts of one | 1,313 | 223 | 14 | −0.0363 (−0.0502 to −0.0244) | 0.0325 | −0.0198 (−0.0532 to +0.0336) | 0.5226 | 13 of 14 | −0.0442 to −0.0326 |
| The table's own `Bout` column | 1,300 | 162 | 13 | −0.0070 (−0.0494 to +0.0706) | 0.7588 | +0.0060 (−0.0526 to +0.0810) | 0.8703 | 10 of 13 | −0.0302 to +0.0064 |
| Codas on two tags left out (2 ms rule) | 1,215 | 187 | 14 | −0.0450 (−0.0539 to −0.0339) | 0.0417 | −0.0238 (−0.0613 to +0.0318) | 0.4826 | 13 of 14 | −0.0467 to −0.0425 |
| Types from `decision_tree_coda_type` | 1,285 | 201 | 14 | −0.0503 (−0.0605 to −0.0395) | 0.0035 | −0.0248 (−0.0586 to +0.0304) | 0.4089 | 13 of 14 | −0.0533 to −0.0481 |
| Same number of clicks in place of same type | 1,332 | 205 | 14 | +0.0266 (−0.1371 to +0.1133) | 0.6258 | +0.0059 (−0.1221 to +0.1272) | 0.9523 | 6 of 14 | −0.0061 to +0.0714 |
| All whales in the table | 3,712 | 259 | 14 | −0.0205 (−0.0536 to +0.0179) | 0.0872 | −0.0249 (−0.0682 to +0.0160) | 0.2034 | 9 of 14 | −0.0280 to −0.0150 |

- **Similar under** a 5 s cut, without the codas on two tags, with the mean gap and with the planned control for position. These runs use mostly the same codas, so they do not repeat the result. The mean gap is no separate check: the type nearly fixes the number of clicks, so it is almost the same measure as duration.
- **At 20 s the slope is smaller and not distinguishable from zero, nor from the 10 s slope.** The limits are −0.062 to +0.015 and contain −0.046. The same holds for the `Bout` column and for the slope in which every date weighs the same.
- **The run with the same number of clicks does not count against the slope.** It puts different types in one group, such as `1+1+3` and `5R1`, so it also measures which type is used. Its limits are wide.

### Dominica again, S01

This table has no coda types, so the groups are date and number of clicks.

| Run | Codas | Bouts | Dates | Slope (95% limits) | p | Equal-date slope (95% limits) | p | Dates below 0 | Leave one date out |
| :--- | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| 10 s | 1,322 | 194 | 13 | +0.0279 (−0.1297 to +0.1191) | 0.6276 | +0.0190 (−0.1222 to +0.1495) | 0.8345 | 6 of 13 | −0.0052 to +0.0716 |
| 5 s | 1,216 | 229 | 13 | +0.0102 (−0.1569 to +0.1160) | 0.8600 | +0.0176 (−0.1091 to +0.1244) | 0.8405 | 6 of 13 | −0.0332 to +0.0572 |
| 20 s | 1,329 | 143 | 12 | +0.0371 (−0.0886 to +0.1530) | 0.4981 | +0.0427 (−0.0990 to +0.1798) | 0.6813 | 3 of 12 | +0.0128 to +0.0745 |
| 10 s, bouts inside one `REC` (not in the plan) | 1,322 | 194 | 13 | +0.0279 (−0.1297 to +0.1191) | 0.6266 | +0.0190 (−0.1222 to +0.1495) | 0.8408 | 6 of 13 | −0.0052 to +0.0716 |

### Mediterranean, S782M: codas per file, not bouts

| Run | Codas | Files | Dates | Slope (95% limits) | p | Equal-date slope (95% limits) | p | Dates below 0 | Leave one date out |
| :--- | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| **Main run: same date and `codatype`** | 3,346 | 268 | 64 | −0.0049 (−0.0208 to +0.0066) | 0.5601 | +0.0057 (−0.0382 to +0.0525) | 0.8150 | 32 of 64 | −0.0088 to −0.0022 |
| Same number of clicks | 3,932 | 289 | 70 | −0.0454 (−0.1053 to +0.0037) | 0.1180 | −0.0447 (−0.1226 to +0.0371) | 0.2909 | 35 of 70 | −0.0576 to −0.0324 |
| Types with `codamax` of 0.80 or more | 2,220 | 231 | 59 | −0.0015 (−0.0199 to +0.0115) | 0.8993 | −0.0488 (−0.1717 to +0.0373) | 0.5106 | 31 of 59 | −0.0061 to +0.0016 |
| Exact copies kept | 3,360 | 268 | 64 | −0.0053 (−0.0214 to +0.0061) | 0.5296 | +0.0055 (−0.0383 to +0.0525) | 0.8228 | 33 of 64 | −0.0092 to −0.0025 |
| Balearic only | 2,031 | 165 | 37 | −0.0005 (−0.0239 to +0.0121) | 0.9673 | −0.0040 (−0.0492 to +0.0456) | 0.8858 | 17 of 37 | −0.0057 to +0.0031 |
| Greek only | 1,300 | 103 | 29 | −0.0143 (−0.0328 to +0.0043) | 0.2067 | +0.0169 (−0.0537 to +0.1018) | 0.7188 | 15 of 29 | −0.0162 to −0.0065 |

With the mean gap in place of duration the main run gives exactly the same numbers, because here the type fixes the number of clicks. It is not a second result.

### By coda type, S19A main run

Types with 20 codas or more on 3 dates or more, as planned.

| Type | Codas | Bouts | Dates | Median codas per bout | Slope | Equal-date slope | Dates below 0 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 809 | 120 | 11 | 6.0 | −0.0723 | −0.0460 | 10 of 11 |
| `10i` | 46 | 16 | 4 | 8.5 | −0.0118 | −0.0290 | 3 of 4 |
| `4R2` | 35 | 11 | 3 | 5.0 | −0.0434 | −0.0454 | 2 of 3 |
| `5R1` | 208 | 44 | 8 | 5.0 | −0.0013 | +0.0029 | 6 of 8 |
| `6i` | 45 | 33 | 7 | 7.0 | +0.2643 | +0.4412 | 3 of 7 |
| `8R` | 20 | 13 | 5 | 4.0 | −0.0222 | −0.8457 | 2 of 5 |

### By social unit, S19A main run

The plan asks for a slope per unit and names no cut. The program shows units with 20 codas or more on 2 dates or more. This cut is not in the plan. It hides unit `ZZZ` (35 codas, 1 date, slope −0.124) and unit `N`, where no group holds two bout lengths, so it has no slope.

| Unit | Codas | Bouts | Dates | Median codas per bout | Slope | Equal-date slope | Dates below 0 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `A` | 475 | 65 | 3 | 5.0 | −0.0448 | −0.0599 | 3 of 3 |
| `F` | 151 | 28 | 2 | 5.0 | +0.0317 | +0.0461 | 0 of 2 |
| `J` | 136 | 20 | 4 | 5.5 | −0.0584 | +0.0383 | 3 of 4 |
| `S` | 185 | 30 | 3 | 6.0 | −0.0537 | −0.0525 | 3 of 3 |
| `U` | 286 | 43 | 3 | 4.0 | −0.0746 | −0.1195 | 3 of 3 |

## Added after scoring

None of these runs is in the plan, and none changes the verdict.

| Run | Codas | Bouts | Dates | Slope (95% limits) | p | Equal-date slope (95% limits) | p | Dates below 0 | Leave one date out |
| :--- | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| Same tag and type, 10 s | 1,249 | 194 | 14 | −0.0475 (−0.0757 to −0.0223) | 0.0197 | −0.0298 (−0.0781 to +0.0323) | 0.3379 | 11 of 14 | −0.0531 to −0.0394 |
| Same tag and type, 20 s | 1,234 | 143 | 13 | −0.0326 (−0.0623 to −0.0052) | 0.1155 | −0.0218 (−0.0627 to +0.0398) | 0.5329 | 11 of 13 | −0.0527 to −0.0240 |
| Only `1+1+3`, 10 s | 809 | 120 | 11 | −0.0723 (−0.0966 to −0.0573) | 0.0062 | −0.0460 (−0.1006 to +0.0327) | 0.4421 | 10 of 11 | −0.0763 to −0.0663 |
| Without `1+1+3`, 10 s | 481 | 118 | 11 | +0.0144 (−0.0306 to +0.0654) | 0.5844 | −0.0098 (−0.0527 to +0.0443) | 0.7646 | 7 of 11 | −0.0045 to +0.0202 |
| Codas on two tags left out by the project's list, 10 s | 1,224 | 187 | 14 | −0.0450 (−0.0539 to −0.0340) | 0.0385 | −0.0240 (−0.0615 to +0.0317) | 0.4776 | 13 of 14 | −0.0468 to −0.0425 |

- **Within one tag** the slope is similar at 10 s. If we shuffle the bout lengths inside a tag and not inside a date, p is 0.015 at 10 s and 0.114 at 20 s. At 20 s the limits stay below zero but p does not support a slope, so this is unclear.
- **Without `1+1+3` no slope is shown:** +0.014 (−0.031 to +0.065, p 0.584). This type gives 809 of the 1,290 codas.
- **Codas on two tags.** The planned 2 ms rule leaves out 109 rows with `Focal == 1`. The project's list, [coda-pairs.csv](../../tools/coda-pairs.md), names 102 of them. With the list the slope is −0.0450, p 0.038.

### The planned control for position cannot rule out drift inside a bout

The control is the place of a coda in its bout, from −0.5 for the first to +0.5 for the last. With it the slope is −0.0463. But every bout runs over the same range, so this place hardly goes with the number of codas (r = −0.009). The order number does (r = +0.60 for its log), because only long bouts have a tenth coda.

We put a pure drift in place of the durations, −0.05 × ln(order), with no effect of the bout length:

| Slope on bout length | No control | Planned control | Control ln(order) |
| :--- | ---: | ---: | ---: |
| Pure drift | −0.0394 | −0.0398 | 0.0000 |
| Real durations | −0.0462 | −0.0463 | −0.0361 |

So the planned control passes a slope that is only drift. With ln(order) a slope of −0.036 is left on the real data. We give no limits for it. [T-2680](coda-bout-tempo-drift.md) looked for drift from the start to the end of a bout on the same dates and found none that is clear, but a small one fits its limits.

## What this cannot exclude

Added after scoring.

- **Order in the bout.** Codas may get shorter one after the other, whatever the final number is. See the control above.
- **Which whale wore the tag, and which whale called.** Whales may differ in tempo and in how long they go on. The run within one tag removes only the first part, because `Focal` does not prove the caller.
- **Something else that changes both,** such as depth, a partner that answers or what the whales do at that time. We did not measure it.
- **Missing annotation.** A gap in the list is not silence. The table lists few calls while the whale is at the surface ([T-1653](../../experiments/listing-share/README.md)), and a missing coda can split one bout into two.
- **Another group of whales.** All codas with times are from Dominica. [T-1298](../current/longer-faster.md) asked another question, if codas with more clicks have shorter gaps, and the answer differed between groups.

## Notes on the plan, 27 December 2026

The plan stays as it was frozen. These points in it, or in the program, need a note.

- The plan calls the S19A codas a “within-whale cohort” of a “focal whale”. Read: codas labelled `Focal == 1`, compared within a date.
- The plan says the position control tests if drift explains the slope. It cannot, see above.
- Not in the plan and not marked at first: the S01 run inside one `REC` (it gives the same slope as the run by tag) and the cut for units (20 codas, 2 dates).

## What changed after the review

- The first version said that the slope “vanishes” or “becomes null” at 20 s, that it was “replicated by” other runs of the same codas, that it was a “within-whale signal” and that it was “not an artifact” of drift. The numbers do not support these words.
- It did not say plainly that the planned Dominica conditions were all met.
- The runs under “Added after scoring” and the section on what we cannot exclude are new. The second program now compares every value in the results file.
- The tables of the former `report.md` are now on this page, with four decimals. The results file has six.

## Next

Test `1+1+3` on new recordings with coda times and known callers, with bouts cut at 10 s. Fix ln(order) as a control before scoring.
