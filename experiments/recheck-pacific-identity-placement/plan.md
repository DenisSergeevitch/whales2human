# Plan · Where in the Pacific catalogue do a clan’s identity codas occur?

**Question.** At equal click count, do the earliest listed codas of a Pacific repertoire-day contain more of its own clan's identity types than the latest listed codas? If such forms preferentially signal affiliation at the start of an exchange, they may be enriched toward the first catalogued edge. A steady preference for certain types or a tendency to list certain click counts early need not produce an excess within matched lengths. Collector selection and catalogue ordering can produce the same directional pattern as an introduction.

[T-1985](https://github.com/DenisSergeevitch/whales2human/pull/1985) asks if the first catalogued calls have more clicks, with 235 previously scored Pacific repertoire-days of six or more codas in its number-suffix recount. [T-1334](https://github.com/DenisSergeevitch/whales2human/pull/1334) audits the identity type labels and their geographic use. This comparison combines the same S02 release, those ordering and label definitions, and a new within-day, within-count early-versus-late contrast. [T-446](https://github.com/DenisSergeevitch/whales2human/pull/446) tests calling audience size in the Caribbean. [T-2358](https://github.com/DenisSergeevitch/whales2human/pull/2358) scores sequence recurrence in S02.

The target is the fraction of listed codas carrying a fixed type label at each edge of a completed catalogue panel. The information cutoff is the completed panel. No forecast at a time in a recording is supported. Callers are anonymous, with no identified recipient, observed prior behavior, direct path, arrival time or duration of the comparison. The first or last listed call need not be the first or last sound, and neither catalogue order confirms continuous acoustic coverage.

## Source and eligibility

[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell, Cantor, Weilgart and colleagues with the field and archive teams, Pacific v2 file `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Verify the bytes before scoring. The source ledger records no apparent standalone data licence. Publish code and aggregate results. Keep source rows and the full private miss list local. Reuse the complete-dated S02 archive already studied in T-1334, T-1985 and T-2358. Only their published results, previous support, identity labels and documented date exceptions were known at planning. No newly inspected outcome or date is reserved.

1. Strip surrounding whitespace from fields and use the exact ISO calendar date `YYYY-MM-DD` and a matching positive integer `year`. Exclude year-only or discrepant dates and missing repertoire IDs (`grpvar` empty or `#N/A`). A repertoire-day is (date, `grpvar`). Include all otherwise eligible rows in its sequence prior to click count or type screening. Require all its rows to have the same nonmissing `loc` and the same `clan_name` in the map below.
2. Extract the last run of ASCII digits in `coda_number` as an integer, following T-1985's Pacific recount. Reject the entire repertoire-day if any row lacks this key or if any two keys tie, since the numeric order is ambiguous. Sort increasing by key. If there are n rows, take the first and last floor(n/4) rows, requiring at least four rows per edge (n >= 16). The wider tails give more same-count opportunities than comparing just the endpoints and leave the middle half out. Keep raw file order as a separate edge-membership check.
3. Score only integer click counts 3 through 10 and nonmissing `coda_type` values (empty and `#N/A` are missing). For each exact count separately, list typed calls on each edge in increasing distance from that edge. Pair the first typed call with that count at the opening edge with the first at the closing edge, the second with the second, and so on. Leave surplus rows unpaired. Never reuse a row. Calls without a type occupy their original edge positions but cannot score.
4. Score 1 for the repertoire's own identity type and 0 for any other typed call. Use the following 26 reproducible IDs from the T-1334 audit of the published Figure 2 rule on the catalogue labels. The wider 32-ID reading is descriptive only and adds FP none, PALI 48/82, PO 79, REG 96/108 and SH 313. SH remains in the 26-ID primary with an empty set. Report its effect on the estimate as one of the clan omissions.

| Clan | Own identity types |
| --- | --- |
| FP | 611, 614 |
| PALI | 102, 411, 412, 711, 73, 94, 95 |
| PO | 515, 613, 68, 712, 89 |
| REG | 51, 512, 62, 71, 74, 81, 92 |
| RI | 45, 715 |
| SH | — |
| SI | 39, 413, 69 |

## Scoring and decision

Average the opening and closing indicators separately across pairs within repertoire-day, across scored repertoire-days on each date, across dates within each year, and across years. The score is opening minus closing in percentage points. Show both fractions and both discordant directions, the concordant pairs, and omitted inputs by reason. Include matched and unmatched counts, dates, repertoires, years and clans. A date or repertoire-day without pairs contributes no fraction.

The directional comparator flips both edges together across whole calendar-year blocks on the same matched opportunities. Join years into one block if they share any `grpvar` over complete consistent dates in the source, transitively. Hence all repertoire-days on a date stay together. Keep the original equal-year weighting under every flip. A block is informative when its signed sum of year contrasts is nonzero. Enumerate all block signs for up to 16 informative blocks, counting equality in each tail. Otherwise use 65,535 random sign draws from Python `random.Random(260111)`, with signs in order of earliest year in the block, and include the observed assignment in the denominator and tail count. Compare integer/rational fractions exactly or use a tolerance of 1e-12 for numerical ties. This is a symmetry reference for the catalogue, with no guarantee that years contain different animals or recording campaigns.

Recalculate on the subset of repertoire-days where the file's first and last quarters contain exactly the same row identities at each edge as the suffix sort. Retain the numeric matching on this subset. Omit each scored clan, each scored year, and separately the date contributing the most pairs (in a tie, earliest date). Recompute the weights for each omission. These stress tests expose sorting sensitivity and dominant families of rows. They do not correct a shared gathering or annotation bias.

A directional result requires at least 10 informative blocks, a nonzero contrast with the predicted sign (or its reverse), the corresponding one-sided tail <= .05, the same sign in the corroborated subset, and the sign retained under every omission. An empty corroboration or omission estimate does not pass. Report any other result as unresolved for a directional placement claim. This exploratory analysis can distinguish measured order effects from fixed click-count composition. No held or transferred check changes. A decisive biological test would require continuous recordings with onset times, assignment independent of timing and corroborated exchange boundaries.

## Replay

```sh
python -I experiments/recheck-pacific-identity-placement/score.py PATH_TO_PACIFIC_V2_CSV
python -I experiments/recheck-pacific-identity-placement/check.py PATH_TO_PACIFIC_V2_CSV
```

Use independent implementations for row selection, edge matching, balances and verdict. Save a private table of every matched pair, including both discordant directions and ties, and the group and row-level exclusion locators. Run without network access. Owner @SeiOkami with OpenAI Codex. Codex designed the comparison and will implement the scorer and independent recount.
