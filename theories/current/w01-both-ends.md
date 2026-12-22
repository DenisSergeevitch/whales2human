# T03 · Does W01 find either edge of a rapid run?

**The recorded direction won on 14 dates, lost on one and tied on three.**
On the same 55 long Pacific calls, [W01](../../discoveries/closing.md) found
30 endings forward and two backwards. **24 of the 30 forward hits arrived
on the last click itself.** That last count is a post hoc timing check.
Only six gave advance notice.

The [frozen](../../experiments/w01-both-ends-plan.md) directional prediction
is **CONFIRMED** on these reused annotations. An exchangeable pair of
edges is a poor description of this subset. A person who consistently cuts
a sequence after a long interval could produce the same asymmetry.
[Who set the boundaries?](endings.md) remains open.

## Why read the entire call backwards?

[Suffix reversal](../../discoveries/closing-gap-order.md) keeps the opening
and asks where long gaps fall after click nine. Here either edge must qualify
as an opening in its own right. We reverse every interval in order, recompute
the pace screen and allow either reading to abstain. This holds length, total
time, gap values and undirected adjacency fixed. We never require a forward
alarm to enter. Removing calls under 12 clicks avoids the [automatic hits
at click nine](../../discoveries/closing-clan-ceiling.md).

Hersh et al. and the Pacific field teams supplied [S02 v2](../../SOURCES.md#s02-pacific-codas).
Of 24,237 annotations, 37 had uncertain dates and 23,767 more were too short.
All 433 remaining rows had valid gaps. Neither opening passed on 323, only
the forward one on 41 and only the reverse one on 14. The 55 retained rows
contain 813 click marks across 18 dates. The 41 forward-only calls are a
substantial omission by design. This is no estimate for all W01 calls.
The split uses one annotation per row. Duplicate events, repeated whales
and encounters spanning dates remain possible. No echo or source assignment
is available for this test.

## Most of the difference is whether an alarm occurs

From click nine, use the first incoming gap of at least 100 ms. Count
+1 for zero to two remaining clicks, −1 for more and 0 for no alarm.
Average within date, then over dates. The count rule picks one click from
9–31 on the other 17 dates using the same objective. It chose 12 except
on 1989-05-03 and 2013-02-16, when it chose 13. It abstains if the call
ends sooner. All policies share the retrospective selection. Only the
forward trigger itself is available in real time.

| Rule | Hits | False alarms | Abstentions | Equal-date net score |
| --- | ---: | ---: | ---: | ---: |
| Forward | 30 | 0 | 25 | 18829/27540 |
| Reversed | 2 | 1 | 52 | 2/45 |
| Held-out count, either way | 28 | 23 | 4 | 287/765 |
| Never alarm | 0 | 0 | 55 | 0 |

Only row 20437 fired both ways. In its 22 clicks, forward fired at 22
and reverse at 19, leaving three and missing. Both reverse hits were on
2007-02-08, rows 23546 and 23547 (CSV header is row 1). Each fired on
the final reversed click while forward abstained. Comparing accuracy only
when both rules fire would leave one comparison.

The paired gain was **3521/5508 (0.6393)** against a 0.10 target.
Swapping direction labels for a whole date preserves all its rows together.
Under independent, exchangeable date signs, 16 of 32,768 assignments to
15 non-ties give at least 14 forward wins (one-sided 1/2048, threshold 0.05).
This tests signs, not gain magnitude. Neighboring dates may share animals
or recording practices. The tail is conditional on that symmetry model.
The minimum support was 20 rows, eight non-tied dates and two clans.
Dropping any date or clan left a positive gain as required.

## Where the difference comes from

Entries give hits / false alarms / abstentions. Gains weight dates equally
within each subset. The last column drops that group from the full analysis.
Unknown clan is a separate stratum and does not count toward clan support.

| Clan | Forward | Reverse | Count | Gain | Gain without |
| --- | --- | --- | --- | ---: | ---: |
| Unknown | 6/0/3 | 0/0/9 | 5/1/3 | 2/3 | 2909/4590 |
| FP | 2/0/0 | 0/0/2 | 1/1/0 | 1 | 2909/4896 |
| PALI | 12/0/1 | 0/0/13 | 12/0/1 | 35/36 | 37/68 |
| REG | 2/0/15 | 0/0/17 | 3/14/0 | 2/17 | 205/306 |
| SH | 8/0/6 | 2/1/11 | 7/7/0 | 7/16 | 245/306 |

| Date | Forward | Reverse | Count | Gain | Gain without |
| --- | --- | --- | --- | ---: | ---: |
| 1989-04-20 | 1/0/0 | 0/0/1 | 0/1/0 | 1 | 3215/5202 |
| 1989-05-02 | 2/0/15 | 0/0/17 | 3/14/0 | 2/17 | 205/306 |
| 1989-05-03 | 0/0/3 | 0/0/3 | 0/0/3 | 0 | 3521/5202 |
| 2000-07-31 | 4/0/0 | 0/0/4 | 4/0/0 | 1 | 3215/5202 |
| 2000-08-05 | 8/0/1 | 0/0/9 | 9/0/0 | 8/9 | 361/578 |
| 2000-08-06 | 2/0/0 | 0/0/2 | 2/0/0 | 1 | 3215/5202 |
| 2007-02-08 | 0/0/2 | 2/0/0 | 1/1/0 | -1 | 3827/5202 |
| 2007-02-09 | 1/0/0 | 0/0/1 | 1/0/0 | 1 | 3215/5202 |
| 2007-10-11 | 4/0/1 | 0/1/4 | 1/4/0 | 1 | 3215/5202 |
| 2007-10-15 | 1/0/1 | 0/0/2 | 0/2/0 | 1/2 | 1684/2601 |
| 2008-09-20 | 0/0/1 | 0/0/1 | 1/0/0 | 0 | 3521/5202 |
| 2008-09-21 | 0/0/1 | 0/0/1 | 1/0/0 | 0 | 3521/5202 |
| 2008-09-24 | 2/0/0 | 0/0/2 | 1/1/0 | 1 | 3215/5202 |
| 2008-09-25 | 1/0/0 | 0/0/1 | 1/0/0 | 1 | 3215/5202 |
| 2013-02-11 | 1/0/0 | 0/0/1 | 1/0/0 | 1 | 3215/5202 |
| 2013-02-16 | 1/0/0 | 0/0/1 | 0/0/1 | 1 | 3215/5202 |
| 2013-05-22 | 1/0/0 | 0/0/1 | 1/0/0 | 1 | 3215/5202 |
| 2014-05-16 | 1/0/0 | 0/0/1 | 1/0/0 | 1 | 3215/5202 |

REG contributes the largest date and only two forward alarms in 17 rows.
The eight SH dates include the sole loss. No clan here supplies an untouched
transfer sample. A held-out date protects the count fit only.

## A test that could separate annotation from timing

On new continuous recordings, have two teams mark clicks and sources
independently. Randomize which way each team sees the time axis of the
same click train, conceal prior boundaries and require verified coverage
on both sides. Restore recording order before scoring. If the gain follows
the display direction rather than recorded time, the editing procedure
can create it. Preserve disputed assignments and report both readings.

[Replay and field definitions](../../experiments/README.md#w01-from-both-ends).
Plan commit `7b0cc93322769637bf55418101af573cf524c329`. A separate parser
using source click counts, rational intervals and exhaustive sign enumeration
matched every JSON field. After scoring we made the support check explicitly
ignore the unknown clan label. Four named clans remain and output was
byte-identical. No cutoff changed.
