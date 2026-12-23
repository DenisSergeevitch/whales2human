# Can earlier local four-click forms reconstruct a newly catalogued seven?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[By year and clan, #782](https://github.com/DenisSergeevitch/whales2human/pull/782) studied recurrence. [#952](https://github.com/DenisSergeevitch/whales2human/pull/952) compared parts of individual calls. Here the two three-gap pieces come from **different earlier four-click labels**. If short local rhythms supply building blocks, do pairs of them describe the interior shape of a first recorded seven-click label better than whole earlier sevens or pairs from elsewhere?

## Exposure and selection

Reuse Hersh et al. and Pacific contributors, [S02](../SOURCES.md#s02-pacific-codas), pacific_coda_data.csv v2. I know results from this archive including other timing studies. The inventory of 24,237 rows contains 24,200 complete dates agreeing with year and 23,518 rows with named clans. Before interval screens, 34 first clan-label appearances in 17 clan-years across 7 clans and 9 years meet the history counts below, 191 rows on 34 dates. Just 9 labels appear on two or more dates in their first year. These counts informed the support floor. No reconstruction losses inspected.

Use full calendar dates matching the year. Exclude blank, NA and #N/A clans. Keep supplied type codes literally, including numeric codes. For seven clicks define first year by clan and type **before** quality screens. Never move a debut forward. Use all that year's usable rows of that type. Exclude expected gaps below 15 ms or absent. In CSV order skip a row if all its gaps differ by less than 2 ms from a retained same-count row that day, even across labels. Repeat without this screen. Counting first records cannot date biological innovations.

Candidate dates before quality screens, with all dictionary inputs strictly before each target calendar year, are

- 1987-04-16, 1987-04-26, 1987-06-17, 1989-04-27, 1989-04-29
- 1991-01-30, 1991-02-22, 1992-09-12, 1992-09-14, 1992-10-02, 1992-10-03, 1992-10-04, 1992-10-22, 1993-03-28, 1993-04-28
- 1999-03-13, 1999-03-18, 1999-03-19, 1999-10-23, 2000-04-09, 2000-04-10, 2000-07-21, 2000-08-05, 2000-08-06, 2000-10-03, 2000-11-07
- 2007-05-04, 2013-02-11, 2013-02-14, 2013-02-15, 2013-02-16, 2013-02-17, 2013-02-18, 2013-04-12

## Frozen comparisons

For each earlier clan, count and type, average natural log intervals position by position within date, then equally over dates. Require two local four-click types, one local seven-click type and at least one other clan with two four-click types. The three dictionaries contain all ordered pairs of distinct local four-click types joined at a shared click, all local whole seven-click types, and ordered pairs of distinct four-click types from **one** other clan at a time. Each entry has six gaps. Include every eligible other clan, averaging its score equally.

Use K entries per dictionary, the smallest size across the local libraries and every eligible other library for that clan-year. Count entries by label or ordered label pair. Average exactly over all uniform K-subsets without replacement. For a query take the expected minimum loss, weighting sorted rank j starting at one by choose(N−j,K−1)/choose(N,K) in a library of size N. This gives each method the same number of choices regardless of combinatorial expansion. Report K and the subset with K ≥2.

At the complete target row give **every** template the target's mean log gap and its signed log jump at the join (gap 4 minus gap 3 on the log scale). Add one constant to its first three log gaps and another to its last three to match both constraints exactly. This preserves relative intervals inside each half. Score mean absolute log error on the six gaps. Also report matching only the mean log gap. These are retrospective fits after seeing the row. The dictionaries alone are frozen before its year.

## Decision

Average rows within target label and date, dates equally within that label, labels within clan-year, then clan-years equally. Require 20 eligible clan-labels, 10 clan-years, five calendar years, four clans and ten dates. Below any floor, inconclusive. Require at least 5% lower mean loss than **each** rival and strictly positive advantages on omission of every target date, target year and target clan separately. Omit only scored units, keeping historical dictionaries frozen. Otherwise reject. Report omissions, individual misses and the diagnostic restricted to labels scored on two dates or more. No sensitivity can rescue a failure. Recompute separately from the CSV.

Repertoire mixtures, uneven recording effort and catalogue labels based on rhythm can produce a fit without recombination. A repeated animal or recording may contribute to multiple rows. No caller, recipient, hearing, behavior, forecasting or cultural transmission is inferred. Independent recordings with labels fixed outside the test archive would be needed.
