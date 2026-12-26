# The shape gate removes 77 false suggestions and 27 correct ones

[Plan d33a3a208](id-calfreject-plan.md) · [Cells](id-calfreject-cells.csv) · [Omissions](id-calfreject-summary.csv) · [Code](id_calfreject.py)

The [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
half-separation rule fails the planned robustness check. On 82 supported
pooled queries, **5/82 (6.1%)** pass the shape gate. Omitting March 4,
2010 leaves **2/19 (10.5%)**, above the 10% limit. Both remaining
errors are 6i on February 12. On March 4 the other three errors are
two 6i and one 1+1+3. Every supported 6i passes, including all four
pooled cases.

## Which offers disappear?

The 160 pooled labels from Gero, Whitehead & Rendell S24G give 160
unique [#1950](caller-truth-screen.md) links to the same S01 records.
Of these, 26 fail the S01 noise screen, 16 have no prior candidate
and 36 have one. None of those 78 receives a suggestion. The 14
previously visible 3R calls have no candidate. All 82 offers come from
the other 146 pooled calls. Neither 6070 nor 6068 appears singly
in training, making every issued suggestion wrong under either label.
The earlier [pooled replay](id-calffull.md) had 81 offers under a
different gallery. Here both sides of each comparison use the same
historical unit, type and click count, with one earlier date sufficient.

| Baseline → gated | Wrong on pooled | Correct on named | Wrong on named |
|---|---:|---:|---:|
| Shape |82 → 5|39 → 12|74 → 9|
| Duration |82 → 30|43 → 27|70 → 29|
| Shape excluding March 4 |19 → 2|8 → 7|8 → 0|
| Duration excluding March 4 |19 → 9|14 → 6|2 → 0|

Named controls cover 113 calls in 11 shared cells, including 112
returns. The one newcomer is withheld by both gates. Shape keeps
12/39 correct suggestions but precision among named offers is only
12/21. In shared cells the gates retain 5/73 and 27/73 pooled offers
respectively. Nine additional pooled offers lack a named comparison.
Duration exceeds the 10% pooled error criterion even before omissions.

Restrict to the eight shape cells with at least one correct baseline
control. Weight each cell by pooled offers. Correct retention is 14.5%
versus 5/65 (7.7%) false retention. Without March 4 only two cells
remain. Both weighted rates are **25%** despite pooled correct retention
of 7/8. In one cell all seven correct controls and both errors survive.
In the other the sole correct control and all six errors disappear.
The comparison fails strict superiority. For duration the corresponding
full weighted rates are 38.4% versus 23/67 (34.3%).

The two possible IDs fall short of #2333's three-ID minimum. Supplied
unit and type are retrospective. Calls share dates and the catalogue
labels use pulse evidence. Neither rejection nor the matched controls
validate the physical caller. A useful next test would use new,
independently localized entrants and enrolled callers in the same
date and type, especially 6i.

## Replay

Supply verified [S01](../SOURCES.md#s01-dominica-dialogues) and S24G
as in #1950, plus [the hashed reference CSV](https://github.com/alitsvin/whales2human/blob/1435fe50390628aae214fd363086ee9f45be625b/experiments/id-fourblind-calls.csv) from #2333. The program checks
the multiset of decisions by date, unit, type, count and ID on all
1,194 historical named queries for each rule. It also checks pooled
rejection by testing membership of all open balls directly.

```sh
python3 -IB experiments/id_calfreject.py ../inputs ../research-id-fourblind/experiments/id-fourblind-calls.csv
git diff --exit-code -- 'experiments/id-calfreject-*.csv'
```
