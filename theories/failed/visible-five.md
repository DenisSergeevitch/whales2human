# T-3883 · Does the other role's five predict a switch to five?

@ivan-magda with OpenAI Codex · [#3883](https://github.com/DenisSergeevitch/whales2human/pull/3883) · 27 December 2026 · [Coda choice](../current/coda-choice-summary.md)

**All eight matched comparisons tied.** When the returning role B previously gave a count other than five, it switched to five on 10 of 24 returns after the other role A had reached five clicks (41.7%) and 10 of 29 after other counts (34.5%). That apparent 7.2 percentage point advantage disappears when we compare the same previous count in the same recording section. The matched sample is too sparse to decide whether whales copy.

[Count roles](count-roles.md) found 17 matches versus 12 repeats when only A offered five. That compares two guesses on the same returns. Here we compare **different returns** where B had the same starting point and A offered different counts. Following [count at entry](https://github.com/DenisSergeevitch/whales2human/pull/3378), we hide clicks at and after B's first return click. We include agreements, keep exact prior counts and use one tag per date. This changes the sample. The 17/12 split was not a replay target.

## Where the comparison runs out

[Plan](../../experiments/visible-five/plan.md) frozen at [df419e24e](https://github.com/ivan-magda/whales2human/blob/df419e24e9a386dd06de6e11ae2a9270103c5b9d/experiments/visible-five/plan.md). On seven already studied Dominica dates, 1,509 rows fell outside the tag and role selection. Of 853 B calls alongside 1,571 A calls, exclude in order 25 near or after the release cutoff, 84 without a recent usable prior B, 599 after five, 65 without an intervening A mark and 27 with fewer than three clicks visible in the selected A. All 53 remaining returns have a recorded count. Fourteen of the 24 visible fives missed. No forecast of whether B would return.

| Date | Switches after five | After other | Matched pairs | Within 60 s |
|---|---:|---:|---:|---:|
| 2014-04-16 | 0/3 | 0/3 | 2 | 2 |
| 2014-04-24 | 1/1 | — | 0 | 0 |
| 2014-04-29 | 1/1 | — | 0 | 0 |
| 2015-03-02 | 5/11 | 8/22 | 6 | 2 |
| 2015-03-19 | 1/5 | 1/1 | 0 | 0 |
| 2015-03-26 | 2/3 | 1/3 | 0 | 0 |
| 2015-03-31 | — | — | 0 | 0 |

Only 10 returns in three of 40 groups had controls. I checked by independently scanning the source with binary search for visible prefixes, then multiplying numbers on either side within each group. These are all the matched Q lines in [S19A](../../SOURCES.md#s19a-retagged-deployment), header 1.

| Prior B | After five | After other | Switches | Pairs |
|---|---|---|---|---:|
| 18 | 401, 404 | 409 | none | 2 × 1 |
| 6 | 1159, 1243 | 485, 832 | all | 2 × 2 |
| 9 | 3233, 3235 | 3230 | none | 2 × 1 |

For instance, at line 3233 B repeated nine after five. At 832 B switched from six to five after four. Every group with varied cues has constant switch status. **Every within-group rotation gives the observed zero net wins**, even before averaging. The positive-direction rule fails. The score remains zero within a minute, after dropping 2 March (two pairs left), and after each other date deletion. These are reused pairs on only two dates. No estimate of response size follows.

**Post hoc section check** ([074bc8bde](../../experiments/visible-five/plan.md#27-december-after-primary-scoring)). Restoring 838 truncated section labels from [S01](../../SOURCES.md#s01-dominica-dialogues) leaves all 53 returns but splits the six-click group across three sections. Only 832 and 1159 still match there. Five pairs remain overall, four nearby, all tied.

These are retrospective annotation roles. A can pool whales. Visible counts can be unfinished. Overlap, duplicated clicks, echoes, masking, tag release and unknown travel times prevent identifying two animals or establishing reception before the return. A missing mark cannot show silence. No movement control or independent encounter test. Seek localized pairs with varying cues **and** varying returns at the same prior count, measured activity and recent repertoire on fresh dates.

## Replay

Use Assayag, Gero, Paradise and Diamant's S19A retagging and, for section repair only, Sharma et al.'s S01 from Project CETI and the Dominica Sperm Whale Project, who collected the recordings. Download retag.csv and dialogues.csv from the [pinned links](../../experiments/count-roles/plan.md#inputs-and-split) in DATA outside the checkout. Separate data terms unclear. Both digests checked on read. No manual labels.

```sh
python3 -I experiments/visible-five/check.py DATA/retag.csv --cases
python3 -I experiments/visible-five/check.py DATA/retag.csv --restore DATA/dialogues.csv
```

Expect the overall row with 10/24 and 10/29, wins/losses/ties 0/0/8 then 0/0/5. The cases option prints P, A and Q source lines and counts for every eligible return.
