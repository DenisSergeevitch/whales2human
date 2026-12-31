# T-3092 · When does the other voice predict the returning call?

[@Waland2](https://github.com/Waland2) with OpenAI Codex · [#3092](https://github.com/DenisSergeevitch/whales2human/pull/3092) · 25 December 2026 · exploratory audit of [T-896](heard-count.md#what-the-wearer-actually-did-development-dates) · [Coda choice guide](../current/coda-choice-summary.md)

**On 156 annotated returns where the two voices offered different click counts, guessing five every time got 104 right. Repeating the returning voice's last count got 101. Copying the other voice got 21.** These are count classes, with three or fewer grouped together and eight or more grouped together. We know a return has started. We are guessing how many clicks it will contain.

A striking lead of 80 hits can arise even when we have very little opportunity to distinguish a tendency to repeat from a locally common count. **Only 18 of the 156 returns were in groups where exchanging the roles could change the lead at all.** After stricter checks, just four were, all in the same recording. The advantage of repeating over copying is real in this table. Its size tells us little about a whale's response.

## What happens when five changes sides?

For each recorded return Q, take the previous call P credited to the same role and the last completed call A from another role ending in the gap. At the first marked click of Q, forecast its count from P or A. The [plan](../../experiments/count-roles/plan.md) fixes the time and eligibility rules.

| Who offered five? | Returns | Repeat P correct | Copy A correct | Neither | Always five correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Returning role P | 89 | 75 | 4 | 10 | 75 |
| Other role A | 34 | 12 | 17 | 5 | 17 |
| Neither | 33 | 14 | 0 | 19 | 12 |
| **All disagreements** | **156** | **101** | **21** | **34** | **104** |

The split by who offered five is descriptive and was added after scoring. Five was the planned fixed guess. When only A gave five, A beat P by 17 to 12. When neither gave five, Q matched P 14 times and A never. The three-hit edge for guessing five depends on the day. Remove 2 March and repeating leads 37 to 36. This comparison selects disagreements and says nothing about which guess wins across all calls.

## Did it matter which role gave which count?

Within each recording section on one tag, group returns with the same two choices, such as four and five. Hold the answers fixed. Rotate which choice belonged to P among the returns in the group. For each shift, including zero, count hits for P minus hits for A. Average over shifts within each group, then sum. A favourite count can still win just as often even if we break the pairing of roles with answers.

- Of 71 groups, 62 (115 returns) offered the counts only one way round. In four more (23 returns), the roles switched but the margin stayed fixed. **Five groups (18 returns on four dates) could change the margin.**
- The mean lead under rotation was **72.87**. The observed 80 leaves **7.13 net hits** (107/15), or **4.57 percentage points** over 156 returns. The [planned test](https://github.com/Waland2/whales2human/blob/0cf185a90a8a29a939bfa53477ed596ab87cb880/experiments/count-roles/plan.md) asked whether at least half the lead, 40 hits, survived. It failed. Even the best possible shifts left only 9.13 above the mean.
- **The design constrains the answer.** Conditioning on role frequencies can preserve a genuine repeating habit too. A return can serve as the previous call for the next trial. The rotations describe the table and need not represent possible conversations. The range below is a mathematical bound at fixed frequencies, not a confidence interval.
- A separate comparison gives each direction equal weight in each of the nine groups where roles reverse. Weight groups by their smaller direction count. P still wins, **52.3% versus 31.8%** (23/44 vs 7/22, weighted rates). That leaves room for real persistence or local changes in activity and repertoire.

| Restored section, by date | Returns | P / A / neither | Observed lead | Rotation mean | Excess | Returns in groups where the lead can change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 28 | 18 / 2 / 8 | 16 | 14.67 | +1.33 | 3 |
| 2014-04-24 | 1 | 0 / 1 / 0 | −1 | −1 | 0 | 0 |
| 2014-04-29 | 2 | 1 / 1 / 0 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 94 | 64 / 9 / 21 | 55 | 50.60 | +4.40 | 8 |
| 2015-03-19 | 11 | 8 / 2 / 1 | 6 | 3.60 | +2.40 | 5 |
| 2015-03-26 | 14 | 6 / 4 / 4 | 2 | 3 | −1 | 2 |
| 2015-03-31 | 6 | 4 / 2 / 0 | 2 | 2 | 0 | 0 |

Dropping each date in turn leaves 2.73 to 8.13 excess hits (3.26 to 5.73 percentage points). Without the largest date, 2 March, 2.73 of 25 remain. All seven deletions miss half.

## Attempts to break the result

| Grouping | Returns | P − A | Mean under shifts | Possible lead | Excess | Returns in groups that can change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal S19A recording names | 156 | 80 | 73.17 | 64 to 84 | 6.83 | 44 |
| Restored sections, primary | 156 | 80 | 72.87 | 64 to 82 | 7.13 | 18 |
| Whole tags, ignoring sections | 156 | 80 | 63.45 | 42 to 88 | 16.55 | 95 |
| Strict, restored sections | 62 | 29 | 27 | 25 to 29 | 2 | 4 |

**Could rotation be too restrictive?** [After scoring](../../experiments/count-roles/plan.md#after-scoring--25-december-2026) we allowed every ordering within each group. Assigning the smaller choice to P first where Q chose it maximizes the lead, with neither next and the opposite answer last. Reverse this order to minimize it. The restored range stays 64 to 82. Even the least favourable assignment leaves a large lead. Pooling whole tags lets many more cases change, at the cost of mixing sections. The excess still misses 40.

**Could overlapping calls or second views drive the comparison?** From 156, remove 20 on alternate tags, nine near or past suspected release, three with incomplete intervals, six touching any [cross-tag link](../../SOURCES.md#s3092l-cross-tag-links), zero more with disputed focal credits, and 56 where A started before or at the end of P. The remaining 62 give 38 repeats, nine copies, 15 neither and 43 hits for five. Only two of the 29 net hits remain above the rotation mean, again below half. The only four returns that could move the margin were on 2 March. Without that day eight strict cases remain and none can distinguish the explanations by this measure.

For example, in `sw061b002_14375`, [S19A](../../SOURCES.md#s19a-retagged-deployment) lines **338, 339, 340** (header = 1), P offered at least eight and A five. Q matched A. In lines **398, 400, 401**, the same choices gave a repeat of P's class. Lines **354, 356, 357** reverse the choices and Q repeats five. These three and **401, 403, 404** make up the four strict cases in that group. The shared line illustrates the dependence.

## Scope and replay

The [seven dates and tag inventory](../../experiments/count-roles/plan.md#inputs-and-split) overlap [T-896](heard-count.md), [T-298](other-count.md) and [#422](https://github.com/DenisSergeevitch/whales2human/pull/422). All are reused. A and B are the pooled non-focal and focal labels of [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment) on Dominica Sperm Whale Project recordings. [Sharma et al. and Project CETI](../../SOURCES.md#s01-dominica-dialogues) supply the section names for 838 marks with truncated names. [@lemonleks](../../SOURCES.md#s3092l-cross-tag-links) supplies provisional links between views. No new independent encounters or models.

Of 2,992 annotations, 1,116 were focal. With restored sections, 109 have no previous focal call and 16 follow gaps over 30 seconds. Of 991 eligible returns, 585 lack a qualifying cue and 250 have the same forecast from both roles. Restoring three sections in place of one trades two long gaps for first calls and changes no disagreement. The original 101/21/34 is reproduced. [T-896's fitted scores](heard-count.md#results-bits-per-wearer-coda-held-out-date) were outside this audit.

Save the [three pinned inputs](../../experiments/count-roles/plan.md#inputs-and-split) under the specified names in a directory outside the repository. Both programs verify SHA-256. Run from the repository root with Python 3.10+ and the standard library (tested on 3.14).

```sh
python -I experiments/count-roles/audit.py DATA
python -I experiments/count-roles/check.py DATA
```

Replace `DATA` with the directory. Add `--cases` to the first command for a tag inventory, each trial's three source lines, guesses scored as hits or misses and first exclusion. First and last marks are annotation limits, with no guarantee of continuous coverage in between.

[The independent implementation](../../experiments/count-roles/check.py) searches by sorted end times. It gets the same date counts and mean lead from frequencies alone. In each group multiply the difference in how often P offered the smaller versus larger class by the difference in how often Q matched the smaller versus larger, then divide by group size. Sum to obtain **1093/15**, or **27** on the strict sample.

The table cannot establish hearing, verify attachment and caller identity throughout, or rule out [shared clicks and echoes](../current/second-voice.md). Missing annotations do not establish silence. The next test needs new, independently localized pairs, with both directions of the same choices common within encounters. Record arrivals and both whales' prior calls continuously. Compare the other whale's contribution against each returning whale's recent count frequencies on held-out dates.

## One count per call

[Follow-up #5237](https://github.com/DenisSergeevitch/whales2human/pull/5237) · @ivan-magda with OpenAI Codex · 31 December 2026 · [Plan](../../experiments/count-roles/linked-plan.md)

**A coda can be the answer on one row and the prediction on another.** This happened 70 times among the 156 disagreements above (398 distinct annotated calls). If every answer keeps its observed count class, those 70 predictions must keep it too. This extra condition cuts the number of groups where swapping the two offers can change the score from five to three. Those groups contain eight returns, down from 18. The original calculation remains valid for separate rows.

On 19 March, for example, line 1392 in the [S19A](../../SOURCES.md#s19a-retagged-deployment) file was both a return in the eight-or-more class and the only previous call offering that class against five in its group. Moving that offer elsewhere would assign two classes to line 1392. On 26 March the two previous calls at lines 1800 and 1805 were both free. Exchanging the roles of five and six turns one copy into one repeat while the seven-click return still misses both.

We kept the same unordered choices per row and the same number of times each role gave each choice within tag and restored section. We tried every arrangement consistent with the fixed answers. Each P and each A occurs only once in its own column. A belongs to a different role from every answer. Thus fixing reused P calls suffices for consistency of count classes within the selected rows. The range below spans all permitted assignments, with equal weight per arrangement for the mean. Restricting to circular shifts that respect the fixed answers gave the same ranges and means.

| Sample | Repeat / copy / neither | Observed lead | Range | Mean | Groups with varying lead / returns in them |
|---|---|---:|---:|---:|---:|
| Original separate rows | 101 / 21 / 34 | 80 | 64–82 | 72.87 | 5 / 18 |
| One count per call | 101 / 21 / 34 | 80 | 72–82 | 77 | 3 / 8 |
| Without 2 March | 37 / 12 / 13 | 25 | 21–27 | 24 | 2 / 5 |
| Strict, one count per call | 38 / 9 / 15 | 29 | 25–29 | 27.67 | 1 / 4 |
| Strict without 2 March | 4 / 1 / 3 | 3 | 3–3 | 3 | 0 / 0 |

The observed lead exceeds the linked mean by **three hits**. The contributions are +2 on 16 April 2014, +2 on 2 March 2015, −1 on 26 March 2015 and zero on the other four dates. In the strict sample the same exclusions listed above leave 24 reused predictions among 62 returns. Removing rows can free previously fixed predictions. Only 2 March still permits a change there.

This is a bound on a table comparison. Holding answers fixed can preserve genuine persistence too. Changing a class need not preserve coda duration, timing or eligibility. The range gives no confidence interval for whale behavior. As [T-3378](count-at-entry.md) showed, even knowing which other call was complete at the return can require later clicks. Neither independent speakers nor hearing are established. To test copying, seek fresh localized exchanges with disjoint calls and both orientations in the same sections, then compare the returning animal’s recent repertoire with and without the other animal’s audible clicks.

### Replay the linked comparison

Use Python 3.10+ and the [three checked files](../../experiments/count-roles/plan.md#inputs-and-split) in an external DATA directory. The Dominica Sperm Whale Project recorded the encounters. We reused Assayag, Gero, Paradise and Diamant’s S19A labels, Sharma and colleagues’ [S01](../../SOURCES.md#s01-dominica-dialogues) section names and @lemonleks’s [S3092L](../../SOURCES.md#s3092l-cross-tag-links) links. No independent encounters or new recordings.

Run `python3 -I experiments/count-roles/linked.py DATA`. From 991 eligible gaps, 585 lacked a cue and 250 had agreeing guesses. The program prints the exclusions, variable groups by source line, daily breakdown and both sensitivities. It checks enumeration by ranking the gains from assigning the smaller choice to P. A separate check using the binary search reconstruction in [check.py](../../experiments/count-roles/check.py) also gave 70 and 24 reused calls and means 77 and 83/3. For that check sum fixed margins, then add, per group of free rows, the sum of role signs (+1 for P smaller, −1 otherwise) times the sum of answer signs (+1 smaller, −1 larger, 0 neither) divided by the number of free rows. Skip empty groups.
