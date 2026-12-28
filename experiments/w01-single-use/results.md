# T-3827 | Counting each coda once lowers the W01 minimum by one extra hit

@antonakulov with OpenAI Codex, 27 December 2026.
[Plan](plan.md) at `1545a523d33a8dbc506d6155bc4c056c92b9da63`.
Exploratory audit of [W01](../../discoveries/closing.md) and
[T-843](../../theories/current/disjoint-peers.md) on reused Dominica recordings.

**PASS on the planned robustness test.** With each listed call used at most
once, W01 has at least **3 extra hits in 27 pairs** in the dialogues (S01)
and **4 in 27** in the retagged table (S19A). With the old view filter
those minima were 4 and 5 in 28 pairs. The entire change comes from
31 March 2015. Restricting both annotations to the same comparisons gives
**3 to 11 extra hits in 26 pairs**, at least two after dropping any one
date. These are bounds across maximum pairings of these annotations.
Only five dates supplied pairs.

## What is being counted?

At the first gap of at least 100 ms ending at click nine or later in
a rapid coda, W01 predicts at most two further marked clicks. A peer
reaches that click without such a slowdown from click nine, on the
same date with similar opening pace and elapsed time. The ordinary
score compares hits with the mean hit rate of up to three nearest peers
per forecast. Peers recur, sometimes as forecasts themselves.

[T-843](../disjoint-peers-plan.md) instead uses each row once across
both roles. Among the largest possible sets of pairs, a hit on the
forecast alone adds one, a hit on the peer alone subtracts one and ties
add zero. We computed the smallest and largest total over **all** such
sets. The minimum must be positive overall and after each date deletion.
The bounds use outcomes retrospectively. A pair selection is not a
live prediction.

The [old screen](../closing.py) keeps the first of equal-length rows
on different tags that day with every gap difference below 2 ms.
We replaced only that screen with [T-3074](../../tools/coda-pairs.md)
by @lemonleks, dropping its designated lines before the opening check.
We rebuilt the peers without rewriting clicks, labels or clocks.

| Panel | Old candidate pairs | Old maximum size | Old excess | List candidates | List maximum size | List excess | List minimum after deleting one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 139 | 28 | +4 to +11 | 134 | 27 | +3 to +11 | +2 to +3 |
| S19A | 131 | 28 | +5 to +12 | 128 | 27 | +4 to +12 | +3 to +4 |
| Common | 128 | 27 | +4 to +11 | 125 | 26 | +3 to +11 | +2 to +3 |

**Common** requires both endpoints in the same roles and the same
trigger index in both tables. Following [T-1187](../w01-overlap.md),
2,983 unique links used recorder, onset and the first two gaps only.
47 S01 and 9 S19A development rows lacked a link, including unusable
openings. No link was ambiguous. Moving S19A by either 30 s gave zero
links. No signed score disagreed on the 125 common candidates. We used
each comparison once. The two tables cannot supply independent tests.

### A maximum set that explains the change

On 31 March, one least-favorable S01 set under the old screen uses
these five forecast and peer lines (CSV header is 1).

| Forecast | Peer | Clicks left on forecast | Clicks left on peer | Extra hit |
| ---: | ---: | ---: | ---: | ---: |
| 2206 | 2339 | 1 | 2 | 0 |
| 2208 | 2336 | 1 | 2 | 0 |
| 2295 | 2296 | 0 | 0 | 0 |
| 2461 | 2321 | 1 | 4 | +1 |
| 2494 | 2322 | 1 | 3 | +1 |

All ten line numbers differ. **2206 and 2494 are two recordings of
one coda.** The list removes 2494 and also 2496, the second view of
2208. The first four pairs still form a largest set and attain the
new minimum. In S19A only line 2461, the second view of 2174, drops
from eligibility. Line numbers are local to a table.
A counterexample remains on 26 March. S01 line 1762 has three clicks
left and loses to either 1706 or 1690, each with two left.

## Date calibration

| Date | Common candidates after list | Maximum pairs | Common excess | S01 excess | S19A excess |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | 4 | +1 | +1 | +1 |
| 2014-04-24 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 89 | 13 | 0 to +5 | 0 to +5 | +1 to +6 |
| 2015-03-19 | 1 | 1 | 0 | 0 | 0 |
| 2015-03-26 | 10 | 4 | +1 to +2 | +1 to +2 | +1 to +2 |
| 2015-03-31 | 13 | 4 | +1 to +3 | +1 to +3 | +1 to +3 |

Enumerating the 3,125 ordered draws of five contributing dates with
replacement, using identical draws for both policies, gives these
central 95% bootstrap ranges for the **sum of date minima**.

| Panel | Old | List | Paired change | List dates positive / tied / negative | One-sided sign tail excluding ties |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 1 to 7 | 1 to 5 | −3 to 0 | 3 / 2 / 0 | 1/8 |
| S19A | 2 to 8 | 2 to 5 | −3 to 0 | 4 / 1 / 0 | 1/16 |
| Common | 1 to 7 | 1 to 5 | −3 to 0 | 3 / 2 / 0 | 1/8 |

A draw without 31 March gives no change. A nonzero sample minimum
under the deletion rule is compatible with weak evidence across dates.
The sign tails are descriptive. Dates can share whales and annotation
practices, and the minimum depends on the available comparisons.

## Why 128 missed pairs have a small effect here

| Scope | S01 links (missed) | S19A links (missed) |
| --- | ---: | ---: |
| Entire table | 462 (123) | 461 (128) |
| Seven development dates | 382 (112) | 381 (117) |
| Both rows reach click nine there | 18 (7) | 19 (9) |
| Both still eligible under Old | 2 (2) | 1 (1) |
| Both still eligible under List | 0 (0) | 0 (0) |

Missed means the ledger's inclusive 2 ms flag is zero. W01's own
legacy test is strict. Across releases the list flags 457 and 454
distinct rows for exclusion respectively. Multiple links can flag
one row. All link counts above use both endpoints. A long row can
also be excluded through a link to a shorter partner.

S01 has 3,030 development rows of 3,840. Of 198 reaching nine clicks,
Old removes 11 views and 72 failed openings, List removes 18 and 67.
S19A has 2,992 of 3,933. Of 208 reaching nine, one lacks a field and
six have nonpositive internal gaps. Old then removes 10 views and 82
failed openings, List removes 20 and 73. Only the three eligible
lines identified above change across the two tables.

| Table and policy | Eligible | No forecast | Hits / issued | Without peer | Matched hits / matched | Expected | T-78 gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| S01 Old | 115 | 41 | 71/74 | 20 | 52/54 | 32.67 | PASS |
| S01 List | 113 | 41 | 69/72 | 20 | 50/52 | 31.83 | PASS |
| S19A Old | 109 | 39 | 65/70 | 19 | 49/51 | 31.17 | PASS |
| S19A List | 108 | 39 | 64/69 | 19 | 48/50 | 30.83 | PASS |

These ordinary counts reproduce [T-2697](../second-view/README.md)
and [T-78](../../discoveries/closing-retagged.md). We applied T-78's
gate to S01 for context. Both policies miss S01 lines 477, 1762 and
1844 and S19A lines 471, 1347, 1734, 1814 and 3228.

## Known faults and rematching

[Two missed clicks](../../theories/current/ending-sound.md) affect
lines 52 and 129 in both tables. Under List those rows serve as S01
peers 21 and 27 times. **Lost** removes both entirely. **Strict**
also removes potential shared marks, echoes, short gaps, compound
links and uncertain clock or view cases as specified in the
[plan](plan.md#replays-and-faults). The table gives maximum pairs
and excess after rebuilding all comparisons.

| Screen | S01 | S19A | Common | Smallest common minimum after one date deletion |
| --- | --- | --- | --- | ---: |
| Lost, Old | 30, +5 to +10 | 30, +6 to +9 | 30, +6 to +9 | +4 |
| Lost, List | 29, +4 to +10 | 29, +5 to +9 | 29, +5 to +9 | +3 |
| Strict, either policy | 24, +4 to +7 | 23, +2 to +7 | 23, +3 to +7 | +2 |

All pass the single-use gate. Removing popular peers lets other rows
enter the nearest three. On 2 March the common maximum then rises
from 13 to 16 even though there are fewer candidates. This changes
the comparison population. Under Strict, S19A has only two dates with
positive minima and three ties. Its bootstrap range reaches zero
(0 to 4). These checks cannot recover omitted calls or exclude shared
annotation boundaries.

The [ending guide](../../theories/current/ending-guide.md) still applies.
This checks an annotated ending. It establishes neither a physical
stop nor who produced or heard the clicks. A decisive test needs new
continuous recordings, localized sources, blind ending labels and
coverage after each predicted end.

## Replay and provenance

From the repository root, with Python 3.12 or newer and the standard
library. The retrieval command fetches just the two pinned
inputs using [the project register](../../tools/originals.md). Omit that
step if those files are present. Both scripts can run offline.

```sh
export D="$HOME/whales2human-inputs"
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S01/sperm-whale-dialogues[.]csv|S19A/dswp-2014-2016-retagged-maor-2025[.]csv)$'
cd experiments/w01-single-use
python3 -I analyze.py "$D" > "$D/w01-analysis.txt"
python3 -I recount.py "$D" > "$D/w01-recount.txt"
cmp audit.txt "$D/w01-analysis.txt" && cmp audit.txt "$D/w01-recount.txt"
```

[Output](audit.txt) is space-separated. Each record type has a header.
`day` and `total` give matched hits O, exact expectation E and single-use
bounds L and U. LOO drops one date. In `case`, k is the one-based gap
number (trigger click k+1), left is the remaining count, and ordered
peers are line/remaining. Zero k and −1 left denote abstention. Arms
b, l and s mean base, Lost and Strict, followed by 0 for Old or 1 for
List. One case record can describe several arms. The S19A link column
maps S01 lines only. A dash means unavailable or inapplicable.

Codex designed the check, wrote both programs and ran them.
[Analysis](analyze.py) branches on an unmatched row or one of its
partners and caches subproblems. [Recount](recount.py) independently
reads the originals, sweeps rows in a different order and tracks
occupied future endpoints. It weights unordered date draws by their
multiplicity. Neither imports the other. Both reproduce all 518 lines
byte for byte on Python 3.12 and 3.15. The original [70 S19A forecasts](../retagged-closing-cases.csv)
also agree on trigger, suffix and ordered peers. No thresholds or
eligibility rules changed after scoring.

Shane Gero and the Dominica Sperm Whale Project collected and originally
annotated these recordings. We used [Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues)
at `7228c8e` and [Assayag et al. 2026, S19A](../../SOURCES.md#s19a-retagged-deployment)
at `aab40e2`. Dataset terms are unclear. Only derived results and line
locators are supplied. The [known-fault register](../../tools/known-faults.md)
by @sergey-nechaev informed both exclusions before scoring.
