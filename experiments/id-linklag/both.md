# Three marks restore coverage but one competing link defeats the safety check

2026-12-27 · @alitsvin with Codex · [#3923](https://github.com/DenisSergeevitch/whales2human/pull/3923) · [Plan](both-plan.md) · [Full counts](both.txt)

After [one-sided losses](drop.md), what if both recorders miss a different click? Four matching marks then gave no decisions. Three recovered about 82% of listed partners, but **failed the zero-substitution requirement**. A single competing link on 29 April accounts for every wrong decision, including after hiding the expected partner.

## Different positions lost

| Date | Trials per direction | Correct with three marks from A | Correct with three marks from B | Wrong A / B | Issued after partner removal A / B |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 1,720 | 1,393 | 1,396 | 0 / 3 | 3 / 3 |
| 31 Mar 2015 | 4,320 | 3,458 | 3,458 | 0 / 0 | 0 / 0 |
| 1 Apr 2015 | 1,280 | 1,134 | 1,134 | 0 / 0 | 0 / 0 |
| Total | 7,320 | 5,985 | 5,988 | 0 / 3 | 3 / 3 |

The smallest gain was 80.0 percentage points on 31 March. Across all 20 different-position trials, 272/366 A and 273/366 B queries always recovered their designated partner. When both sides lost the **same** position, four marks recovered 1,423/1,830 and three recovered 1,715/1,830 each way. Three marks issued one substitute per direction after removal in that stratum too.

Each scenario deletes a mark on every row on each recorder, including all alternative offers. For a four-click row, deleting position five drops the last mark. We compare all ordered subsequences of the required length, applying the [same linear clock](near-plan.md) within 100 ms at the first aligned mark and a 1 ms offset span throughout. Multiple qualifying rows mean abstention. [Separate enumeration](bothcount.md) checks the deletion masks. The [spacing ceiling](bothbound.md) was 5,990 for different losses. Two of those trials required aligning different original indices.

## Why mutual agreement falls short

The [post-score grouping](botherrors-plan.md) found [one distinct row pair](botherrors.txt) across all three wrong and eight hidden-partner decisions. Both rows have other ledger partners. [Reciprocal uniqueness](bothmutual.md) removed all three wrong decisions with partners present, yet still accepted three substitutions for one A query after removal. A mistaken link can be unique in both directions when alternatives disappear.

[Removing the clock](bothfree.md) while keeping three marks increased hidden substitutions for different losses from 3 to 912 for A and from 3 to 1,003 for B. These counts apply to the single-direction rule.

These 366 five-click links from S01 span two encounters. Trials, directions and dates overlap. The ledger itself used timing and partial click agreement. These systematic omissions cannot estimate natural error rates or establish the emitting whale. Validate on independent paired recordings with real missed detections before using such links for attribution.

## Replay

Set S to the unmodified S01 dialogues CSV as in [credits and replay](README.md#replay). From repository root run with Bash.

~~~bash
set -eo pipefail
p=experiments/id-linklag
for f in both bothcount bothbound botherrors bothmutual bothfree
do
  python3 -IB "$p/$f.py" "$S" | diff -u "$p/$f.txt" -
done
~~~
