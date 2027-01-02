# Which recordings would most constrain missing starts?

T-5016 · [#5016](https://github.com/DenisSergeevitch/whales2human/pull/5016) · 29 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**Ten complete checks would suffice even if one failed.** A missing
start between two recorded codas can join their blocks and change how
often the recorded roles would alternate by chance. At the 10% saving
in [T-4557](../hidden-boundary/README.md), no single gap must contain
a missing start. Yet there are five specific intervals on 2 March 2015
where complete negative evidence would jointly rule out **every**
reconstruction that achieves that saving. To allow one inconclusive
check the minimum rises to ten. Trying the shortest intervals first
would need 23 and 29 checks respectively.

This answers the [design question](plan.md) on three versions of
the same 14 dates. **No such negative evidence is in hand.**
[T-4557's map](../hidden-boundary/audio.md) of the
[S07 clips](../../SOURCES.md#s07-wham-clips) covers none of the
32 intervals completely. Under that map the 10-window schedule
touches only 0.506667 seconds of stereo sound, all in window 2.
Whole coda context and sensitivity would still need checking.

[Why these numbers are optimal](certificate.md) · [Independent checks](proof.txt) · [Run the calculation](#replay)

## What a check would have to establish

Within each block of starts separated by at most ten seconds, count
changes between two credits in the table, tag wearer and other sources
pooled. If the two counts are a and b, a uniform shuffle within that
block gives an average of 2ab/(a+b) changes. Let H be the sum of observed
minus average changes across blocks. A reconstruction erases the excess
if H ≤ 0.

Keep every listed start, credit and recording boundary after screening.
Allow at most one missing start between each consecutive pair, with
either credit, strictly inside and within ten seconds of both. For a
gap from t to u longer than ten seconds but no longer than twenty, a
new start in **[u−10, t+10]** would join the blocks. A check must rule
out any such start throughout that **closed** interval. A positive,
missing or inconclusive check supplies no exclusion here. Every
unchecked gap remains available, including all short gaps and all
eligible gaps on the other dates.

On the [original screened list](../hidden-boundary/README.md#roster-and-observed-values)
it takes 340 additions if the blocks cannot join. A saving of at least
10% allows up to 306 additions when they can. On both
[repaired lists](../hidden-boundary/repair.txt) the numbers are 337
and 303. The old prediction also required a saving after omitting
2 March. It failed there at 5.80% originally and 6.31% after the
repair. Nothing here rescues that prediction.

## Where to check on sw061b

Rank the 32 eligible gaps on that tag in time order, starting at 1.
Both boundaries and ranks match exactly across lists. Seconds measure
possible **start times** before any padding, clock or detection error.
The H columns give the smallest remaining excess, minimized over every
allowed insertion and, where applicable, the position of the lost check.
Both repairs give the same numbers.

|Lost checks allowed|Checks|Seconds|Ranks|H original|H repaired|
|---:|---:|---:|---|---:|---:|
|0|5|38.5783|2 8 18 20 24|+1.049412|+0.864899|
|0|6|31.8698|8 11 13 18 20 24|+1.668841|+1.460712|
|0|7|31.2106|8 11 13 18 20 23 30|+0.633710|+0.447256|
|1|10|58.6449|2 5 8 9 11 13 18 20 21 24|+0.516698|+0.410411|
|1|11|57.2233|2 8 9 11 13 16 18 20 21 24 30|+0.451259|+0.327772|

The four extremes by count and duration follow the
[original decision](https://github.com/weals-theater/whales2human/blob/f53a825820987bd031e4d7531228cb038bc7a363/experiments/bridge-checks/plan.md).
The six-check compromise is a **post hoc** calculation. It completes
the trade-off. If each check costs an extra fixed number of seconds,
use seven, six, then five checks as that cost increases past 0.6592
and 6.7085 seconds. With one loss, ten checks cost less than eleven
above 1.4216 seconds extra per check. Real costs can vary by file.

The [shortest-first comparison](loss.txt) first succeeds at
135.0469 s without a loss and 190.5368 s with one. At 22 windows
the original score can still reach −3.808806. At 28, losing window
18 still permits −1.475927. Losing 20 hurts most on either optimized
one-loss schedule.

## Why the row edits matter

**The shortest original schedule fails after the repair.** It took
29.5736 s and used rank 16 in place of 30 in the seven-check row.
Its worst H was +0.080773. With both repairs and the new ceiling,
H reaches −0.127356. Moving that check to 30 costs 1.6370 s.

In a [post hoc comparison](repair.txt), keep those seven original
checks and change which dates get the new rows. The first budget
permitting H ≤ 0 falls from 307 to 304 with the March 2 changes
alone, to 306 with the changes on other dates alone, and to 303
with both. At 303 the corresponding H values are +1.934985,
+0.509606, +1.305396 and −0.127356. Changes on **both** sides of
that split are needed for this failure at 303. No interval moved.
The possible allocations across dates did.

## A single continuous gap

[@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/5016#issuecomment-8192443243)
observed that any schedule surviving one loss also survives a
10 s stretch touching multiple checks, and gave an obstruction at
35.2274 s. [We reproduced both](loss.txt). There is a sharp result
for the two optimized one-loss schedules. Their closest checked
intervals are 8 and 9, with **35.2274 s** between the inner edges.
A closed gap of smaller length touches at most one of their checks.
At equality it can touch both. Even with every other March bridge
excluded, H can then reach −8.116063 originally and −8.501097 after
repair. Two arbitrary lost checks also defeat a guarantee even if
all 32 are checked.

Thus the same schedules are optimal for one continuous loss of
any length up to a specified limit **strictly below 35.2274 s**.
Such a loss can touch any one check, so the same lower bound applies.
This is a limit on what could go unverified. All listed marks stay
fixed. It does not describe an observed recorder fault.

## Scope

A complete recording alone cannot establish reliable detection.
See the [start guide](../../theories/current/start-detection-guide.md),
the [chance guide](../../theories/current/chance-summary.md) and
[T-4097](../../theories/current/role-audit.md) on checking **labels**.
Here a second omission in one gap, a wrong credit, a duplicate or
reflection, a recording break or a different boundary rule can
invalidate the calculation. All opportunities are reused. Only
one date supplies the checked intervals. The results are exact on
these lists under the model. There is no sampling interval for new
dates, confirmation, identified recipient, or forecast of a response.

## Replay

Use Python 3.12, standard library only. Start at the repository
root. Keep source and derived data outside Git.

* A is the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
  [CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  by Assayag, Gero, Paradise and Diamant. B is the
  [S01](../../SOURCES.md#s01-dominica-dialogues)
  [CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with
  Project CETI. Both use Dominica Sperm Whale Project observations.
  Preserve original bytes. Separate table rights are unclear.
* M holds reviewed [mend.py and rows.csv](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows)
  from @sergey-nechaev's [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
  Check the [digests](../hidden-boundary/repair-plan.md) before use.
  W is a fresh directory outside the repository. Use the pinned
  [register](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/tools/encounters.csv)
  and [T-4557 programs](https://github.com/weals-theater/whales2human/tree/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary)
  if they have changed.

~~~sh
D=experiments/bridge-checks
P=experiments/hidden-boundary
R=tools/encounters.csv
python3 -IB "$M/mend.py" "$A" "$W/split.csv"
python3 -IB "$M/mend.py" "$A" "$W/other.csv" --s01 "$B"
python3 -IB "$P/repair.py" "$A" "$R" "$B" "$M" "$W/split.csv" "$W/other.csv"
python3 -IB "$D/small.py"
python3 -IB "$D/find.py" "$A" "$R" "$W/split.csv" "$W/other.csv"
for p in proof repair loss; do
    python3 -IB "$D/$p.py" "$A" "$R" "$W/split.csv" "$W/other.csv" "$P"
done
~~~

Compare with [T-4557's replay](../hidden-boundary/repair.txt),
[search](find.txt), [proof](proof.txt), [repair](repair.txt)
and [loss](loss.txt). Append `--windows` to the find command for
local use of exact rational clock limits. The [small check](small.py)
tests 76,832 assignments at 12,960 budget limits in 2,592 cases.
No original times, labels, or sound files are distributed here.
