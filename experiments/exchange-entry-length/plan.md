# Plan: does a quick second voice forecast a longer exchange?

Branch `exchange-entry-length` · lane pattern-exchange · owner: the contributor's GitHub handle (to fill in at submission) · agent: Claude Code (Claude Opus 5.5) following the bundled autoresearch skill. Written 2026-12-25 before any entry gap or exchange length was computed.

## Question

Two sperm whales trade codas in an exchange. At the moment a second whale first comes in, does **how soon it comes in** (its entry gap after the opener's latest coda, negative when it overlaps) forecast **whether the exchange runs on**, beyond what the opener's own calling and the recording context already say?

Expected direction: a shorter entry gap (or an overlap) goes with a longer exchange. A quick entry would mark an engaged partner; a slow, hesitant entry would go with a short exchange.

Strongest competing explanation: **each whale's own calling rhythm and the general activity.** A fast-calling opener in a busy chorus will be followed quickly by chance and will also keep a run going. The rival model therefore holds the opener's coda count, pace and coda duration, the time it has been calling, the activity in the recording before the exchange, and who wears the tag. What this rival cannot hold: the second whale's own pace (it has only begun one coda at prediction time). That limit is stated in the result.

## Stage and check

Stage 2 **Pattern** (forecast the sound itself), check **held**, for a new pattern of exchange form. The stage is already at level 3 because of W01, so passing this check adds a second held pattern but **does not move the bar**. The bar's next check for Pattern is *settled* for W01, which this study does not test. Exact result that would pass *held*: see "Verdict" below (positive held-out gain, date-bootstrap lower bound above 0, negative cue coefficient, within-date shuffle tail below 0.05, at least 30 scored test exchanges).

## Data

[S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues), `sperm-whale-dialogues.csv` from Project-CETI/sw-combinatoriality at commit 7228c8e, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (matches [inputs.sha256](../inputs.sha256)). 3,840 rows, 219 REC excerpts, 22 deployments. Columns used: `REC`, `nClicks`, `Duration`, `Whale`, `TsTo`.

Deployment → date (first six characters of `REC`):

- Development (fit): 2014-04-16 sw106a/b; 2014-04-24 sw114a/b; 2014-04-29 sw119a/b; 2015-03-02 sw061b; 2015-03-19 sw078a/b/c; 2015-03-26 sw085a; 2015-03-31 sw090a/b.
- Test (scored once): 2015-04-01 sw091a/b; 2015-04-07 sw097a; 2015-04-10 sw100a/b; 2016-04-24 sw115b; 2016-05-12 sw133a/b; 2016-05-13 sw134a.

These are the [launch splits](../README.md#which-recordings-count). The six test dates were **already scored by F04 and many later studies** of other outcomes, so they are not blind recordings. They were not used to choose anything in this plan. A pass is "held on recordings not used to choose the rule", not a biological replication. The same events may appear on S19A, S81A and S06 views of these tags; none is used here.

Already examined by me: only structural counts (rows per deployment, Whale label frequencies, REC counts, start-time ordering). No entry gaps, exchange lengths or their relation.

## Definitions (every rule)

1. Rows are read in file order and grouped by `REC`. Start `s = TsTo` (s), end `e = s + Duration`. Rows with nonpositive `Whale`, non-numeric `TsTo` or `Duration` are dropped and counted. Starts are sorted within REC (they are already monotone).
2. **Exchange**: a maximal run of rows in one REC in which each start is at most **G = 10 s** after the previous start.
3. **Opener** A = `Whale` of the exchange's first row. **Entry** = the first row in the exchange whose `Whale` differs from A; its whale is B. An exchange qualifies only if it has an entry.
4. **Prediction time** = start of the entry row. Only rows before the entry row (all by A) are used for features, plus the entry start time and B's label.
5. **Cue**: entry gap `E = s_entry − e_last`, where `e_last` is the end of A's last row before the entry. Negative E = B starts while A's coda is still sounding. E is clipped to [−2, 10] s.
6. **Rival features** (all known at prediction time):
   - `log nA`, nA = number of A rows before the entry;
   - A pace: log of the mean start-to-start interval of A's rows before entry if nA ≥ 2; if nA = 1, the development mean of this quantity is imputed and flag `single = 1`;
   - log Duration of A's last row before entry;
   - `log(1 + T)`, T = entry start − exchange start;
   - `A_wearer` = 1 if A's Whale is 1 (Whale 1 is the tag wearer in this table), `B_wearer` likewise;
   - prior activity: `log(1 + number of rows in the same REC that start in the 120 s before the exchange start)`;
   - `first` = 1 if the exchange begins at the REC's first row (opener may not be the true opener).
7. **Outcome**: further = number of rows in the exchange after the entry row (any whale). **K** = max(2, ceil(median of further over all qualifying development exchanges)), computed by the script from development rows only and printed. Y = 1 if further ≥ K.
8. **Abstain (censored)**: the exchange's last row is the REC's last row and further < K (the excerpt ended before we could see whether it reached K). Counted and reported by date. An empty interval inside a REC is taken as a gap in annotated calling only; the table is a partial annotation, so "end of exchange" means end of annotated calling.
9. Unit = exchange. Views of one event on two tags of one date are not merged in the primary; all inference is by date, and a sensitivity keeps one tag per date.

## Model and score

- Features standardized with development means and SDs. Logistic regression with L2 penalty λ = 1.0 on the slopes (not the intercept), fit by Newton iterations.
- Rival R = the rival features of item 6. Full F = R + cue E.
- Both fitted once on all development exchanges, then frozen.
- **Score** = mean over scored test exchanges of `logloss(R) − logloss(F)` in nats (positive = cue helps).

## Verdict (decided before scoring)

**Held (pass)** only if all of:
1. at least 30 scored test exchanges on at least 4 test dates;
2. mean gain > 0;
3. date bootstrap (resample the test dates with replacement, 10,000 draws, seed 1) 95% interval lower bound > 0;
4. the cue coefficient in F is negative (shorter gap → longer exchange);
5. within-date shuffle of E among scored test exchanges of the same date (frozen model, 10,000 draws, seed 2): share of shuffled gains ≥ observed below 0.05.

**Fail**: gain ≤ 0, or the cue coefficient is positive. **Inconclusive**: gain > 0 but 3 or 5 fails, or 1 fails (underpowered).

## Secondary and sensitivity (reported, do not change the verdict)

- Leave-one-date-out on the 7 development dates (exploratory, these are the fitting dates).
- G = 6 s and G = 15 s (K recomputed on development for each).
- One tag per date: the deployment with the most rows on that date (dev: sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a; test: sw091b, sw097a, sw100b, sw115b, sw133b, sw134a).
- Exclude exchanges with `first = 1`.
- Overlap-only contrast: share Y = 1 among test entries with E < 0 versus E ≥ 0.
- Per-date gains and counterexamples (the largest negative contributions).

## Closest work (searched open-prs.tsv for exchange, overlap, reply, answer, join, end, turn, dialogue)

- #1281 (T-1281, last word): whether the opener ends the exchange, beyond share of calling. Retired. Different outcome (who ends), no entry-gap cue.
- #2937 (T-2937): seven dialogue forecasts on S19A beyond history/cadence, none passes. Its endpoints are not listed in the PR summary I can read; this study uses a single pre-declared cue (entry gap) and outcome (exchange length after entry) on S01 with a dev → later-date split.
- #104 (T-104): rate of starts just after or overlapping another's coda. That is how entries are timed, not what they forecast.
- #2919 (T-2919): which of two neighbouring waits ends first. Different outcome (waits between calls).
- #1534 (T02): second voice's reaction to short, long or overdue intervals. The cue there is the first voice's interval; outcome is the second voice's clicks.
- #380 (T-380): matching coda type and reply speed. Reply speed is the outcome there; here it is the cue.
- #3022 / #2996: previous overlap and the next activity label. Overlap as cue, but outcome is a later activity label, not exchange length.
- Done and excluded by the lane: T-737 and [paired starts](../../discoveries/paired-starts.md).

Encounters shared: all 13 dialogue dates are shared with F04, next-role (T02) and many S01/S19A studies. Distinguishing observation: if entry gap adds held-out log-likelihood beyond the opener's own count, pace, duration, elapsed time and prior activity on dates not used to fit, the "own rhythm plus activity" rival does not account for exchange length.
