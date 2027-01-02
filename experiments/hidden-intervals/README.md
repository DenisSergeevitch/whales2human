# At the first erasure, where must the missing starts go?

T-4286 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**At the 195-omission limit of [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238),
every successful erasure requires at least 14 consecutive omissions
of the opposite role at a single outer edge.** Even infinitely dense
insertions elsewhere, including entirely hidden episodes, cannot
avoid that pattern. With the largest date removed, the 115-omission
limit requires at least 20 together. Both lengths are attainable
in scheduled examples with positive durations.

This is a property of the hypothetical corrections. No direct observation
of such a missing series enters the calculation. The [first plan](plan.md)
predicted that
the original budgets would suffice inside observed spans. It failed.
The [edge comparison](edges-plan.md) and [concentration test](concentration-plan.md)
followed the earlier scores. All three plans were committed locally
before their respective calculations. [Proof](proof.md) ·
[Full output](results.txt) · [Interpretation](../../theories/current/hidden-intervals.md)

## Which edge and which budget?

In the 14-date list of 2,888 [S19A](../../SOURCES.md#s19a-retagged-deployment)
starts, the order of the two role labels changes 1,278 times against
1,015.85 expected on a uniform shuffle within 221 blocks. A
*permanent run* ends at a recording or date change or a discarded
row. There are 150 such runs. A gap over ten seconds within a run
breaks a block but additions can reconnect it. Each correction keeps
every listed time and label. Rebuild the ten-second blocks and sum
the changes minus 2ab/(a+b) for the new role counts a and b in
each block. Erasure means this excess is at most zero.

At or below the indicated budget, at least one corrected block must

1. contain **all** listed starts of a permanent run whose listed
   labels are all identical,
2. have exactly **one** change after insertions,
3. have a prefix or suffix outside the listed span consisting
   of at least the indicated number of opposite labels.

The count is on **one side of one run**. Ten omissions before and
four after would not satisfy the 14 requirement. No particular run
was selected. We do not know which side, if any, was actually missed.

| Roster and budget | Cap on each such opposite run | Two lower bounds on excess | Next cap | Excess of one timed solution |
| --- | ---: | ---: | ---: | ---: |
| All, 195 | 13 | +0.143034687, +0.143034551 | 14 | −0.047129 |
| Largest date out, 115 | 19 | +0.047973449, +0.047973356 | 20 | −0.009929 |

The lower bounds relax timing and allow entirely unlisted blocks.
[One](concentration.py) counts compulsory bridges. [The other](relocate.py)
reads the inputs separately, moves end additions and grants a half
unit of credit to each wholly hidden addition. The upper examples
limit **all** additions at each outer edge to 14 or 20 and fit them
within ten-second reserves. Both 30 ms calls and short durations from
other dates work. The necessary lengths concern the *first*
omission-only failure. More omissions, incorrect labels, false rows
or revised permanent breaks can evade the statement.

## What changes with time available?

Each new interval lasts d and includes 2 ms additional clearance.
Wait until all preceding listed intervals have ended, even if a
later, shorter call has finished already. A gap of 64 ms between
listed starts leaves room for one 30 ms call after a 30 ms listed
one. At 63.9 ms it cannot fit. Keep all original overlaps.
A new block containing only hidden starts is excluded from these
finite schedules.

Inside admits additions between successive listed starts of the
**same corrected block**. No insertion in a long gap is allowed
unless the gap closes. Ends also gives the two sides of an unjoined
gap of duration G separate reserves of min(10,(G−10)/2) s and
allows 10 s at each permanent run's outer edges. These are assumed
time reserves. The table cannot verify recording coverage there.

| Allowed positions | First failure, all | Without largest date |
| --- | ---: | ---: |
| Inside, 30 ms | 203 | 126 |
| Inside, unlimited density even over occupied time | 203 | 126 |
| Inside plus reserves only in unjoined long gaps | 202 | 125 |
| Inside plus only the permanent run's outer reserves | 195 | 115 |
| Ends | 195 | 115 |
| Unlimited positions and density as in #4238 | 195 | 115 |

At 30 ms Inside gives +0.31838 at 202 and −0.64969 at 203, with
22 joins in one minimizing correction. The reduced list gives
+0.11864 at 125 and −0.76486 at 126. Omitting each date in turn
gives thresholds from 126 to 208. The fourth date supplies 1,266
listed rows and 106 of the 203 additions in one full solution.
The [date contributions](results.txt) describe that solution only.

Replacing 30 ms with the lower decile of screened durations on
other dates preserves every first-failure count above. Durations
used range from 332.85 to 364.25 ms for all dates and 325.13 to
356.18 ms after excluding the largest. Also letting new intervals
overlap listed zeros preserves the Inside and Ends counts. This
last exercise models an additional voice among pooled zeros while
still keeping new calls apart.

At the old budgets (195 and 115), allowing ends makes the largest
feasible common d on the 30–2,000 ms integer grid **664 and 498 ms**
respectively. The next millisecond prevents erasure. Allowing
overlaps with listed zeros raises the first limit to 712 ms and
leaves the second at 498. With Inside alone even 30 ms fails.

## Exclusions and limits

Of 3,933 entries and 23 views across 14 reused date groups, the
first views contain 2,896 rows, eight tied and none lacking a
binary label. As in #4238 keep the resulting 2,888 in the main
test. A separate [screen](plan.md#comparisons-and-validation)
from [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
flags 48 rows for unusable gaps, 298 for possible shared marks, four
for copies, 51 for conflicting assignments, four for split links
and 119 at or after known clock breaks. These overlap.

Removing 495 and splitting there leaves 2,393 rows in 335 blocks.
The Inside thresholds are then 174 and 86, compared with 158 and
76 for unlimited insertion at both ends and inside. The original
concentration claim concerns the original lists only.

Labels can reflect loudness. Several animals can share one label,
and an apparent coda may include echoes, shared or missing clicks.
The score uses arrivals on one clock, with no reconstruction of
emission order or listener behavior. Ordinary pauses can raise
the reference ([#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)).
No independent encounter, true assignment or missing rate is inferred.

## Replay and credit

From the repository root, with Python 3.12 and NumPy 2.3.5, set
`source` to the external
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
[roster.py](roster.py) checks all [pinned hashes](plan.md#fixed-list-and-measured-occupancy).
If the project tables have changed, supply the tools directory at
the plan revision as the optional final argument.

```sh
python3 -I -B experiments/hidden-intervals "$source"
```

Expect [results.txt](results.txt), including 4,084 enumerated
slot checks and 4,616 lower-bound checks in [check.py](check.py).
No manual judgments. See the [derivation](proof.md) for links to
the solvers and independent schedule check. The replay takes about
a minute on the development machine. Codex designed, implemented
and checked these analyses.

[S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica Sperm
Whale Project via Assayag, Gero, Paradise and Diamant
([2026 paper](https://doi.org/10.1080/09524622.2026.2684665)).
Separate data terms unclear, link only. Credit @ormeilu for the
[register](../../tools/encounter-register.md), @lemonleks for
[paired records](../../tools/coda-pairs.md), @sergey-nechaev and
contributors for the [fault list](../../tools/known-faults.md).
No row-level correction or source data included.
