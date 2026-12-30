# A missing coda can change which labels get shuffled together

T-4557 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The predicted 10% saving failed without the largest date.** Suppose
at most one start is missing between consecutive listed starts. On
14 reused dates it takes 340 such additions to erase the excess of
role changes within fixed blocks. Let a start join two blocks, and
239 suffice. Without 2 March 2015 the thresholds are 207 and 195,
a saving of only 5.80%. The [plan](plan.md) required at least 10%
on both lists.

A [later check](priority-plan.md) points to 16 specific gaps on
2 March. Every reconstruction that erases the excess at 239 must
put a start into each of those gaps. At the more generous limit
of 306, no individual gap is essential. These are constraints on
hypothetical missing annotations. In a separate [post hoc audio
check](audio.md), the mapped stereo clips cover just 0.507 s of
the 99.842 s in the 16 possible start windows.

[Short interpretation](../../theories/failed/hidden-boundary.md) ·
[Scores and date omissions](results.txt) · [Reconstructions](witnesses.txt) ·
[Independent calculation](independent.md) · [Row repairs](repair.txt)

## What can change

Use the first tag per date in the [encounter register](../../tools/encounters.csv).
The binary label is a credit to the wearer or to others pooled
together. Split at a recording change, a discarded row or more
than ten seconds between starts. In each block count adjacent
changes S and subtract U = 2ab/(a+b), the mean after uniformly
permuting the a zeros and b ones. Add S−U across blocks to get H.
Find the fewest additional starts that allow H ≤ 0.

The **fixed** rule allows a single insertion inside each gap of
at most 10 seconds. **Rejoin** adds gaps longer than 10 and at most
20 seconds, only if the two new gaps are each at most 10 seconds.
Call that addition a bridge. **Bridge only** forbids all internal
insertions. All rules keep the original starts, labels and hard
breaks. There are no new starts before or after the list. The two
internal gaps next to an original start can each take an insertion.

Earlier [T-4238](../rebuild-runs/README.md) allowed strings of
omissions and additions beyond the ends, and
[T-4286](../hidden-intervals/README.md) found that a first failure
could require 14 omissions at one edge. The initial plan here cited
[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [T-4398](../joint-order/README.md) but missed those two related
studies. This calculation tests whether **dispersed losses alone**
can make merging matter. The earlier 195 for the full list allowed
multiple losses together and used a different tag cutoff. The 195
here refers to the smaller list.

## Roster and observed values

From 3,933 S19A rows, one tag per date leaves 2,896. Discarding
eight tied starts leaves 2,888 in 221 blocks, with 1,278 changes.
Following [T-4389](../tag-off/late-codas.md), end sw106a at
30,625 s for **both** roles. This removes a further 59 starts,
25 credited to the wearer. Every other view of a date, including
the corresponding S01 and movement records, stays out of the
primary comparison. No date was reserved for confirmation.

| List | Starts | Blocks | Adjacent pairs | S | U | H | Possible bridges |
|---|---:|---:|---:|---:|---:|---:|---:|
| All dates | 2,829 | 216 | 2,613 | 1,258 | 996.546 | +261.454 | 54 |
| Omit 2 March 2015 | 1,563 | 145 | 1,418 | 697 | 553.397 | +143.603 | 22 |

Date numbers in the outputs follow the register chronologically.
They are 2014-04-16, 04-24, 04-29, then 2015-03-02, 03-19, 03-26,
03-31, 04-01, 04-07, 04-10, then 2016-04-12, 04-24, 05-12, 05-13.
The fourth date supplies 1,266 starts, 32 eligible bridges and
+117.851 of the original excess.

## Where the sign changes

Each row is one minimizing reconstruction at the indicated ceiling.
The last two columns hold the internal additions of **that same
reconstruction** fixed and add its bridges last. They separate new
observed changes from changes in the shuffle mean.

| Dates | Rule | Additions | Bridges | S | U | H | ΔS from bridges | ΔU from bridges |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 14 | Fixed | 339 | 0 | 1,258 | 1,257.461788 | +0.538212 | 0 | 0 |
| 14 | Fixed | 340 | 0 | 1,258 | 1,258.033216 | −0.033216 | 0 | 0 |
| 14 | Rejoin | 238 | 24 | 1,262 | 1,261.389363 | +0.610637 | 4 | 93.626687 |
| 14 | Rejoin | 239 | 24 | 1,262 | 1,262.157617 | −0.157617 | 4 | 94.074783 |
| 13 | Fixed | 206 | 0 | 697 | 696.524958 | +0.475042 | 0 | 0 |
| 13 | Fixed | 207 | 0 | 697 | 697.048767 | −0.048767 | 0 | 0 |
| 13 | Rejoin | 194 | 9 | 699 | 698.686035 | +0.313965 | 2 | 18.358869 |
| 13 | Rejoin | 195 | 8 | 699 | 699.224497 | −0.224497 | 2 | 16.354474 |

Thus on all dates, adding 24 bridges in the 239 example **increases**
the changes by four. The comparison moves much further, by 94.075.
The saving is 101/340, or 29.71%. Without the largest date the two
solutions on either side use different sets of bridges. An optimum at
one ceiling need not extend an optimum at the previous ceiling.

* Bridges alone leave at least +205.929 and +130.398 respectively.
  The best single bridge raises U by 143/30 or 1163/580 and S by
  zero in each case.
* Leave one date out and the fixed thresholds range from 207 to
  346, the rejoined thresholds from 170 to 243. Omitting the
  [two clock-break dates](../../tools/known-faults.md), 19 March
  and 1 April 2015, gives 275 and 190.
* Requiring at least one second on either side of each inserted
  start gives 378 vs 261 and 219 vs 207. This leaves the decision
  unchanged. Neither spacing rule models actual coda durations.
* [All scores](results.txt) include floors of 5%, 10% and 20% of
  the retained count as insertion ceilings. The decision compares
  **thresholds**. It does not assume 10% of calls are missing.

## Where an independent check could matter

In the [follow-up](priority-plan.md), keep every short gap on
2 March eligible. Let all 22 bridges on other dates remain available.
Forbidding only the 32 bridges on 2 March raises the threshold from
239 to 329. The other dates alone save just 11 of 340 additions.

| Total additions allowed | Required bridges on 2 March | Minimum H with one fewer there or less | Minimum H at that count | Individually essential gaps there |
|---|---:|---:|---:|---:|
| 239 | 16 | +0.484313 | −0.157617 | 16 |
| 306 | 2 | +4.150336 | −8.116063 | 0 |

Number the eligible long gaps in time order on that date from 1
to 32. At 239 the indispensable ones are **2, 5, 8, 9, 12, 13, 16,
18, 19, 20, 21, 22, 23, 24, 29, 30**. Ruling out a bridge in even
one of these defeats that cheapest scenario. The same test cannot
settle the 10% saving. At 306, every single gap can be omitted
in some successful solution. This does not make arbitrary pairs
of bridges sufficient.

For a gap from t to u, the possible bridge starts fill the closed
interval [u−10, t+10]. A check would need evidence about **that
whole interval**, including detection of faint or overlapping
codas. The two budget calculations use no audio. After those
scores we [checked the actual sample support](audio.md) in
the [S07 clips](../../SOURCES.md#s07-wham-clips). Only gap 2 of
the 16 has even partial support. This leaves open the probability
of losing so many annotations.

## What the later row repair changes

The [supplement](repair-plan.md) was recorded after seeing the
earlier scores. Of the 76 lines flagged in
[@sergey-nechaev's T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592),
62 occur on selected tags. Splitting 19 of them adds 22 starts.
Correcting click counts alone leaves every input field used here
unchanged. The two ways of dating the added parts, including the
disagreement on line 3228, leave identical role orders, breaks and
gap categories. No older second-tag omission list was applied.

| Revised list | Starts | Fixed | Rejoin | Reduction |
|---|---:|---:|---:|---:|
| All dates | 2,851 | 337 | 237 | 29.67% |
| Omit 2 March | 1,573 | 206 | 193 | 6.31% |

[Both clocks, including the scores just below and at each crossing](repair.txt)
still fail the joint prediction. The added parts inherit the original
credit. We cannot verify that assignment. The 16-gap result above
applies to the original plan's list only.

## Calculation and verification

[The derivation](independent.md) gives the feasible counts of ones
in each joined segment. Between like labels the opposite insertion
costs two observed changes and can increase U by strictly less than
two. Between unlike labels either choice gives one change. Thus
choose a feasible count closest to balance, then optimize over every
possible last joined segment and split of the insertion budget.
The [solver](solve.py) multiplies all scores by the least common
multiple of the possible denominators and takes the best score
at or below each requested ceiling. No rounded value decides a sign.

* A separate agent's [plan](independent-plan.md), [program](independent.py)
  and [results](independent.txt) preceded this write-up. It parsed
  both tables separately and used the same mathematical reduction.
  It checked 768 short cases by exhaustive insertion.
* A [different segment algorithm](check.py) retains all possible
  inserted labels and minimizes changes at each count. All 6,165
  entries for 310 segments agree, as do 3,913 with the spacing
  rule and 310 for bridges alone. For a counterexample to greedy
  joining take `00 | 1 | 0 | 0` with only bridges allowed.
  The best first join gives H = −1. Keeping that join, two
  bridges cannot improve it even if roles are reassigned. Joining
  the last three blocks instead gives `00 | 11000` and H = −7/5.
* [Reconstructions](witnesses.py) use midpoints. A second parser
  reapplies just the insertion ranks and hypothetical labels to
  the original dates, then recounts all eight solutions.
* [The priority calculation](priority.py) enumerates subsets of
  at most six joins in each connected chain and combines costs
  by total insertions and number of joins on the selected date.
  It checks 96 short cases exhaustively and each forbidden join
  separately by cutting the chain there. During development, a
  call with a shorter ceiling exposed an indexing error in the
  cost combination. Truncating both inputs at the ceiling fixed
  it. The original scores reproduced unchanged.

These are exact bounds on these lists. Date deletions measure
sensitivity to sample composition. They carry no population
coverage guarantee. [Known faults](../../tools/known-faults.md)
include lost surface annotations, duplicate clicks, possible echoes
and credits related to loudness. Independent rhythms can yield excess
switches. The [chance guide](../../theories/current/chance-summary.md)
explains the additional comparisons needed before interpreting an
excess as a response. Here there is no identified caller or listener,
no held-out encounter and no response forecast.

## Replay

From the repository root with Python 3.12, standard library only.
Set `A` to the original [S19A table](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2, by Assayag, Gero, Paradise and Diamant from Dominica
Sperm Whale Project recordings. The code checks the [input hashes](plan.md).
Keep all source tables outside the repository. Separate table
redistribution terms are unclear.

~~~sh
D=experiments/hidden-boundary
R=tools/encounters.csv
for p in roster solve check priority; do python3 -IB "$D/$p.py" "$A" "$R"; done | diff -u "$D/results.txt" -
python3 -IB "$D/witnesses.py" "$A" "$R" | diff -u "$D/witnesses.txt" -
python3 -IB "$D/independent.py" "$A" "$R" | diff -u "$D/independent.txt" -
~~~

Append `--positions` to the witnesses command before the pipe and
omit the diff to print the full reconstructions locally. A signed
integer gives the preceding retained start's rank within that
date, counting from one. A positive sign inserts 1 and a negative
sign inserts 0. Each insertion goes halfway to the next listed start.

For the separate [row check](repair.py) set `B` to the original
[S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) at 7228c8e
by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project
CETI and DSWP. Set `M` to a local directory holding the reviewed
[mend.py and rows.csv](https://github.com/sergey-nechaev/whales2human/tree/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows)
and `W` to a fresh working directory outside the repository.
Verify the [digests](repair-plan.md) before running the repair.
Use original bytes for both input datasets. Keep both reconstructed
tables private. Only summary counts are provided here.

~~~sh
python3 -IB "$M/mend.py" "$A" "$W/gaps.csv"
python3 -IB "$M/mend.py" "$A" "$W/alternative.csv" --s01 "$B"
python3 -IB "$D/repair.py" "$A" "$R" "$B" "$M" "$W/gaps.csv" "$W/alternative.csv" | diff -u "$D/repair.txt" -
~~~
