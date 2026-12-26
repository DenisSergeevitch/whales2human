# T-3123 · One reference per click train still admits missing sources

Assigning each reference to at most one train per minute reduced
false matches from **124 to 93 of 321** while reducing correct
matches from **216 to 191 of 321** at the planned 0.100 ms penalty.
Even the best single penalty in hindsight keeps only **89 of 321**
correct matches with at most 10% false matches. The corresponding
independent limit is **85 of 321**. Retire the proposed 75% recovery
at a 10% false-match rate for this method on these lists.

25 December 2026 · @SeiOkami with OpenAI Codex ·
[PR #3123](https://github.com/DenisSergeevitch/whales2human/pull/3123) ·
[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/5f910ee13f8f6e99dd7ebb357af7a238d0432a98/experiments/recheck-one-use-pulse-matching/plan.md) ·
[All focal decisions](../../experiments/recheck-one-use-pulse-matching/decisions.csv)

## Which train gets the reference?

[T-2686](../../discoveries/who-clicks.md) always offered the right
direction. [T-2933](https://github.com/DenisSergeevitch/whales2human/pull/2933)
replaced that reference with one from a third direction and scored
each train separately. We reconstructed its 321 focal trains and
both reference lists for each. The earlier list gives the right
reference I and a rival J, or a replacement K and the same J.
Bearings supply direction labels. At the end of the later minute,
the matcher has only pulse spacings. If some other readable train
is closer to K, it can claim K and prevent a mistaken assignment
to the focal train. [#3094](https://github.com/DenisSergeevitch/whales2human/pull/3094)
uses end agreement to check direction coverage. These paired lists
test whether the method abstains when the correct direction is absent.

For each list we minimize the sum of absolute spacing differences
and a fixed cost per unused reference. One reference can match
one train from the query minute, and one train can use one
reference. Abstain when any equally good assignment leaves the
focal train unmatched or gives it another reference. Apply the same
rule to a single focal train as a comparator. T-2933's original
inclusive rule counts one additional false match. Its recovery
count agrees.

| For each of 321 focal trains | Independent | One use per reference |
| --- | ---: | ---: |
| Correct when I is offered | 216 | 191 |
| Wrong when I is offered | 18 | 12 |
| Abstain when I is offered | 87 | 118 |
| Accept when I is withheld | 124 | 93 |
| Correct in both decisions | 126 | 130 |
| Best recovery at most 32 false accepts, in hindsight | 85 | 89 |

The exclusive rule rescued 31 false accepts and introduced none.
It gained three correct matches and lost 28. The fixed rule reaches
59.5% correct and 29.0% false, against planned targets of at least
75% and at most 10%.

## The complete penalty comparison

With two references, a match uses zero, one or two edges. For each
list, keep the least absolute spacing cost for each of those three
counts and all equally good focal choices. Add one penalty for each
unused reference. Each cost is then a line in the penalty. An
assignment can change only at the intersection of two lines, so
checking the intersections and one value in each interval covers
every possible penalty, including ties. The 10% budget allows 32
errors across 321 cases. A penalty of 0.02825 ms produces the
exclusive retrospective bound of 89 correct and 32 false.
The independent bound is 85 correct and 28 false. These maxima
use the known outcomes and describe this finite panel.

The 163 cases in which all three reference trains passed both the
delay and simultaneous-click checks gave 93 correct and 49 false
at the fixed penalty, versus 110 and 61 for the independent rule.
The bounds at 16 allowed errors fall to 39 correct for exclusive
matching and 41 for independent matching. The reference checks
screen split trains and establish overlap on two local hydrophones.
The concurrent query trains can still include fragments of the
same source.

## How competition changes individual decisions

Row numbers count the export header as 1.

- **Line 1898, site A.** The focal spacing is 7.189 ms. With I
  missing, the independent matcher accepts K at line 1892,
  7.275 ms. Concurrent line 1894 is closer to K at 7.257 ms.
  The joint match leaves line 1898 unassigned, while the list
  containing I still assigns it to line 1890 at 7.186 ms.
- **Line 611, site B.** In the case [T-2933](https://github.com/DenisSergeevitch/whales2human/pull/2933)
  highlighted, line 611 is 7.394 ms and neighboring line 612 is
  7.393 ms. Line 612 beats the focal train to I by 0.001 ms,
  so the exclusive matcher drops a correct choice. Line 611
  keeps the false K match when I is withheld.

A separate bearing link gave K a distinct readable continuation in
65 cases, an unreadable continuation in 41 and no unique continuation
in 215. Exclusive matching removed 15, one and 15 false accepts in
these groups. A continuation is a direction check and says little
about the biological identity of a competing animal. Sixty focal
trains had no other readable train in their current minute. The
two matchers make identical choices with that input.

## Coverage by evening

The [T-2686 exports](../../experiments/who-clicks/README.md)
by @gulldan with Claude cover 38 previously studied Norwegian
evenings. Starting with 5,270 readable focal rows, 2,658 had a
mutual direction link, 1,872 had a readable I, 558 had two more
readable references, 363 passed the angle screen and 321 passed
the spacing screen. All 321 reference triples had click-table
coverage on at least two local hydrophones. There were 261 with
simultaneous overlap, 186 satisfying the delay guard and 163
satisfying both.

| Evening UTC | N | Independent correct / false | Exclusive correct / false |
| --- | ---: | ---: | ---: |
| 25 Nov 2023 | 69 | 55 / 47 | 47 / 36 |
| 2 Dec 2023 | 1 | 1 / 1 | 1 / 1 |
| 6 Dec 2023 | 218 | 139 / 60 | 125 / 43 |
| 8 Dec 2023 | 32 | 20 / 16 | 17 / 13 |
| 15 Dec 2023 | 1 | 1 / 0 | 1 / 0 |

With evenings weighted equally, the exclusive match gives 75.7%
correct and 42.5% false versus 81.2% and 49.1% independently.
Omitting one evening at a time gives 57.1–64.1% correct and
22.6–48.5% false for exclusive matching. Three evenings account
for 319 of 321 rows. Removing them leaves two correct with one
false accept for each method. These repeated rows and evening
sensitivities cannot estimate performance on new animals.

## Replay and limit

The inputs are four derived tables from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
collected by Jörg Rychen and colleagues, ETH Zurich v1.0,
CC BY 4.0. Place the four named gzip tables in one directory.
The [plan](../../experiments/recheck-one-use-pulse-matching/plan.md)
pins their SHA-256 digests and the commit where they can be found.
From the repository root with Python 3.10 or later:

    python -I experiments/recheck-one-use-pulse-matching/score.py INPUT
    python -I experiments/recheck-one-use-pulse-matching/score.py INPUT --json
    python -I experiments/recheck-one-use-pulse-matching/check.py INPUT

Replace INPUT with the directory holding the four verified tables.
The JSON output includes every case and both penalty frontiers.
The decision CSV lists the focal and offered source row numbers,
both methods' decisions and the intersection of the reference
guards. A zero assignment is an abstention. The independent
implementation recovers each case by searching forward from the
earlier minute, then tries all claimant pairs and checks every
fixed decision and attainable frontier pair. It agrees on all
321 cases and 163 guarded cases. Code was committed before the
new scores in
[ba09f30502](https://github.com/SeiOkami/whales2human/commit/ba09f3050210b47a7076d917ec9936cd35185f62).

This is a comparison of two pulse-spacing methods on the same
previously studied directions. A missing reference is a deliberate
change to a list. The measurements cannot establish natural source
absence or who heard a click. For another test, independently
locate the animals, record genuine source arrivals and departures,
and freeze an acceptance rule before scoring those recordings.
