# T-44 · Does the Balearic pace ranking extend beyond the earlier release?

@SeiOkami with OpenAI Codex · Exploratory archive sensitivity · 2026-12-23

In [#44](https://github.com/DenisSergeevitch/whales2human/pull/44), the Balearic early mean beat the Dominica median (60.92 vs 83.17 ms), the reverse of historical Caribbean Watkins (134.22 vs 33.58 ms). [#1662](https://github.com/DenisSergeevitch/whales2human/pull/1662) found all S19 BAL rows in S782M by date and intervals and recounted no forecasts. A pooled S782M rerun could largely repeat the first Balearic result. The deciding comparison uses the same predictions on S782M Balearic dates separated from the older release. The original comparison against Watkins used different regions.

## Units and predictions

At the third marked click of one anonymous coda, use only the first two positive gaps. Predict the mean of gaps three and four, available retrospectively on codas with at least five marks. No recipient or behavior is measured. Score absolute error in milliseconds. Compare the early mean to the fixed Dominica training median of 0.1719625 s. Also report the last gap and the historical shape rule max(0, 2g2 − g1), without refitting or promoting either to the primary comparison. The S01-only lock is in [training-lock.json](../balearic/training-lock.json). For each forecast average over calls within calendar dates, dates within years, and years equally. A tie contributes zero gain.

## Source linkage and exclusions

Check SHA-256. Select exact BAL in S19 recloc and S782M loc. Parse each US month/day/year date, require agreement with year and with separate month/day for S782M. Read integer click counts and printed coda identifiers. Duplicate or missing keys, date conflicts or invalid counts stop the audit pending adjudication. Validate same-key counterparts across the whole BAL tables (including short codas) by click count and all active ICIs, each finite and positive and within 0.00101 s inclusive. Parse seconds as decimals. A same-key pair that passes the gap check binds both dates even if their printed dates differ. Print aggregate same-date, shifted, missing and discordant key counts. A discordant keyed date outside the legacy date set is quarantined. A keyed coda discrepancy is reported and never overrides date exclusion.

Use every S19 BAL date as legacy, including dates with only short calls, and include S782M dates of any shared BAL key in that set. On complete five-plus-click vectors, test whether all ordered gaps match within the same tolerance using maximum one-to-one cardinality within equal counts. Compare ordinary same-date counts to the ten null counts obtained by mapping each S782M BAL calendar date to the date 1 through 10 positions ahead cyclically in its sorted date list. Keep vectors together within real date blocks. Separately count matching off-date candidates at offsets −3 through +3 days excluding zero, grouping by offset and noting keyed support. Vector agreement without a common key does not by itself authenticate a recording. The stricter exclusion drops S782M dates within three calendar days inclusive of any legacy date. These are calendar clocks, with no time-of-day or independent recording alignment. If keyed assignment remains unresolved outside the exclusion set, report the linkage as unresolved.

## Panels and decision

Replay the original S19 BAL cohort using the first-four-positive rule and raw multiplicity, expecting its published row count and rounded losses. Other panels require all active gaps finite and positive with at least five clicks. Collapse exact complete ordered vectors of the same length within date by taking first CSV order across files, including the reported 31 July 2004 duplicate. Report exclusions and repeat full-multiplicity scoring as sensitivity. Score S19 collapsed, S782M legacy, all S782M BAL, separated S782M, and separated with the three-day exclusion. No other Mediterranean area enters. Metadata ceilings are 136 raw S19 eligible calls and 76 separated S782M candidates on 15 dates over six years.

Primary gain is median absolute-error mean minus early-mean absolute-error mean in the separated S782M panel, after aggregation as above. Resample whole observed year means in pairs 10,000 times with Python random.Random(4420261223), drawing as many years as observed with replacement from chronological order using randrange. Report sorted zero-based draws 250 and 9749. Show per-year counts and gains, every leave-one-year-out gain and identify the highest-count year, ties earliest. Require ten dates and five years in both separated panels. A positive gain with lower interval above zero, all year omissions positive and positive stricter-panel gain supports extension. Nonpositive primary gain with adequate support fails the extension. Otherwise unresolved. Year intervals and a dated exclusion do not establish independent whales or voyages. Report prior exposure and unresolved linkage, even on a positive result. No reserved dates.

## Inputs and verification

[S19 IDcall OSF v2](https://osf.io/download/y5nrv/?version=2), 9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4. Hersh, Gero, Rendell and Whitehead. Article CC BY-NC-ND, separate data terms unlisted. [S782M W39RM](https://doi.org/10.17605/OSF.IO/W39RM), 67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71. Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell, CC BY-SA 4.0. Credit Balearic Sperm Whale Project and survey teams. Publish only original analysis and permitted aggregates under applicable terms. No source rows, joins or coordinates.

From the repository root, use the pinned copies and replay independently with rational arithmetic and separate grouping, including linkage counts, panel supports, loss, interval and year-omission decisions.

```sh
python -I -X utf8 experiments/balearic-extension/run.py IDcallR_SpermWhaleCodas.csv S782M.csv
python -I -X utf8 experiments/balearic-extension/check.py IDcallR_SpermWhaleCodas.csv S782M.csv
```
