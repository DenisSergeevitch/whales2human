# Which guarantees survived new recordings?

[Result](../theories/failed/missing-mark.md) · [extension plan](missing-mark-transfer-plan.md) · [code](missing_mark_transfer.py) · [field roster](missing-mark-checks.md)

## Two fixed rules

Use the [S01](../SOURCES.md#s01-dominica-dialogues) EC1 2005–12 calls for training, then all 859 eligible [S82R](../SOURCES.md#s82r-recording-identifiers) calls for testing. These calendar periods are disjoint. Both have been examined in earlier work. The extension was planned after seeing the original analysis. Binary vessel flags determine eligibility only. Neither label nor date enters either rule.

After deleting an interior mark describe the four clicks by two interior times as fractions of span, by total span alone, or by all three coordinates. Each observed four has one such description. Each five has three. Around a point allow ±.005 on each fraction and ±20 ms on duration independently. Treat each range as closed. Protect every older rival. An older H qualifies only if every one of its boxes is disjoint from all older rival boxes.

- The **smallest** rule that guarantees all qualifying H accepts exactly the union of their boxes. For a test H check coverage of every box. Cut at every relevant boundary in one dimension. Within each open interval the set of boxes present is constant. Recursively check the remaining dimensions. The finite union is closed, so coverage extends to all cut faces. A rival can give a false alarm as soon as any of its boxes intersects that union.
- The **largest** rule that protects all older rivals accepts everything outside their boxes. A test H passes if its boxes never touch those rivals. A test rival can pass if some point is outside their union.
- Both rules attain the same older optimum at zero possible false alarms. No later examples choose their shapes. For raw timing results check only the centers of the later boxes against the unchanged rules. Every one of the 2,521 later shape boxes stays in the ordered triangle.

## Test counts

Each triple gives **H hits / fours called H / other fives called H**, from 670 / 28 / 161 later rows. At the reported times require every deletion view of an H and count any successful rival view. Under uncertainty also require every allowed time for H and count any allowed time for a rival. Different rows can have different worst cases.

| Information | Older H kept of 1,741 | Smallest, recorded times | Smallest, with uncertainty | Largest, recorded times | Largest, with uncertainty |
| --- | ---: | --- | --- | --- | --- |
| Fractions | 8 | 0 / 0 / 0 | 0 / 1 / 1 | 115 / 5 / 13 | 6 / 12 / 34 |
| Span | 249 | 241 / 6 / 6 | 225 / 7 / 9 | 255 / 7 / 14 | 226 / 9 / 23 |
| Both | 1,015 | 350 / 14 / 2 | **10 / 19 / 7** | 619 / 26 / 72 | 511 / 28 / 148 |

The planned joint rule was the smallest. It needed at least 268 guaranteed hits, at most one possible false alarm on fours, at most eight on other fives and more hits than either single rule. Only the cap on other fives passed. Of 660 missed H, 159 overlap an older rival. The remaining 501 lack full coverage without that direct conflict. Adding coverage could also expose more later rivals.

| Date | Guaranteed H | Possible false alarms on fours | Possible false alarms on other fives |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 0/11 | 12/18 | 1/11 |
| 2014-04-24 | — | 0/1 | — |
| 2014-04-29 | 0/15 | — | 0/5 |
| 2015-03-02 | 2/283 | 1/3 | 3/35 |
| 2015-03-19 | 2/52 | — | — |
| 2015-03-26 | 4/147 | — | 1/25 |
| 2015-03-31 | 1/106 | 1/1 | 0/17 |
| 2015-04-01 | 0/16 | — | 1/24 |
| 2015-04-07 | 0/1 | — | 0/11 |
| 2015-04-10 | 1/25 | — | — |
| 2016-04-12, EC2 | — | 5/5 | 1/33 |
| 2016-05-13 | 0/14 | — | — |

A dash means no eligible case. Date omissions leave 6–10 guaranteed H. Even removing 16 April 2014 leaves 7 of 10 fours exposed. Removing EC2 leaves 10/670, 14/23 and 6/128. The replay lists all dates and omissions for all methods. No date is a replication claim.

## What must give way?

**Post hoc.** In the joint test the 19 exposed fours have 296 conflicts with 198 distinct older H among the 1,015. Any single rule using these timing coordinates and tolerances in both periods must expose all 19 to guarantee those older H. To enforce a 5% cap we may exempt only one later four. At best 28 of the 198 conflict exclusively with that one row. We must therefore drop at least **170 older guarantees**. Retaining the other 845 and accepting their boxes attains this bound, exposing only seven other fives. Excluding EC2 changes the maximum to 885 with six other fives exposed. This uses later answers in the design.

What if some recorded fours are really damaged H? Even removing 18 exposed fours leaves one in ten exposed. Removing **all 19** suffices, and each admits such a reconstruction at the recorded times. For gaps x,y,z try splitting x equally, splitting y with 10 ms left in its second part, or splitting z equally. For a first or last split, equal parts maximize the smaller early gap or minimize the larger late one. In the middle, moving the inserted mark later only helps each H inequality until a 10 ms gap is reached. These tests decide existence exactly. Without EC2 all 14 exposed fours also admit a reconstruction and all 14 must leave. Removing every compatible four leaves zero exposed among only two controls in either analysis. A missing mark is possible in each compatible instance. We do not know that it happened in any of them.

A further check shows why compatibility is weak evidence. Simply split the last observed gap in half. This works over the **entire** allowed timing range for all 19 exposed fours and seven of the other nine. For interior fractions x and y the conditions are 2x+y > 1, 3y−2x > 1 and 12y ≥ 7. Reduce their left sides by .015, .025 and .060 respectively for the worst corners. Multiply the least possible gap fraction by span minus .020 s and check the 10 ms floor. The added mark may move with the surviving times.

This sensitivity just removes compatible rows from the four-mark controls. It does not award successes for reconstructed fives. An independent count of originally emitted clicks would decide which control population is relevant.
