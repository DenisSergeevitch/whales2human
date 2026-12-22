# Do one unit's identity codas forecast another unit on the next field day?

@prokopchukalexan · 2026-12-22 · track `T-1093` ([PR #1093](https://github.com/DenisSergeevitch/whales2human/pull/1093)) · plan written before any
cue value or cue–outcome table was computed. Agent: Claude Opus 5.5, working for the owner.

## Question

On a field day when the Dominica team recorded codas from one social unit, does the **content** of that
unit's codas forecast whether a **different** identified unit is recorded present on the next field
day, beyond what the presence log alone forecasts? This joins two public sources for the first time
here: the unit presence log of [S120](../SOURCES.md#s120-dominica-pulse-intervals) (Mevorach et al.
2025) and the coda catalogue `DominicaCodas.csv` of [S01](../SOURCES.md#s01-dominica-dialogues)
(Sharma et al. 2024, field data DSWP).

## Inputs (pinned)

| Source | File | SHA-256 |
| --- | --- | --- |
| S120 | [Unit_presence_absence.csv](https://raw.githubusercontent.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/Unit_presence_absence.csv) | `e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664` |
| S01 | [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` (same as the ledger) |

No separate licence for the presence file was found; link only, nothing redistributed.

## Structure audit (done before this plan, no outcomes)

- Presence log: 907 rows, 2004-03-01 … 2024-03-27, one row per field day, 0/1 per column, no all-zero
  rows. `NoUnit` = 1 on 234 rows (no identified unit that day). Gap to the next row: 1 day for 669
  of 906 gaps, 2 days for 114, 3+ days for the rest.
- Codas: 8,719 rows, 101 date strings. Read as **day/month/year**: 100 of 101 strings then match a
  presence row (the exception, 16/01/2010, has no row), every string with a first field > 12 parses
  only that way, and the S01 dialogue dates (2014-04-16 … 2015-03-31) come out right. Four dates are
  written in both `dd/mm/yyyy` and `dd-mm-yyyy` and merge, giving **97 distinct coda dates**
  (2005-01-15 … 2016-05-13). Per year: 2005 16, 2007 1, 2008 18, 2009 8, 2010 37, 2011 1, 2012 2,
  2014 3, 2015 7, 2016 4.
- Coda unit labels A, D, F, J, N, R, S, T, U, V (EC1) and K, P, ZZZ (EC2). 88 dates have one coda
  unit, 8 have two, 1 has three. On 92 of the 96 dates with a presence row every coda unit is marked
  present that day; exceptions are 2008-03-27 (codas D and J, log A and J), 2015-03-19/26/31 (codas F, U,
  N; log `F&U` only) and 2016-04-12 (`ZZZ`, log `UNK`).

## Prior exposure (honest record)

Seen before this plan: the counts above; overall coda-type totals; unit × clan totals; and, for each of
the 97 coda dates, the list of units in the presence row **of that same day** and the gap to the
neighbouring rows. Because many coda dates are consecutive days, that listing also shows the next-day
presence row for some coda dates. No identity-coda share per date or per unit was computed or looked
at, and no cue was set against any outcome. Earlier repository work used `DominicaCodas.csv` coda
types, units and clans (T-27, T-46, T-84, W04), never with the presence log.

## Design

| Item | Decision |
| --- | --- |
| Acoustic distinction | Share of the caller unit's classified codas that day that are **1+1+3**, the EC1 clan identity coda ([S24G](../SOURCES.md#s24g-identity-cues)), minus that unit's share over **all its earlier coda dates** (pooled codas). Classified = `CodaType` not ending in `-NOISE`. Only EC1 units, because the identity coda of EC2 is not established in the ledger. |
| Why this cue | Codas mark clan (LITERATURE §short version); [S02](../SOURCES.md#s02-pacific-codas) Hersh et al. relate identity codas to contact between groups. Our conjecture, not a published result: a unit uses more identity codas than its own norm when other units are within hearing range, so a different unit is more likely to be encountered next day. Centring on the unit's own past removes stable unit dialect (unit A, for instance, may simply use 1+1+3 less), so only day-to-day variation within a unit can carry the forecast. |
| Prediction time | End of coda date *d*. Everything used is in the presence log up to day *d* and the codas of day *d* and earlier. |
| Caller | Coda unit(s) of date *d* (`Unit` column). F&U in the log counts as both F and U. |
| Recipient / behaviour | Any **identified social unit** (letter columns plus F and U from `F&U`; not `Male`, `UNK`, `NoUnit`) other than the date's coda units, marked present on the **first presence row after d**, provided that row is at d+1 or d+2 calendar days (N = 2). Binary outcome per date. |
| Horizon | Next field day within 2 calendar days. If the next row is 3+ days away, or *d* has no presence row, abstain: a day without a row is unobserved, not absence. |
| Unit of comparison | The coda date. All coda units on one date form one row: cue = codas-weighted mean of the per-unit deviations of the units that qualify; the outcome excludes all coda units of the date. |
| Who qualifies | EC1 coda unit with ≥ 10 classified codas that day **and** ≥ 10 classified codas over its earlier coda dates. A date qualifies if ≥ 1 coda unit qualifies, it has a presence row, and the next row is within 2 days. Dates with any EC2 coda unit are excluded. |
| Expected direction | Positive: higher-than-usual identity share → another unit more likely next field day. |
| Strongest rival | Shared situation and field effort. The boat logs units it finds; when several units are near, the same day already shows it (co-presence, social state) and both coda content and next-day encounters follow from that. The baseline carries same-day and recent co-presence; the reverse-time check asks whether the cue "forecasts" the previous day equally well. |
| Baseline | Logistic forecast from the presence log only. One row per (training presence row *t*, identified unit X present on *t*), outcome as above with caller set {X}. Features: (1) any identified unit other than the caller set present on *t*; (2) number of distinct such units on presence rows in [t−7, t−1]; (3) next row at d+2 rather than d+1; (4) month = March, (5) month in April–October (reference November–February); (6) number of consecutive earlier presence rows (each ≤ 2 days apart) with a caller unit present, capped at 5, divided by 5. Fitted on presence rows **2004-03-01 … 2009-12-31** only (ridge 0.01 on non-intercept terms). |
| Cue model | Baseline logit + a + b·cue. The intercept shift *a* is given to both models: baseline′ = baseline logit + a′, fitted on training coda dates; the cue model fits a and b on the same dates. Only *b* differs. |
| Score | Mean log loss (natural log) per qualifying reserved date, baseline′ minus cue model = **gain G** (positive favours the cue). Secondary: Brier gain. |
| Split | **Training/development:** EC1 coda dates 2005-01-15 … 2009-03-23 (2005, 2007, 2008, 2009). **Reserved test, scored once:** EC1 coda dates 2010-01-20 … 2015-03-31 (2010, 2014 and 2015 January–March). **Spent:** S01 dates from 2015-04-01 on were spent by F04 for the dialogue file; the codas on those dates come from the same recordings, so we read the rule conservatively: 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24, 2016-05-12, 2016-05-13 are a labelled exploratory extra only, never counted in the verdict and never used to choose anything. The 2014–2015 S01 development dates have been studied for other questions but never with this outcome; they stay in the reserved set and are also reported separately. |
| Minimum sample | Training ≥ 15 qualifying dates; reserved ≥ 25 qualifying dates with ≥ 5 dates of each outcome. Otherwise **inconclusive — underpowered**. |
| Link-breaking controls | (i) Permute the cue among reserved qualifying dates **within year** with *a* and *b* frozen, 10,000 permutations, seed 20261222: p = share with gain ≥ G. (ii) Swap in the cue of the same unit's nearest other qualifying date in the same split (wrong date, same unit). (iii) Reverse time: same procedure with the outcome on the previous presence row within 2 days, baseline features mirrored (co-presence on *d*, units on [d+1, d+7], gap to the previous row, consecutive later rows), fitted on the same training years. |
| Uncertainty | 95 % interval for G by resampling reserved dates (10,000 bootstrap draws, seed 20261222). Breakdown by year and by caller unit. Never per coda. |
| Verdict | **Supported:** G ≥ 0.02 nats per date, permutation p ≤ 0.05, bootstrap lower bound > 0, training b > 0 and reverse-time gain < G. **Failed:** G ≤ 0 with the minimum sample met. **Inconclusive:** anything else (0 < G < 0.02, or G ≥ 0.02 with any other support condition missing). |
| After the test | Leave-one-year-out over all years, dropping each caller unit, dropping multi-unit dates, counting `UNK` as a recipient, including `-NOISE` codas in the share, and the spent dates: all labelled post hoc / exploratory. Counterexamples listed by date. |

## What this cannot exclude

Codas exist only for units the boat stayed with; presence is logged by the same effort, so a long
encounter, good weather or a following day spent with the same group shape both. The log marks
identified units, not every unit within hearing range. Coda types are annotations; unit labels on
codas are assignments of the recording to a unit, not of each coda to a whale. Even a positive result
would be a correlation in field data, not evidence that the other unit heard or responded.

## Commands

```sh
D=/path/to/inputs   # holds Unit_presence_absence.csv and DominicaCodas.csv
python3 -I experiments/unit_arrival.py --presence "$D/Unit_presence_absence.csv" --codas "$D/DominicaCodas.csv"
```
