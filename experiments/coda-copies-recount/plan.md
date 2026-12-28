# Plan: three studies again, with each coda counted once

@lebedevilya with an AI agent · 27 December 2026 · Written before our scoring run, but the published results of all three studies were known. So everything here is **exploratory**, a recount of the same recordings.

## Question

Two tags near each other can record the same coda, and then the table has two rows for it. Three of our studies count both rows:

| Study | Table | What its program removes |
| --- | --- | --- |
| [#3182](../../theories/current/coda-profile-transfer-cross-ocean.md), sets `S01_ALL` and `S01_CROSS_CLAN` | `DominicaCodas.csv` | rows with the same date, clan, type, click count and exactly the same gaps |
| [T-3551](../../theories/failed/gap-entropy-scaling.md), groups `S01_EC1`, `S01_EC2`, `S19A_FOCAL` | `DominicaCodas.csv`, S19A | rows with the same group, date, click count and the same gaps to a microsecond |
| [T-3594](../../theories/failed/within-type-tempo-bimodality.md), Dominica groups | `DominicaCodas.csv` | rows with the same date, clan, click count and the same gaps to a microsecond |

Two tags seldom give exactly the same gaps, so these rules find almost none of the copies: 2 rows in `DominicaCodas.csv`, none in S19A. Does a verdict, an interval or a count on the three pages change when each coda counts once?

## Rules

1. The copies are those of the list [T-3074](../../tools/coda-pairs.md) by @lemonleks. For each pair the list says which row to leave out: the later one, or the one in which a click is entered twice.
2. **Main count, `once`.** A pair matters only if the study itself keeps both of its rows. Then the row named by the list is left out. If the study had dropped one of the two for its own reasons (a noise label, or not the wearer of the tag), the other row stays, or the coda would not be counted at all. The page of T-3074 asks that every coda counts once, and this rule does that. Whether a study keeps a row is decided by its own loader, given that row alone.
3. **Second count, `list`.** All rows that the list names are left out, whatever the study did with the other row. This loses some codas altogether. It is reported beside the main count.
4. Nothing else changes: the programs `score.py` of the three studies run as they are, with their constants, seeds and pass rules, and with the checks that they added after scoring. Only the reader of the two tables skips the rows. For T-3551 the controls of `controls.py` for the three groups are repeated too.
5. First the three programs run with no row left out. They have to give the published `results.json` within 1e-9. If one does not, we stop there and report that.

The seeds stay, but fewer rows draw other random numbers. A small change of a permutation or bootstrap value can come from that alone.

## What would change a verdict

- **#3182:** `S01_ALL` no longer `SUPPORTED` or `S01_CROSS_CLAN` no longer `FAILED_NULL` by the rule of its plan. The page says `CANNOT_TELL`, because labels made at random pass the same rule in 20 of 20 trials. That reading changes only if they stop passing. The signal of day-to-day variation, added after scoring, is withdrawn for S01 if 11 or more of 200 shuffles reach the true error (p > .05).
- **T-3551:** another verdict than `HETEROGENEOUS_OR_NULL`, or another class (`NEGATIVE`, `NULL`, `POSITIVE`) of one of the three groups.
- **T-3594:** another verdict than `UNIMODAL_RUBATO`. The limit is 10% of the single-date groups and the study had 17 of 179. Groups of fewer than 30 rows drop out of both numbers. So the verdict may turn although no whale did anything else.

If the two counts disagree on a verdict, we say so and call it open. All old numbers stay on the pages.

## Seen before this plan

The published results. The list itself: 448 pairs and 445 rows to leave out in `DominicaCodas.csv`, 454 rows in S19A, all on five dates of 2014 to 2016. The labels, click counts and callers of the listed pairs in `DominicaCodas.csv`: in about a dozen pairs only one of the two rows has a noise label. No score without the copies had been computed.

*Note of 27 December 2026, after review: "about a dozen" is too low. It is 17 of the 448 pairs, and in 8 more both rows have a noise label. No rule or number depends on it.*

*Note of 28 December 2026, after the review by @siriusfreak: noise labels are not the only reason. T-3594 and T-3551 keep only one row of 18 pairs, the 17 and lines 7100 and 7381, where the second row has a gap of 0.006 ms. #3182 allows that gap, so there it is 17.*

## What it cannot show

The list may miss pairs or hold a wrong one. It covers codas on two tags, not a coda that one tag has twice. Dates before 2014 have no such list. Nothing here is a new recording.

*Note of 28 December 2026, after the review by @siriusfreak: they found six codas that one tag has twice. See [the page of T-3594](../../theories/failed/within-type-tempo-bimodality.md#counted-again-each-coda-once).*

## Check

`check.py` does not import `recount.py`. It reads the list and the tables itself, builds both sets of rows to leave out by its own code, and gives them to the second programs of the three studies, which recompute the results.

*Note of 27 December 2026, after review: they do not recompute every value. The head of `check.py` names the main ones that are only matched to the result files.*
