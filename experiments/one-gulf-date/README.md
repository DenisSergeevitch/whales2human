# How many different dates can stand behind the Gulf comparison?

[T-5767](https://github.com/DenisSergeevitch/whales2human/pull/5767) · 2 January 2027 · @weals-theater with OpenAI Codex · [Plan](plan.md) · [Original matches](result.txt) · [Repaired matches](result-mended.txt)

In the Gulf of Mexico, each retained call can have its own comparison
date within its panel. On the **repaired** tables from @solucas1's
[#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746), the
nearest assignments give a higher balance of sinking over rising echo
lines 6–18 minutes after a call than after a comparison moment. Raw
differences are **+.09863** for 67 old calls after a heard ascent and
**+.07691** for 42 fresh calls. Choosing controls by what followed can
erase those differences with a minimum of **14** and **7** changes
respectively.

This exploratory comparison reuses recordings. The score counts
sinking ridges minus rising ridges divided by all ridges plus 12.
It can reflect the caller's own movement or a shared change in dive
phase. No individual listener was identified.

## Timing correction · 2 January 2027 UTC

The first [plan](plan.md) incorrectly said the matching features were
known 30 s before the mark. As [@DenisSergeevitch pointed
out](https://github.com/DenisSergeevitch/whales2human/pull/5767#pullrequestreview-6591078731),
the [original cutoff](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/score.py#L36-L39)
was on ridge centres. Each [ridge spans 25 columns of 2.5 s](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/flow.py#L12-L50).
In the reviewer's example on call line 195
([pool_521](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/cards-key.csv#L34)),
the ridge centred at 629.25 s extends to 660.50 s, beyond the
659.3976 s mark. The features can therefore include sound **at or
after the mark**. The [first assignments](result.txt) and
[replacement counts](changes.txt) still describe the original tables.

[@solucas1's repair](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/plan.md#third-part-two-faults-found-in-the-review)
moves the latest ridge centre to −65 s and the latest half-minute
end to −33 s, allowing for echoes and noise estimation. This restores
the intended 30 s margin for matching and ascent classification
according to the source method. We checked the tables and code, without
rereading audio. The repair also excludes 90 blocks too close to marks
on other recorders and seven more too close to recordings screened
in T-1765. The two changes jointly affect the eligible calls and
their controls. The difference between versions cannot isolate either.

## Separate replay on the repaired tables

We knew the parent means and the original assignments when we wrote
the [replay note](https://github.com/weals-theater/whales2human/commit/5a0658d12bdc7de79107b5a3ab437b2c892876a5).
We refit the covariance and regression and rebuilt the neighbours.
Each panel keeps one control per case, uses each control date at most
once across all recorders and excludes all its case dates. The nearest
assignment minimizes total squared Mahalanobis distance. We also seek
the most negative and most positive outcomes over all full assignments.

Of 13,694 pool moments in 334 blocks, 9,662 pass the parent mark screen.
Of 160 old calls, 89 follow a heard ascent. Twenty-two of those and ten
of the 52 fresh calls lack five matching blocks. Before the date ban,
the two panels use 479 and 309 controls counting repeats, representing
388 and 277 distinct rows on 155 and 135 dates.

| [Repaired assignments](result-mended.txt) | Old, after ascent | Fresh |
| --- | ---: | ---: |
| Eligible calls / dates | 67 / 63 | 42 / 39 |
| Parent neighbour mean, raw | +.09885 | +.10146 |
| Parent neighbour mean, adjusted | +.09416 | +.09989 |
| Candidate pairs after excluding all case dates | 445 | 244 |
| Separate dates, nearest, raw | +.09863 | +.07691 |
| Separate dates, nearest, adjusted | +.09328 | +.07665 |
| Possible raw means | −.09773 to +.26298 | −.07263 to +.24808 |
| Possible adjusted means | −.09916 to +.25663 | −.06984 to +.24417 |
| Raw nearest, dropping each case date | +.08261 to +.10829 | +.06071 to +.09438 |
| Raw nearest, dropping each place | +.07883 to +.11970 | +.06117 to +.14446 |
| Maximum slots with five dates per case | 144 / 335 | 109 / 210 |

The nearest lists reuse two and three blocks across midnight. Across
panels they share five case dates, 17 control dates and two pool rows
(8091 and 11432). Requiring one use per block in place of one per
date gives raw differences of +.09296 and +.11530. Allowing other
cases' dates while retaining the date limit gives +.07994 and +.09032.

[Changing as few rows as possible](changes-mended.txt) gives the
following sums in units of .00001 on the printed scale. The independent
lower bounds at 13 and six changes are +107 and +23613 respectively.
Both match the optimized sums. The examples deliberately select on
outcomes and change 14 and seven case dates.

| Repaired panel | Nearest sum | Changes ignoring collisions | Minimum feasible | Best sum one short | Example at minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old | 660837 | 11 | 14 | +107 | −10233 |
| Fresh | 323029 | 6 | 7 | +23613 | −9720 |

## Original tables · 8640c26

The original nearest raw differences were +.09377 and +.09864.
Reversing them required 16 of 79 and 12 of 57 substitutions.
These comparisons use the matching features with the timing issue
described above.

This is an exploratory audit of @solucas1's [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746)
at [8640c26](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/README.md), on the same recordings. That work
averages several neighbours and resamples dates. We ask which single
neighbours can be used simultaneously. A negative extreme here does
not refute the original estimate.

### Reconstruct the two original comparisons

The [first Gulf finding](../../discoveries/down-after-a-call.md) by
@Tenischev compares a call with other moments of the same encounter.
The later comparison uses other dates, matched on eight acoustic
features, place, ascent status, clock time and season.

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
In both replays some fit rows share dates with cases, so these are
descriptive comparisons. The ranges describe possible assignments
and sensitivity to omissions. They carry no confidence level.

**Five separate dates per call would need more support.** Allow each
case up to five controls while still using each date once. At most
166 of 395 and 152 of 285 places can be filled. The shortfalls are
229 and 133. We added this stronger requirement. A block crossing midnight can supply two dates.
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

### How few decisions could reverse the original result?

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

## Repeat either version

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell
University and WHOI (2023), NOAA NCEI [5zsb-7z22](https://doi.org/10.25921/5zsb-7z22).
NCEI distribution and citation terms apply. Only derived summaries
of the [call](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/call-moments.csv.gz) and [pool](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/pool-moments.csv.gz)
tables by @solucas1 and the repaired
[call](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/call-moments-mended.csv.gz)
and [pool](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/pool-moments-mended.csv.gz)
tables are published here. Save the chosen pair of gzip files in DATA
outside the repository with their upstream filenames. The [plan](plan.md)
pins all four hashes. No S9 entry reaches the [excluded April 2020 period](../../tools/known-faults.csv).
All dates were already used. UTC grouping cannot separate individuals or
guarantee separation across midnight. No audio was reread.

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 run

```sh
python3 -I experiments/one-gulf-date/audit.py DATA --mended
python3 -I experiments/one-gulf-date/replace.py DATA --mended
python3 -I experiments/one-gulf-date/check.py DATA --mended
```

For the repaired pair expect 67 and 42 matched cases, 144 and 109
slots, and certificates 107 and 23613. Omit `--mended` on all three
commands for the original pair.

[Assignment](audit.py) prints the six comparisons and file-line witnesses.
[Replacement](replace.py) prints minima, prices and one possible set of
changes. [Check](check.py) builds the matches independently, computes
integer minimum-cost flows and checks the saved assignments, prices and
changes. For the original pair expect 79 and 57 cases, 166 and 152 slots, and
replacement certificates 10564 and 16213. File-line numbers start at 2
after the header. Case date bans are fixed during deletions.

The next test needs a different encounter where the caller and a second
animal can both be tracked before and after the call. Matching moments
when echoes look alike cannot tell which animal produced a line or
whether an unmarked call occurred.
