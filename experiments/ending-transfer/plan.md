# Plan · Does the opening of a call tell when it ends, outside Dominica?

@danissimov with Claude Code (Claude Fable 5.2) · written 25 December 2026, before any gap of the target tables was read by a program

## Question

Off Dominica the first two gaps of a call narrowed down how long the call would still last ([T03 · Anticipated ending](../../theories/failed/anticipated-ending.md): +21.0% and +18.7% on held-out dates, exploratory, same whales). A listener could use that only if it is a property of sperm whale calls and not of one family's habits.

**Prediction.** A forecast made from Dominica calls alone, and not refitted, tells how long a Pacific and a Mediterranean call will still last at its third click. It does so better than the same Dominica calls without the opening, and better than their tempo alone.

## Closest results and what would tell them apart

- [W01](../../discoveries/closing.md) forecasts the end of rapid sequences from a long late gap, at click nine or later. This plan forecasts at click three, for every call, before any late gap exists.
- [Third-click timing](../../discoveries/watkins-pace.md) extrapolated gaps three and four linearly from the first two and scored only calls that reach five clicks. It lost to a constant. Here the number of clicks is unknown to the forecast, calls of three clicks count, and a constant (the forecast without the opening) is the first comparator.
- [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850), [T-719](../../theories/failed/tempo-scale.md) and [T-2931](https://github.com/DenisSergeevitch/whales2human/pull/2931) relate tempo to the last gap or to duration inside calls of a known type and count. That count is known only when the call is over.
- If only tempo carried over, the tempo-only forecast would do as well as the full one. If the link were a habit of the Dominica families, the full forecast would not beat the Dominica calls without the opening in other seas.

**Shared encounters.** None between training and targets by the repository's [overlap table](../../SOURCES.md#which-recordings-overlap): S19A shares calls with S01 and S28V only. S02 and S782M share none. S02 and S03 both hold Galápagos recordings, of disjoint years.

## Data

| Role | Source | Calls used |
| --- | --- | --- |
| Training, fixed | [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…069856`, one tag for each of 14 dates: `106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a` | every row of every role that is eligible |
| Target 1 | [S02](../../SOURCES.md#s02-pacific-codas) Pacific, version 2, SHA-256 `96bbf264…7a84acf` | rows with a full date |
| Target 2 | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, SHA-256 `67148f6e…be2d71` | rows flagged `clean` |
| Target 3, reported only | [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos 2023, SHA-256 `7836c5e6…c638d` | all rows |

**Eligible call.** At least three clicks. Every declared gap is present and above zero. The first two gaps are from 15 to 600 ms. In S03 the number of clicks is one more than the number of gaps above zero, and gaps are read as milliseconds if the median first gap is above 5.

**Outcome.** R, the time from the third click to the last click, in seconds: the sum of gaps three and later. It is 0 for a call of three clicks.

**What I had seen before writing this.** The column names of the three target tables, counts of dates, flags, areas, clans and click numbers, and the first two data rows of S02 printed by a shell command. No program had read a gap of a target table. S19A had been used in all my earlier tests. What others published about S02 and S782M in this repository is known to me in outline: both hold many regular calls, and the Mediterranean table is mostly calls of four clicks.

## Forecasts

Each gives a set of values of R, read as a probability distribution with equal weights.

| Name | Uses | Values |
| --- | --- | --- |
| **Full** | Dominica, the opening | R of the 32 training calls nearest in (ln g1, ln g2), Euclidean distance, ties by order in the table |
| **No opening** | Dominica | R of all training calls |
| **Tempo** | Dominica, the span | R of the 32 training calls nearest in ln(g1 + g2) |
| Local, no opening | the target's other dates | R of all eligible calls on other dates of the same table |
| Local, full | the target's other dates, the opening | R of the 32 nearest calls on other dates of the same table |

The first three never see a target outcome. The two local ones are for scale and do not enter the decision.

## Score

CRPS of each forecast for each call, in seconds: mean |x − R| over its values less half the mean |x − x′| over pairs of its values. Calls are averaged inside a date, then dates with at least 10 eligible calls are averaged with equal weight. **Gain** of Full over a comparator = 100 × (1 − Full / comparator). The 95% range comes from 10,000 resamples of dates, seed 20261226.

## Decision

For S02 and for S782M separately:

- **HELD** if the gain over No opening is at least 5% and the gain over Tempo is at least 2%, both lower limits are above 0, and Full is better on more than half of the dates against each.
- **FAILED** if the gain over No opening is 0 or less.
- Otherwise **UNDECIDED**.

**Transferred** only if HELD in both. S03 is reported and decides nothing. No rule changes after the first target score.

## Before the score

Run on Dominica alone, each date forecast from the other dates without the tags of the same wearer (`078a`/`085a`, `114b`/`133a`, `091a`/`097a`):

1. The three forecasts and their gains, to see what the procedure does at home.
2. The same after R is shuffled among the training calls. The gains must vanish.

Synthetic tests check the CRPS, the neighbours, the date weights and the decision.

## Attempts to disprove, fixed now

Reported whatever they show. None changes the decision.

1. **Local knowledge.** Full against Local, no opening. If knowing the usual lengths of the place does as well as a foreign opening rule, the transfer is of little use to a listener there. And the share of the Local, full gain that the Dominica forecast reaches.
2. **Openings moved.** Each target call gets the opening of another call of its table, drawn at random. The gain over No opening must vanish.
3. Without calls of three clicks. Calls of five or more clicks only (hindsight, descriptive).
4. By Pacific clan and by area, by Balearic and Hellenic. With contaminated Mediterranean calls. With 8 and 128 neighbours.
5. Every call counted once instead of every date.
6. Gaps of the training calls rounded to 1 ms, the resolution of the Pacific table.
7. A second program, sharing no code with the first, rebuilds every count and score.

## Limits known now

- The forecast is made with a complete, annotated call in hand. Which clicks belong to the call was decided by people who saw its end.
- No caller is identified in the targets, and dates of one area may hold the same whales. Dates are resampled, not whales.
- This is about the sound alone. It does not show that any whale uses the forecast.
