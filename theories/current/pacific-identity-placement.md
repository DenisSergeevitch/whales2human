# T-3202 · Are Pacific identity codas more common at the beginning of a catalogue sequence?

**Unresolved.** Among the first and last quarters of matched Pacific repertoire-days, the share of codas carrying an identity label of their own clan was **28.66% early and 27.04% late** at equal click count. The **+1.62 percentage-point** difference had a one-sided p of **.163** under whole-year reversals and missed the frozen .05 cutoff.

[Plan fixed before scoring](https://github.com/SeiOkami/whales2human/blob/621b49a3d173c7547e1f51fac82c34a50ff2b4ef/experiments/recheck-pacific-identity-placement/plan.md) · [#3202](https://github.com/DenisSergeevitch/whales2human/pull/3202) · [Aggregate output](../../experiments/recheck-pacific-identity-placement/results.json) · [Replay](../../experiments/README.md#t-3202--pacific-identity-coda-placement)

## What was compared

[T-1985](long-hello.md) asks whether the first call has more clicks. [T-1334](identity-near.md) asks if clans avoid other clans' identity codas near those clans' recorded locations. Here the outcome is each clan's own identity coda share near the ends of the same catalogue sequence, holding click count fixed. Both parent results use the same archive. The 26 identity types from T-1334's audit were fixed before this comparison.

The early and late bands each cover the outer quarter of the calls sorted by the numerical suffix of their archive ID. The closest remaining typed row of the same click count is paired across edges until either edge runs out of that count. Rates weight pairs equally within a repertoire-day, repertoire-days equally within a date, dates equally within each year, and years equally. Flipping all edges together in a year preserves within-year dependence and every pair's click count. There were 21 years, 14 with nonzero contrasts. All 16,384 relevant reversal assignments were scored. The reverse one-sided tail was .837.

| Paired labels | Pairs |
| --- | ---: |
| Own-clan identity at the early edge only | 337 |
| Own-clan identity at the late edge only | 288 |
| Own-clan identity at both edges | 871 |
| Other typed coda at both edges | 2,318 |
| Total | 3,814 |

The pairs span 188 repertoires on 187 spent dates across seven clans. Raw pair counts and date- and year-weighted estimates can differ because a large catalogue group does not receive extra date or year weight. For example, PALI has 45 early-only pairs against 40 late-only but its weighted contrast is −9.10 points. Six clans contribute discordant pairs. The strict 26-label rule has no identity label for SH, so every SH pair contributes zero to the difference.

Of 24,237 source rows, 7,628 were paired. The comparison omitted 37 rows with incomplete or inconsistent dates, 682 with unsupported clan or area assignments, 59 in short repertoire-days, 11,873 in the middle of sequences, 339 with click counts outside the typed range and 3,619 without a same-count typed match at the other edge. The source catalogue does not measure silence between these entries.

## Checks

- The 2,424 pairs where source-file order and ID order identify the same edge members give +3.45 points. Agreement between two catalogue orders cannot establish true acoustic chronology.
- Removing the largest date drops 482 pairs and leaves +1.57 points. Removing each year separately gives +0.80 to +2.43 points. Removing each clan separately gives +0.55 to +3.36 points.
- Using all 32 labels from T-1334's wider reading on the same pairs gives +3.01 points. The 26-label rule remains the primary.
- A separate implementation reproduced the full output and the ordered pair digest. Replay can also recover every contrary pair, concordance and excluded record using a private output argument.

No discovery or progress check changes. Early catalogue placement could reflect annotation or recording selection, recurring callers, or which activities were sampled. Caller, recipient, signal arrival and the boundaries of real exchanges are unknown. A biological test needs continuously timed recordings, independently assigned sources and observers who can locate exchange starts and ends without using the coda type.

Source and collection credit belong to Hersh, Gero, Rendell, Cantor, Weilgart and colleagues and the Pacific field and archive teams. [S02](../../SOURCES.md#s02-pacific-codas) · Owner @SeiOkami with OpenAI Codex.
