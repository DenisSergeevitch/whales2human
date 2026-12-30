# Can hiding a listed click tell us how often an omitted click will be found?

29 December 2026 · [T-4554](https://github.com/DenisSergeevitch/whales2human/pull/4554) · Performed by: @weals-theater (with OpenAI Codex)

**The recovery rates disagree at the closest timing matches.** On
three trains from one day in Dominica, the best timing matches make
two lists identical. Either finds every mark of the other and none of
the marks outside it. Adding any number of pulses unseen by all three
lists cannot make those recovery rates agree. A looser timing allowance
leaves no observable omissions at the optimum.

[Original plan](plan.md) · [Full output](results.txt) · [Exact calculation](method.md) · [Open question](../../theories/current/shared-denominator.md)

## Original decision

The [first plan](https://github.com/weals-theater/whales2human/blob/e353cdd8718db13703904940e65d5b3b4022f4f4/experiments/shared-denominator/plan.md)
asked about three fixed lists A, B and C. Imagine hiding a random
entry of B from someone who already made list C without seeing B.
How often would C recover the entry? How often does C cover a pulse
absent from B in the first place? The second rate also counts any
pulses that all three missed in its denominator.

For each of the six directions take the absolute difference in rates.
Let **D** be the smallest possible worst difference over a common
integer total N of pulses. We predicted D above 0.10 at **every**
alignment maximizing pair agreements, with at least three linked
triples and observable omissions on every list. Otherwise withhold
for insufficient coverage or reject the prediction if an eligible
optimum reaches 0.10 or less. Ten percentage points is a stress test.

Each list has 15 marks. The seven counts in the table are exclusive
memberships in order **A, B, AB, C, AC, BC, ABC**. A pulse in ABC
counts as three pair agreements. U is the sum of the seven counts.
N can exceed U. We show the smallest minimizing N.

| Allowance per arrival | Agreements | Pooled counts | U | N | D |
| --- | ---: | --- | ---: | ---: | ---: |
| 0.5 ms, optimum | 39 | 3 0 0 0 0 3 12 | 18 | 18 | 1 |
| 0.5 ms, one fewer | 38 | 3 1 0 1 0 2 12 | 19 | 19 | 41/60 |
| 2.5 ms, optimum | 45 | 0 0 0 0 0 0 15 | 15 | 16 if one unseen | 1 conditional, withhold |

* **0.5 ms passes for these lists and this rule.** All optima give
  the same counts. With B first, C covers 15/15 marks in B and 0/3
  outside B at N=18. With one fewer agreement these become 14/15
  versus 1/4. Any larger N makes the latter rate smaller. Allowing
  up to one loss gives the full range 41/60 to 1. Even giving each
  direction its own N leaves these lower bounds unchanged.
* **2.5 ms is unscored.** All 45 agreements fit. There is no
  qualifying table even with one loss allowed. D=1 requires assuming
  at least one pulse outside all lists. That pulse was never observed.
* At either allowance the three separate pair maxima sum to the
  joint optimum. Minimizing U also gives the same single pooled
  table as maximizing agreement. Leaving out any train gives the
  same numerical bounds but only two triples, below the planned
  minimum. Dropping the only tag group, the only date or the date
  affected by a clock fault are the **same exclusion**. Zero triples
  remain. No between-date uncertainty can be estimated.

## Later sensitivity to alignment

The [second plan](https://github.com/weals-theater/whales2human/blob/ed6325d30ab7221e23c85e8aeb501c26dda95347/experiments/shared-denominator/tradeoff-plan.md)
followed the original scores. We allowed every timing-compatible
alignment and asked how many agreements one must relinquish to reach
each threshold. The [third plan](https://github.com/weals-theater/whales2human/blob/caae22591470dfa10dc1a2b41414e9c575f40175/experiments/shared-denominator/relaxation-plan.md)
then asked how much of the cost follows just from counting. Keep
each train's list sizes and three individual overlap caps. Allow
every table under those caps, ignoring which marks could match in
time. In both searches require U greater than each list size.
Floor 3 requires three matches per pair **in each train**. It uses
only the count floor of the [register](../../tools/coda-pairs.md).
We never reapply its 5 ms nomination band.

| Allowance | Floor | Eligible pooled tables with timing / counts only | Loss for D ≤ 0.10 with timing / counts only | Loss for D = 0 with timing / counts only |
| --- | ---: | ---: | ---: | ---: |
| 0.5 ms | 0 | 4,262 / 4,848 | 9 / 3 | 12 / 12 |
| 0.5 ms | 3 | 125 / 278 | 9 / 3 | 12 / 12 |
| 2.5 ms | 0 | 5,125 / 5,215 | 9 / 3 | 18 / 18 |
| 2.5 ms | 3 | 255 / 405 | 12 / 3 | 18 / 18 |

At 0.5 ms one can reach D=1/20 by losing just three agreements
**on counts alone** with (0,0,3,0,3,3,9), N=19, one unseen.
With the observed intervals, losing eight still leaves D at least
17/105. Losing nine allows (3,3,2,3,2,2,8), N=23, none unseen,
D=1/24 even with floor 3. Exact equality first occurs at a loss of
12, for example (3,3,3,3,3,3,6), N=25, one unseen. The [output](results.txt)
gives every improvement and witnesses at both thresholds. The last
value carries forward between printed losses. These sets count
distinct tables, without probabilities for the alternative alignments.

## A different question in Hawaii

This worked example uses only two previously seen [joint tables](https://github.com/weals-theater/whales2human/blob/50ba77634138075b705b9e8228cee1eeb18dcf9b/experiments/window-recovery/results.txt)
of [T-4548](https://github.com/DenisSergeevitch/whales2human/pull/4548)
at its original tolerances, also checked in [review](https://github.com/DenisSergeevitch/whales2human/pull/4548#pullrequestreview-6533622042).
A and B read the same unmarked images using the same model. C is the
machine catalogue. Joint membership counts are (4,8,7,23,0,1,7) for
spans touching the windows and (4,8,7,21,0,1,7) for starts inside.

| Catalogue rule | U | C first, both readers | All six directions |
| --- | ---: | --- | --- |
| Overlapping span | 50 | 37/1674 at N=85, 35 unseen | 50/99 at N=51, one unseen |
| Start inside | 48 | 7/290 at N=79, 31 unseen | 136/279 at N=49, one unseen |

For example, at N=85 the larger C→A or C→B gap is about 2.21 points,
yet A→B differs by 14/18 − 9/67 = 388/603. Restricting attention to
what B saw gives C→A equal to 7/8 − 7/15 = 49/120. Restricting to A
gives C→B equal to 7/7 − 7/11 = 4/11. These conditional comparisons
cannot count what all three missed.

One additional exploratory check after seeing those counts allows
only deletions of C-only marks, with every other mark and link fixed.
All six differences reach at most ten points **only** with three such
marks retained and N=30. This would require removing 20 of 23 or
18 of 21. The worst difference then is 13/161. This restricted
scenario does not estimate how many false positives there are.

## Evidence and replay

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
  Whale Project, retagged by Assayag, Gero, Paradise and Diamant
  ([paper](https://doi.org/10.1080/09524622.2026.2684665), [CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)).
  Use the 3,933-row table and [@lemonleks's register](../../tools/coda-pairs.md)
  at the [pinned hashes](plan.md#three-linked-pulse-trains). Separate
  dataset terms are unclear. No source rows or audio redistributed.
* Of 461 links on 906 rows, 445 components have two rows, four
  have three and one has four. One three-row component lacks the
  required three direct links. The other three pass every screen.
  All have five marks per tag on sw078a/b/c, **19 March 2015**, a
  single group already used by [T-4440](../third-witness/README.md)
  and [T-4516](../pulse-loss/README.md). The [known faults](../../tools/known-faults.md)
  include two date spellings, an hour error in 078a and a [clock
  jump](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test)
  on 078c. All selected 078c rows end before the jump. We use
  within-row spacings and the register date, without absolute clock
  alignment. The 30,625 s exclusion on 106a removes no triple.
* [S08](../../SOURCES.md#s08-hawaiian-array), NOAA PIFSC HICEAS 2017
  via DCLDE 2022 and [T-1539](../hawaii-codas-card.md) by @yesetsissenov
  after @lemonleks. These are 36 selected windows on 16, 19 and 31 July,
  18 September and 28 October 2017 after T-4548's four clock exclusions.
  No independent sample, new annotation, exposure estimate or audio test.
* [Why this matters for detection](../../theories/current/start-detection-guide.md).
  Maximizing agreement can favor the very dependence being measured.
  The analysis assumes all marks are real and each shared column
  represents one direct pulse from one source. An echo, false mark,
  misplaced peak, mistaken link or two callers in one row can invalidate
  the comparison. Nothing identifies the caller or listener, establishes
  tag attachment, counts true omissions or tests a behavioral response.

Run from the repository root with the original CSV outside the tree.
Python 3.14.2, standard library only. Set S19A to its path. Keep
assertions enabled. The last command compares the complete output.

```sh
p=experiments/shared-denominator
r=tools/coda-pairs.csv
out=$(mktemp)
(
  python3 -I -B "$p/recover.py" &&
  python3 -I -B "$p/compare.py" "$S19A" "$r" &&
  python3 -I -B "$p/independent.py" "$S19A" "$r" &&
  python3 -I -B "$p/trade.py" "$S19A" "$r"
) > "$out" && diff -u "$p/results.txt" "$out"
```
