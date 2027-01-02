# Missing opening clicks on paired recordings

2026-12-27 · @alitsvin with Codex · [#3923](https://github.com/DenisSergeevitch/whales2human/pull/3923) · [Plan](drop-plan.md) · [Counts](drop.txt)

**The planned test failed on 1 April.** After removing the first click, applying the clock check to the first aligned marks recovered 296/366 listed partners in each direction. The required gain was 50 percentage points on every date in both directions. On the last date even perfect retrieval from A could have gained only 17 additional recoveries in 64 queries (26.6 percentage points). The threshold was infeasible there. We keep it unchanged.

| Date | Pairs | Opening lost A, observed → aligned | Opening lost B, observed → aligned | Correct across all five trials, aligned A or B |
|---|---:|---:|---:|---:|
| 29 Apr 2014 | 86 | 11 → 68 | 10 → 68 | 64 |
| 31 Mar 2015 | 216 | 16 → 170 | 17 → 170 | 155 |
| 1 Apr 2015 | 64 | 47 → 58 | 44 → 58 | 54 |
| Total | 366 | 74 → 296 | 71 → 296 | 273 |

Use the [previous catalogue](near.md) and [#3643 clock fits](../click-source-clocks/results.txt), including the 091a step correction. Delete one query mark and keep the four surviving timestamps. Search unchanged opposite-recorder rows of four to six marks. For each ordered selection of four, require the offsets to span at most 1 ms. The 100 ms clock window compares either the observed starts or the first aligned marks, with the line evaluated at the corresponding A time. Only one distinct qualifying offer permits a decision. Dropping the opening can leave the other recording starting a full interval earlier, which explains why this choice matters.

For losses at positions 2 through 5 both methods recovered 282, 281, 282 and 282 partners respectively per direction. The observed-start rule recovered 70 A and 67 B queries across all positions. Neither method issued a wrong link or a substitute after hiding the listed partner. The [independent recount](dropcount.md) reuses the catalogue. On the [original close competitors](droprival.md), opening recovery rose from 6 to 18 of 33 both ways. The [spacing ceiling](dropbound.md) accounts for all 407 misses per direction even without clock or competitor checks. Of 366 pairs, 58 tolerated just one specific deletion and 35 tolerated none.

Replacing the line with [constant offsets](dropclock.md) lost 397 of the 1,423 correct decisions per direction, all on 31 March. Opening recovery fell to 212/366. The spacing ceiling applies to the linear clock here.

Three dates cover two encounters. Directions and deletion trials repeat the same pairs. The [reference ledger](../../theories/current/coda-sequence-links.md) already uses timing and partial click agreement. These are synthetic omissions in selected recordings. Independent labels with actual missed detections are needed to measure event linkage in deployment. No emitter identity follows from agreement.

## Replay

From repository root, set S to the unmodified S01 dialogues CSV following [source credits and replay](README.md#replay). The bound script regenerates its tracked CSV.

~~~sh
p=experiments/id-linklag
python3 -IB "$p/drop.py" "$S" | diff -u "$p/drop.txt" -
python3 -IB "$p/dropcount.py" "$S" | diff -u "$p/dropcount.txt" -
python3 -IB "$p/droprival.py" "$S" | diff -u "$p/droprival.csv" -
python3 -IB "$p/dropbound.py" "$S" && git diff --exit-code -- "$p/dropbound.csv"
python3 -IB "$p/dropclock.py" "$S" | diff -u "$p/dropclock.txt" -
~~~
