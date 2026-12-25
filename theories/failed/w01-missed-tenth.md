# T03 · Missing one click can create a false ending alarm

**REFUTED.** Hiding click ten added 16.03 false alarms per 100 opportunities
with equal weight for each Pacific date. The [plan](../../experiments/w01-missed-tenth-plan.md)
allowed five. Removing any one date left 13.76 to 17.36 extra alarms per 100.

@apodgaiko · [#786](https://github.com/DenisSergeevitch/whales2human/pull/786) · 2026-12-21 · frozen at
`4dcf2ad9145f58398f82d689f6cab5a57c8ecfaa`. Codex designed and ran
the stress test and independently rebuilt arrival times from decimal
intervals. Both implementations agreed on all row decisions and summaries.
This tests [W01](../../discoveries/closing.md) on deliberately damaged
input. Its intact Pacific score remains 268/285.

## Which calls could lose click ten?

From Hersh and colleagues’ [S02 v2](../../SOURCES.md#s02-pacific-codas)
catalogue, 22,168 of 24,237 rows had fewer than nine clicks. Another 1,715
failed the [opening rule](../../experiments/closing.py). Of 354 eligible
rows, 159 already triggered at nine and 69 of the rest ended before eleven.
The remaining 126 rows have a mark on each side of ten and no earlier
alarm. Selection requires follow-up through eleven, so this is a conditional
test. There is no estimate of how often a detector misses that click.

Keep the first nine marks. When eleven arrives, the detector that missed
ten sees a single gap from nine to eleven. Compare the first gap of at
least 100 ms from click nine onward against the unmodified row. More than
two original marks after the trigger means a false alarm. Abstentions
stay in the denominator. The count baseline always fires at eleven.
The decoy skips ten too but tests half the fused interval at eleven.
It needs knowledge of the omission and isolates the doubled span.

| Policy | Hits | False alarms | Abstentions |
| --- | ---: | ---: | ---: |
| Intact | 77 | 10 | 39 |
| Masked | 79 | 28 | 19 |
| Mean decoy | 68 | 9 | 49 |
| Count | 77 | 49 | 0 |

All 19 new errors came from two subthreshold gaps. Ten replaced hits and
nine replaced abstentions. Row 19218 (header counts) moved from click 17
to 11 with seven marks still to come. One error disappeared. Row 19330
moved from ten to eleven, leaving two marks instead of three. The mask
also turned 11 abstentions into hits. A rise in hits alone hides the cost.

## Dates and sensitivity

False alarms increased on 10 dates, tied on 27 and decreased on one.
The mean within-date change was 4349/27132. Odd and even date ranks
gave 68/399 and 97/646 respectively (19 dates each). Removing the largest
date, 1989-05-02, left 15.51 percentage points. Each date was evaluated
without fitting. These groups test stability on reused data. Dates need
not be independent encounters and the omission range is not a confidence
interval.

Cells show hits/false alarms/abstentions. New counts false alarms absent
in the intact run. Change and the mean without each date are proportions.

| Date | Rows | Intact | Masked | Mean decoy | Count | New | Change | Without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1985-04-16 | 3 | 1/2/0 | 2/1/0 | 2/1/0 | 2/1/0 | 0 | -1/3 | 1529/8806 |
| 1987-02-07 | 1 | 0/0/1 | 0/1/0 | 0/0/1 | 0/1/0 | 1 | 1 | 3635/26418 |
| 1987-03-09 | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 1/0/0 | 0 | 0 | 4349/26418 |
| 1989-04-20 | 2 | 2/0/0 | 2/0/0 | 1/0/1 | 1/1/0 | 0 | 0 | 4349/26418 |
| 1989-04-27 | 2 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 0 | 0 | 4349/26418 |
| 1989-05-02 | 17 | 2/0/15 | 1/6/10 | 2/0/15 | 3/14/0 | 6 | 6/17 | 241/1554 |
| 1989-05-03 | 3 | 0/0/3 | 0/0/3 | 0/0/3 | 3/0/0 | 0 | 0 | 4349/26418 |
| 1999-10-23 | 5 | 4/0/1 | 5/0/0 | 4/0/1 | 5/0/0 | 0 | 0 | 4349/26418 |
| 2000-07-31 | 6 | 6/0/0 | 6/0/0 | 5/0/1 | 5/1/0 | 0 | 0 | 4349/26418 |
| 2000-08-05 | 11 | 10/0/1 | 11/0/0 | 9/0/2 | 10/1/0 | 0 | 0 | 4349/26418 |
| 2000-08-06 | 6 | 4/0/2 | 5/0/1 | 2/0/4 | 5/1/0 | 0 | 0 | 4349/26418 |
| 2000-08-07 | 1 | 1/0/0 | 1/0/0 | 0/0/1 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2007-02-08 | 2 | 0/0/2 | 0/0/2 | 0/0/2 | 1/1/0 | 0 | 0 | 4349/26418 |
| 2007-02-09 | 2 | 2/0/0 | 1/1/0 | 1/0/1 | 1/1/0 | 1 | 1/2 | 1996/13209 |
| 2007-03-31 | 2 | 0/0/2 | 0/1/1 | 0/0/2 | 1/1/0 | 1 | 1/2 | 1996/13209 |
| 2007-05-26 | 2 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 0 | 0 | 4349/26418 |
| 2007-10-11 | 7 | 5/0/2 | 3/4/0 | 5/0/2 | 2/5/0 | 4 | 4/7 | 563/3774 |
| 2007-10-15 | 6 | 2/3/1 | 2/3/1 | 2/3/1 | 0/6/0 | 0 | 0 | 4349/26418 |
| 2008-06-13 | 1 | 0/0/1 | 1/0/0 | 0/0/1 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2008-09-20 | 3 | 2/0/1 | 3/0/0 | 2/0/1 | 2/1/0 | 0 | 0 | 4349/26418 |
| 2008-09-21 | 1 | 0/0/1 | 1/0/0 | 0/0/1 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2008-09-23 | 5 | 2/2/1 | 3/2/0 | 2/2/1 | 2/3/0 | 0 | 0 | 4349/26418 |
| 2008-09-24 | 2 | 2/0/0 | 1/1/0 | 2/0/0 | 0/2/0 | 1 | 1/2 | 1996/13209 |
| 2008-09-25 | 3 | 2/1/0 | 0/3/0 | 2/1/0 | 0/3/0 | 2 | 2/3 | 1291/8806 |
| 2011-10-03 | 2 | 2/0/0 | 2/0/0 | 1/0/1 | 2/0/0 | 0 | 0 | 4349/26418 |
| 2012-01-30 | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2013-02-07 | 1 | 1/0/0 | 0/1/0 | 1/0/0 | 0/1/0 | 1 | 1 | 3635/26418 |
| 2013-02-11 | 7 | 6/0/1 | 7/0/0 | 6/0/1 | 6/1/0 | 0 | 0 | 4349/26418 |
| 2013-02-12 | 1 | 1/0/0 | 0/1/0 | 1/0/0 | 0/1/0 | 1 | 1 | 3635/26418 |
| 2013-02-15 | 4 | 3/0/1 | 4/0/0 | 2/0/2 | 4/0/0 | 0 | 0 | 4349/26418 |
| 2013-02-16 | 3 | 2/1/0 | 2/1/0 | 2/1/0 | 2/1/0 | 0 | 0 | 4349/26418 |
| 2013-02-17 | 3 | 2/0/1 | 2/1/0 | 1/0/2 | 2/1/0 | 1 | 1/3 | 4111/26418 |
| 2013-04-05 | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2013-04-10 | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2013-04-11 | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2013-05-22 | 4 | 2/1/1 | 3/1/0 | 2/1/1 | 3/1/0 | 0 | 0 | 4349/26418 |
| 2014-03-29 | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 0 | 0 | 4349/26418 |
| 2014-05-16 | 2 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 0 | 0 | 4349/26418 |

[Replay and row audit](../../experiments/README.md#w01-with-the-tenth-click-missing).
No caller, listener, echo or direct path can be verified from these intervals.
The result cannot diagnose missing marks in S02 or establish a biological
ending. For [T03](../current/endings.md), compare an automatic detector
with independent blind marks on new multichannel audio, measuring interior
losses separately from decisions about where to cut the train.
