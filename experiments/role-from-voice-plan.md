# T-27 plan · Does a whale's own coda variety mark it as immature?

Frozen plan, committed before any outcome of this test was computed. Owner [@vsem-azamat](https://github.com/vsem-azamat). Draft PR [#27](https://github.com/DenisSergeevitch/whales2human/pull/27). Written by Claude (Opus 5.5) in Claude Code as the planning agent of a multi-agent workflow. A separate checking agent will reimplement the decisive counts.

## The question

Gero, Whitehead and Rendell (2016, [doi:10.1098/rsos.150372](https://doi.org/10.1098/rsos.150372)) described calves and juveniles in three Dominica units using more coda types than adults (mean 8.6 vs 4.9 types, 2005–2010) and reported that all calves used 4R1. They gave descriptive means. They did not adjust for how many codas each whale contributed, separate unit from age, or test a rule on whales or years it had not seen.

**Decisive question.** If we count how many coda types a whale uses per fixed number of codas, does that one number rank immature whales above adult unit-mates when the whole unit is held out? Does the cutoff frozen on 2005–2010 still classify adult tag wearers recorded in 2014–2016 as adults?

If both hold, the rule gives the listener-identity track ([#26](https://github.com/DenisSergeevitch/whales2human/pull/26)) a probable life stage for unnamed voices. If either fails, no voice receives a role label from this track.

**What is reproduction and what is new.** The 2005–2010 part uses the same individuals as Gero et al. (2016). A positive result there reproduces a published pattern on the same recordings. It cannot confirm it. The new elements are the following.

- Rarefaction to a fixed number of codas
- An age-label permutation within units
- A cutoff fitted with whole units held out
- A one-time score on 2014–2016 tag wearers, whose codas were attributed by tag rather than by the inter-pulse matching used in the earlier years

## Design in the AGENTS.md terms

| Item | Decision |
| --- | --- |
| Acoustic distinction | Variety in the whale's own coda repertoire, measured as **R20**, the expected number of distinct coda types among 20 codas drawn without replacement from that whale's non-noise codas in one era (exact rarefaction formula). Types are the original `CodaType` labels. |
| Prediction time | After a whale has 20 or more attributed non-noise codas in an era, using only its own codas. Age labels are attached after the score is computed. |
| Caller | The individual named in `IDN`. |
| Recipient, behavior, horizon | None. This is a caller-attribute question, not a response forecast. The predicted quantity is the caller's life stage during the same field era. It can serve recipient tests by labeling listeners. |
| Unit of comparison | Whale × era, one row per whale per era. The units are not codas, days or social units. Eras are 2005–2010 (older collection, attribution by the original team) and 2014–2016 (tag wearers). The file has no named whale in 2011–2012. |
| Expected direction | Immature R20 > adult R20 |
| Label | **Immature** means a calf or a juvenile that is not yet adult at the recording date. **Adult** means an adult female or a named adult unit member. The labels come from Gero (2012 PhD thesis, Dalhousie, handle 10222/15852, unit accounts pp. 23–28 and 79–86) and Konrad (2017 MSc thesis, handle 10222/73515, Table 3.1). Unknown life stage means the whale is not scored. |

### Labels, fixed before scoring

| IDN | Name, unit | Older era 2005–2010 | Later era 2014–2016 | Basis |
| --- | --- | --- | --- | --- |
| 5703 | Thumb, F | immature (calf, died after 2005) | – | Gero 2012 |
| 5727 | Scar, F | immature (juvenile male, 8–10 y in 2005) | – | Gero 2012, Konrad 2017 |
| 5978 | Oedipus, J | immature (suckling in 2007) | – | Gero 2012 |
| 6035 | Spoon, U | immature (dependent male calf) | – | Gero 2012 |
| 6058 | Canopener, U | immature (independent juvenile female) | – | Gero 2012, Konrad 2017 |
| 6070 | Tweak, F | – | immature (male born late 2007, about 7 y) | Gero 2012 |
| 5722, 5560, 5561, 5130 | Fingers, Pinchy, Mysterio, Puzzle Piece, F | adult | 5560 adult | Gero 2012 |
| 5563 | Quasimodo, F | adult | – | Gero 2012 |
| 5987, 5979, 5981 | Jocasta, Sophocles, Laius, J | adult | adult | Gero 2012 |
| 5151, 5562 | Fork, Knife, U | adult | 5151 adult | Gero 2012 |
| 5586, 5720, 5712 | Atwood, Fruit Salad, Lady Oracle, A | adult | adult | Gero 2012 |
| 5726, 5759 | Sam, TBB, S | – | adult | Gero 2012 (TBB had a dependent calf in 2005) |
| 6052 | S | – | adult, **inferred** (female with Unit S since 2008) | Gero 2012 |
| 5719 | A | not scored | not scored. A naming list from another project calls this tag wearer Soursop, a calf born before 2005, but the IDN does not match. | unresolved |

Excluded labels are 0, 9999, `6070/6068` (two calves pooled by the original team), `5981/5978`, `59871` and `59871?` (fewer than 5 codas), and IDNs with an unknown life stage (5125, 5126, 5589, 5133, 6059). Drop (6069, 6 codas) and Drifter (5973, 5 codas) fall below the threshold.

### Eligibility and abstention

- Drop codas whose `CodaType` ends in `-NOISE`. They are unclassified.
- A whale × era unit needs at least 20 remaining codas. Otherwise the rule abstains, and the unit is listed with its count.
- Candidates by total count, before noise is removed, are listed below. Noise counts per whale have not been looked at. Final eligibility is whatever the script finds.
  - Older era, immature: 5703 (61), 5727 (216), 5978 (136), 6035 (79), 6058 (64). All are in units F, J and U.
  - Older era, adult: 5722, 5560, 5561, 5130 (28), 5563 (17, likely abstains), 5987, 5979, 5981, 5151 (36), 5562 and 5720 (12, likely abstains). These are also in F, J and U, except 5720.
  - Later era, adult: 5586, 5151, 5560, 5759, 5979, 5987, 5981, 5720, 5726 and 6052. 5712 (7) abstains.
  - Later era, immature: 6070 (22).

## Scores, comparisons and criteria

**A. Older era (reproduction plus new controls).**

1. **AUC** of R20 for immature vs adult whale units. Each whale counts once.
2. **Within-unit permutation.** The rival is unit repertoire, because immature whales come from only three units. Enumerate every reassignment of the immature labels within each social unit, keeping the number of immature whales per unit fixed. The statistic is AUC. The p value is the share of assignments at least as large as observed, counting the observed one. An exact Mann–Whitney p value over all units is reported beside it.
3. **Leave one unit out.** For each social unit, fit a cutoff on the other units and classify the held-out whales as immature if R20 is above the cutoff. Candidate cutoffs are midpoints between adjacent distinct training scores, plus one below the minimum and one above the maximum. Choose the cutoff with the highest balanced accuracy. If several tie, take their median, or the lower middle value when the number is even. The score is the balanced accuracy pooled over all held-out predictions.

- **Pass A** requires AUC ≥ 0.80, within-unit p ≤ 0.05 and leave-one-unit-out balanced accuracy ≥ 0.75.
- **Fail A** occurs with AUC < 0.65, within-unit p > 0.20 or leave-one-unit-out balanced accuracy < 0.60.
- Anything else is **inconclusive**.

**Day guard.** The rival is that whales recorded on more days in more contexts show more types. Compute R10 for each whale-day with at least 10 non-noise codas, then average those values for each whale × era unit. Units without a qualifying day drop out of this check only. The guard passes if the AUC of this day-level score is at least 0.70. If A passes but the guard fails, the verdict is inconclusive because pooling days may create the difference.

**B. Later era (new attribution method and new years, scored once).** Fit the cutoff c* on all eligible older-era units with the rule in step 3, then freeze it. Classify every eligible later-era unit.

- **Pass B** requires specificity of at least 0.80 among eligible adult tag wearers, with at least 6 such units. **Fail B** means specificity below 0.70. Anything between is inconclusive.
- Tweak is reported as a single case, with his label and his rank among later-era units. One case cannot establish sensitivity.
- Whales scored in both eras (5560, 5151, 5979, 5987, 5981, possibly 5720) show their R20 change between eras. This diagnoses a drift in method or type labeling. It is not a pass criterion.

**Overall verdict**

- **Supported for transfer** requires A to pass, the day guard to pass and B to pass.
- **Reproduced, does not transfer** applies when A passes and B fails.
- **Failed** applies when A fails.
- Every other combination is **inconclusive**.

**Uncertainty and dominance.** Report the AUC with each social unit dropped in turn and with each whale dropped in turn, giving the range. Also report a strict-age variant that keeps only Scar's 2005 codas, when he was 8–10 years old, and Oedipus's 2007–2008 codas. List every whale with its R20, its number of codas and days, and its correct or incorrect classification.

**Reported but not decisive.** These are descriptive only and play no part in the verdict.

- 4R1 use, with a check of whether it occurs in a rarefied draw of 20
- Shannon index
- Number of days
- On the 18 older unit-days where an immature and an adult of the same unit were both identified, count the days on which the immature whale's R10 exceeds the adult mean, where both have at least 10 codas

## Strongest competing explanations

1. **Unit and day sampling.** All older immature whales are in units F, J and U and were recorded on a limited set of days. The within-unit permutation, the leave-one-unit-out cutoff and the day guard address this.
2. **Attribution mixing.** Older codas were attributed to individuals by inter-pulse interval and photo identification. If codas from nearby whales are sometimes credited to a small whale, its apparent variety rises. The older era cannot test this. The later-era tag attribution is a different method. With only one immature tag wearer, B mainly tests whether adults stay adult under that method.
3. **Sex.** Four of the five older immature whales are male, and the adults are female or of unknown sex. Canopener, a juvenile female, is the only case that separates age from sex. It is reported individually.
4. **Era drift.** Type labeling or recording methods may differ between eras. The paired adults diagnose this.
5. **Small sample.** There are at most 5 vs 9 older units. Exact permutation counts are reported, not asymptotic tests.

## Transfer step (runs only if the verdict is "supported for transfer")

- **Unit.** One deployment tag (the first six characters of `REC`) × `Whale` in the S01 dialogue file. Role numbers are local to a deployment.
- **Coda types.** Dialogue codas have no type. Each takes the `CodaType` of the matching DominicaCodas row on the same date, with equal `nClicks` and every ICI within 1.1 ms. If a coda matches several rows with different types, or no row, it abstains.
- **Rule.** Apply R20 and c* unchanged, with the same noise exclusion and 20-coda minimum.
- **Output.** The table goes to `$D/shared/roles/` outside the repository. Columns are tag, date, Whale, n codas, R20, label, wearer IDN for Whale 1, the wearer's unit letter, and the share of codas also heard on another same-day tag.
- **Probability.** There is no calibrated probability. Fourteen older units cannot calibrate one. The label and the score's rank against the older immature and adult distributions are given instead.
- **Board.** Post the path and caveats as a RESULT. If the verdict is anything else, post that as a RESULT and do not write role labels.

## Splits and spent data

- No parameter is tuned on the later era. The only fitted quantity is the cutoff, which uses older units alone.
- DominicaCodas 2014–2016 rows coincide with the S01 dialogue dates. They include the six dates from 2015-04-01 onward that F04 spent (sw091, sw097, sw100, sw115, sw133, sw134), with wearers 5759, 5726, 5979, 5981, 5987 and 5712. We score these once for this different question and do not call them an unseen test of S01. The DominicaCodas 2005–2010 rows are a separate, older collection.
- Every view of one coda stays in one unit. DominicaCodas has one row per coda, and the dialogue duplicates across tags are flagged in the transfer table.

## Data already examined (honest list)

Seen while planning:

- Column names and row counts. DominicaCodas has 8,719 rows, of which 5,705 have IDN 0. The dialogue file has 3,840 rows.
- Date formats
- Codas per IDN by year, unit and day
- The unit and clan table
- The overall `CodaType` frequency table, pooled over all whales with 35 types
- The number of unit-days on which an immature and an adult were both identified
- A structural join of DominicaCodas 2014–2016 rows to dialogue rows, which shows that dialogue Whale 1 is the named tag wearer and that every other voice has IDN 0
- The published direction and means of Gero et al. (2016) for the same older whales

Not seen:

- Any per-whale or per-age-class distribution of coda types
- Richness, 4R1 use, noise counts, Shannon values or timing statistics for any individual or voice

The scoring itself is pre-registered. The older-era component is a reproduction of a published pattern on the same whales and is not independent confirmation.

## Sources planned

- [S01](../SOURCES.md#s01-dominica-dialogues): Sharma et al. 2024. The files are `DominicaCodas.csv` and `sperm-whale-dialogues.csv`, revision `7228c8e`, with SHA-256 verified.
- Facts from Gero (2012) and Konrad (2017). Both theses are under the DalSpace licence with no open licence, so we cite pages and tables and do not republish tables.
- Gero, Whitehead and Rendell (2016) for the published result being reproduced
- Konrad et al. (2018) RSOS SI, CC BY 4.0, for unit membership where needed

The final records will give full credits for these sources.

## Repeatable command (to be added with the analysis)

`python3 -I experiments/role_from_voice.py --codas "$D/S01/DominicaCodas.csv" --dialogues "$D/S01/sperm-whale-dialogues.csv"` uses the Python standard library only. It checks both SHA-256 values and prints every unit, the A, guard and B scores, and the verdict. Any change to this plan after scoring will be committed separately and marked exploratory, with the frozen version kept.
