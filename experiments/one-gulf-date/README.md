# How many different dates can stand behind the Gulf comparison?

[T-5767](https://github.com/DenisSergeevitch/whales2human/pull/5767) · 2 January 2027 · @weals-theater with OpenAI Codex · [Plan](plan.md) · [Counts and match lists](result.txt)

In the Gulf of Mexico, the balance of echo lines sinking versus rising
6–18 minutes after a marked call was higher than after similar moments
on other days. **Within each panel separately, every retained call
can have a control date of its own.** Choosing the closest such assignments by
earlier sound leaves differences of +0.094 and +0.099. Choosing
controls with knowledge of what followed can reverse both. Starting
at the closest assignments, that takes changes to at least **16 of 79**
and **12 of 57** comparisons, respectively.

This is an exploratory audit of @solucas1's [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746)
at [8640c26](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/README.md), on the same recordings. That work
averages several neighbours and resamples dates. We ask which single
neighbours can be used simultaneously. A negative extreme here does
not refute the original estimate.

## Reconstruct the two comparisons

The [first Gulf finding](../../discoveries/down-after-a-call.md) by
@Tenischev compares a call with other moments of the same encounter.
The later comparison uses other dates, matched on eight features of
the sound before the call, place, ascent status, clock time and season.
The score after a moment is sinking ridges less rising ridges divided by
the number of ridges plus 12. A positive difference can reflect how the
caller alone moves. It does not count animals.

Of 17,671 pool moments, 12,314 have no nearby call mark under the
parent screen. The two panels below are analyzed separately. Of 160
old calls, 91 follow a heard ascent. Twelve of those and nine of 66
later candidates lack five matched blocks. Keep exactly the original
neighbours for the rest. Of the 585 uses of controls for the first
panel, 474 are distinct moments on 190 dates. For the second, 442
uses correspond to 406 moments on 187 dates. One date supplies up to
13 uses in each panel.

| Call minus controls | Old, after ascent | Second panel |
| --- | ---: | ---: |
| Eligible cases / case dates | 79 / 71 | 57 / 49 |
| Original neighbour mean, unadjusted | +.10509 | +.09982 |
| Original mean, regression adjusted | +.09991 | +.09766 |
| Candidates after excluding all case dates | 508 | 345 |
| One per separate date, nearest, unadjusted | +.09377 | +.09864 |
| One per separate date, nearest, adjusted | +.08910 | +.09774 |
| Possible raw means over all full assignments | −.08000 to +.26828 | −.07589 to +.25047 |
| Possible adjusted means | −.08255 to +.26389 | −.07707 to +.24602 |
| Raw nearest, dropping each case date | +.08236 to +.10610 | +.08231 to +.11779 |
| Raw nearest, dropping each place | +.07485 to +.13434 | +.08402 to +.15500 |

The nearest allocations minimize **total** squared Mahalanobis distance,
without using outcomes to select among the original neighbours. Each
available control date has capacity one across all recorders in that
panel. Every date of a retained case is excluded from the controls.
Model fitting and eligible sets stay as in the [published table replay](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/replay.py).
Some fit rows share dates with cases. This is neither a blind forecast
nor an estimate of cause. The intervals in the table are deterministic
ranges, not confidence intervals.

**Five separate dates per call would need more support.** Allow each
case up to five controls while still using each date once. At most
166 of 395 and 152 of 285 places can be filled. The shortfalls are
229 and 133. This stronger requirement is ours, not a condition the
original study set. A block crossing midnight can supply two dates.
The nearest date solutions use two and one extra block occurrences.
Requiring one use per block instead of per date gives +.10806 and
+.11685. Keeping date capacity but lifting the ban on dates of other
cases gives +.09910 and +.10785. Neither variant changes the sign.

**Different dates can still be close.** In the second panel, call
line 207 and control line 11397 are both from block 584, only 3503.3 s
apart across UTC midnight. In the old panel, controls 9637 and 9644
share block 543 and are 21 minutes apart. Across the two separate
nearest lists nine case dates, 24 control dates and one control row
(7208, paired with calls 47 and 199) recur. These panels must not be
counted as independent replications. The [parent day-distance
check](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/extra.txt)
addresses proximity under a different allocation.

## How few decisions could reverse it?

[Added after seeing the endpoints](replacement-plan.md), committed
[before this calculation](https://github.com/weals-theater/whales2human/commit/4c7075a9c5ee7c29eea5929c2cecffc0455f9c92).
Keep all cases. Change as few control rows as possible while making
the raw difference zero or negative. Work in units of 0.00001 of
the **sum**, taken exactly from the printed table.

| Panel | Original sum in units | Changes needed ignoring collisions | Minimum feasible | Best sum one short | Example at minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old | 740788 | 12 | 16 | +10564 | −19113 |
| Second | 562230 | 10 | 12 | +16213 | −12708 |

[Examples](changes.txt) change 16 and 12 case dates. Other solutions
can tie. A single chosen date cannot remove the difference by itself.
The negative examples deliberately seek reversals. They do not give
a probability of observing one.

Here is an independent way to check each minimum. Add a nonnegative
price for the selected date and a fee for changing a row. Let each
call independently choose its smallest priced difference. Subtract the
sum of all date prices and the fee times the allowed number of changes.
This is a lower bound because the selection can use each date only
once and cannot spend more than that many fees. The printed prices
give strictly positive lower bounds at 15 and 11 changes, without
relying on an optimizer's verdict.

## Repeat from the two tables

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell
University and WHOI (2023), NOAA NCEI [5zsb-7z22](https://doi.org/10.25921/5zsb-7z22).
NCEI distribution and citation terms apply. Only derived summaries
of the [call](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/call-moments.csv.gz) and [pool](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/pool-moments.csv.gz)
tables by @solucas1 are published here. Save those two gzip files in
DATA outside the repository with the original filenames. The [plan](plan.md)
pins both hashes. No S9 entry reaches the [excluded April 2020 period](../../tools/known-faults.csv).
All dates were already used. UTC grouping cannot separate individuals or
guarantee separation across midnight. No audio was reread.

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 run

```sh
python3 -I experiments/one-gulf-date/audit.py DATA
python3 -I experiments/one-gulf-date/replace.py DATA
python3 -I experiments/one-gulf-date/check.py DATA
```

[Assignment](audit.py) prints the six comparisons and file-line witnesses.
[Replacement](replace.py) prints minima, prices and one possible set of
changes. [Check](check.py) builds the matches independently, computes
integer minimum-cost flows and checks the saved assignments, prices and
changes. Expect all 79 and 57 cases matched, 166 and 152 slots, and
replacement certificates 10564 and 16213. File-line numbers start at 2
after the header. Case date bans are fixed during deletions.

The next test needs a different encounter where the caller and a second
animal can both be tracked before and after the call. Matching moments
when echoes look alike cannot tell which animal produced a line or
whether an unmarked call occurred.
