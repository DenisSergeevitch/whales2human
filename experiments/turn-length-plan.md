# Plan: does one whale's run of codas predict the length of the next whale's run?

Frozen before any turn length, turn-length association or forecast score was computed. Owner and PR number unassigned (local run without GitHub access).

## Question

A **turn** is a maximal run of consecutive annotated codas from one local role in one annotated segment (`REC` in [S01](../SOURCES.md#s01-dominica-dialogues), `Recording` in [S05](../SOURCES.md#s05-birth-encounter)). No coda from another role starts between them. When role A has just made a run of `L_A` codas and role B starts a run, does `L_A` predict how many codas B makes before another role starts (`L_B`)? Does it add anything to B's own previous run length and the local exchange state?

- **Acoustic distinction:** the number of codas in A's completed turn (1, 2, 3, …).
- **Caller / recipient:** A is the role of the immediately preceding turn. B is the role of the target turn (B ≠ A). Roles are local to a deployment or segment. Role 1 in S01 is presumed to be the tag wearer. Other roles can pool animals.
- **Prediction time:** the start of B's first coda in the target turn (`t0`).
- **Behaviour and horizon:** `L_B`, the number of codas in B's target turn. The turn ends when another role's coda starts. There is no fixed clock horizon, but every within-turn gap must be short (see coverage).
- **Expected direction (hypothesis):** positive. Longer runs by A are followed by longer runs by B (turn-length matching).
- **Strongest rival:** shared state. Both runs grow or shrink together because of the local exchange mode (for example, chorusing versus alternation, the number of active voices or annotation density), without A's run informing B. B's own habit is a second rival.

## Units, eligibility and coverage

- **Duplicate views.** Use one tag per S01 development date, the tag with the most rows: sw14_106a, sw14_114b, sw14_119a, sw15_061b, sw15_078a, sw15_085a and sw15_090a. Other tags on the same day are not used. S05 is one encounter with 17 segments.
- **Coda times.** Start is `TsTo` (S01) or `TfS` (S05). End is start plus the sum of the positive ICIs. Codas are ordered by start within a segment.
- **Attribution conflict.** Two codas in one segment that start within 10 ms of each other with different roles are an attribution conflict. A target is excluded if any of its five turns contains a conflict coda (B's previous turn, the turn before A, A's turn, the target and the turn after it).
- **Coverage (missing annotation is not silence).** Use gap limit `G = 10 s`. A turn is **closed** only when:
  1. every gap inside it (next start − previous end) is ≤ G;
  2. it is preceded by a coda from another role that ended at most G before its first start (after the start is fine if the codas overlap);
  3. it is followed by a coda from another role that starts at most G after its last end.
  A turn at a segment edge or next to a longer gap is **open**. Its length is unknown, not short. Unknown outcomes are excluded and counted. They are never coded as `L_B = 1`.
- **Target eligibility.** The target turn B is closed. A's turn is closed and immediately precedes it. B has an earlier closed turn in the same segment that ended before `t0`. That turn is B's previous turn, the most recent one.
- **No look-ahead.** A's last coda must have **ended** before `t0`. If B starts while A's last coda is still in progress, the target is excluded as an "overlapping handover". All features below use only codas that ended before `t0`.
- **Exclusion accounting.** Every turn that starts a B run counts as a candidate. Each candidate is retained or excluded with the first failed reason, in this order: no preceding turn, conflict, A open, A not finished (overlap), target open, no closed previous B turn. The script prints a reconciled total.

## Forecast and comparison

Outcome `y = log L_B`.

- **Baseline features**, all available at `t0`:
  - intercept;
  - `log L_Bprev`, B's previous closed turn;
  - `log` of the mean length of all closed turns in the segment that ended before `t0`, excluding A's turn (if A's turn is the only one, use B's previous turn length);
  - `log(1 + n60)`, where `n60` is the number of codas from any role that ended in [`t0` − 60 s, `t0`).
- **Cue model:** the baseline plus `log L_A`.
- **Fitting:** ordinary least squares, leave one date out over the seven development dates. Fit on six dates and score the seventh.
- **Score:** squared error of `y`. The saving is baseline MSE − cue MSE on each held-out date. The primary statistic is the **date-mean saving**, each date weighted equally.

### Controls

1. **Within-segment shuffle.** Permute `log L_A` among the eligible targets in each segment, refit leave one date out and recompute the date-mean saving. Use 1,000 permutations with seed 20261220. The one-sided p-value is (1 + #perm ≥ observed) / 1001.
2. **Future placebo** (deliberate look-ahead, never a forecast). Replace `L_A` by the length of A's next closed turn after the target. If the placebo saves as much as the cue, the result is consistent with shared state. It cannot identify the cause.
3. **Dominant date.** Drop the date with the most eligible targets from both training and evaluation, refit leave one date out on the other six and report the date-mean saving.
4. **Descriptive check by date.** For each date: eligible targets, mean `L_A`, mean `L_B`, fraction with `L_B = 1` and the Spearman correlation of `L_A` with `L_B`.

### Transfer (frozen model, scored once)

Fit both models on all seven development dates and apply them unchanged to S05 (eligibility identical). Report the saving by segment and the segment-mean saving over segments with at least five eligible targets. S05 has already been used by other analyses (W01, T-11, #62 and others). It has not been used for turn length. It is one encounter, not independent biological replication.

The six later S01 dates (2015-04-01 onward) were spent by F04. They are **not** scored.

### Sensitivity

Pre-registered only. These do not change the verdict.

- `G = 5 s` and `G = 20 s`.
- Allowing overlapping handovers, with A's length counted as A codas that ended before `t0` (dropping the target if that is zero).
- Count outcome scored by absolute error of `exp(prediction)` against `L_B`.

## Decision rule

- **Data floor:** at least 150 eligible development targets and at least five dates with at least 10. Otherwise the result is **inconclusive** for lack of data.
- **Failed:** the development date-mean saving is ≤ 0.
- **Candidate (supported in development):** the date-mean saving is ≥ 0.005 (log² units), it is positive on ≥ 5 of 7 dates, the shuffle p is < 0.05 and the saving is still positive with the dominant date dropped. Transfer is then required as well: the S05 segment-mean saving must be > 0. A development candidate that fails transfer is reported as **failed transfer**.
- Anything else positive is **inconclusive**.
- Even a candidate would show a timing-free association in partial annotations. It would not show that B heard A or that turn length carries meaning.

## Data already examined

- I have read the S01 and S05 column layouts, row counts per tag and role, the per-date tag inventory, that `TsTo` is sorted within each `REC`, and that 18 pairs of rows in one `REC` start within 10 ms of each other. I have also seen the `nClicks` histogram.
- Earlier work on these same dates (listed under Prior work) has been read as reports.
- No turn length, run structure or association between roles' runs has been computed or viewed. Analysis is **exploratory** with respect to the encounters (heavily used dates), but the endpoint is new.

## Prior work checked

Closest open PRs and local results, and why this differs:

- **#15, #38, #130.** These copy or forecast the click count *within* a coda. Here the count is codas per turn.
- **#33, #47, #51, #92, #111, #117.** These predict *who* starts next or a role switch at a coda. Here the role order is given, and the prediction is how long B keeps the floor.
- **#131 and local result auto-20261220-1522.** These ask whether a matched reply keeps the *other* whale calling. That is a binary outcome, inconclusive under coverage. Here the outcome is the length of a closed run, with open runs excluded.
- **#151.** This predicts the *duration* of another role's next series of clicks. Here the outcome is the number of codas in a turn.
- **#124, #138, #110, #45, #69, #19, #23.** These study reply latency and timing. This plan does not use timing as an outcome.
- **#135, #117, local results auto-20261220-1544 and t04-turn-matching.** These study type copying and type switching. Coda type is not used here.
- **#114.** This reconstructs hidden series. It is not a turn-length forecast.

None of the 155 PRs in the 2026-12-20 snapshot defines turns or forecasts run length.

## Sources

[S01](../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024 dialogues, development dates only. [S05](../SOURCES.md#s05-birth-encounter) Aluma et al. Haifa annotations. Hashes come from [inputs.sha256](inputs.sha256). The research loop follows [S12](../SOURCES.md#s12-autoresearch). No new data.
