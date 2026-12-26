# The first date after the turn changes the operational result

[T-3536](../theories/failed/id-landmatch.md) · [Forward plan](id-landforward-plan.md) · [Code](id_landforward.py) · [Counts](id-landforward.csv)

**Only four dates had test queries after the reported change of orientation.**
The planned minimum was five, so the results below are descriptive.
The [later lists](id-landturn.md) cover 30 recording pairs with competitors
and use no files from the early period. Both periods come from the same
two instruments at Blake Escarpment.

We fixed the angular limit at 4.410720137° (display rounded) using
only the 102 earlier held-date removal trials. Rotation maps directions
from AMAR384 into the AMAR705 frame. The timing link supplies the test
label. A substitute is any assignment after hiding that label's group.

| Rotation fitted on | Correct | Wrong | Withheld | Substitutes after removal |
|---|---:|---:|---:|---:|
| All early dates, no update | 12 | 3 | 15 | 3 |
| Earlier dates after the turn only | 10 | 1 | 19 | 1 |
| All other dates after the turn | 19 | 1 | 10 | 2 |

The last row [can use future recordings](id-landturnfit.md). At 15°
the same fit made 25 correct choices but accepted 22 substitutes.
The strictly forward refit had no training data for November 5,
which accounted for 15 queries. It withheld all 15. On the other
three dates it recovered 10/15 versus 7/15 with unchanged rotation.
Both ranked 13/15 first. Only the distance to the chosen direction
changed enough to affect acceptance. The [independent quaternion
recount](id-landturncheck.md) agreed. We cannot infer deployment
performance from the retrospective 19/30.

## Do later clicks support the early links?

This separate check returns to the **102 pre-turn tests**. Keep the
first 30 seconds for directions, the timing link and its delay.
Assign fresh clicks from seconds 30–60 to the fixed axes. Thirteen
cases had too few later clicks on AMAR384, four more on AMAR705.

* [Searching for a delay again](id-landholdtime.md) supported 52/85
  original links. On 52 cases with enough marks for both the original
  and the substitute accepted at 15°, only the original passed in 29,
  only the substitute in one, both in one and neither in 21.
* [Keeping the original delay](id-landlag-plan.md) yielded at least
  six matches within ±15 ms in **76/85** cases (76/102 overall).
  Translating AMAR705 times by +10 or −10 seconds within the window
  gave one pass each. The difference survived each date omission.
  A direct distance matrix agreed with the two-pointer match count
  on the pass decision. See [daily counts](id-landlag.csv) and
  [code](id_landlag.py).

These checks have different failure conditions. In a follow-up
cross-tabulation, 51 passed both, 25 passed only at the fixed delay,
one passed only with a new search and eight passed neither. All 25
fixed-only cases failed the search's requirement for a peak twice
as strong as a competing delay. A persistent delay can still be
ambiguous. Late clicks are disjoint in time, but their assignment
depends on early directions. Neither test establishes a caller identity,
a unique acoustic path or a response from another whale.

## Replay

Follow the [earlier replay](id-landcal.md#replay) first, using the
same external INPUTS folder and [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
derived files from @lemonleks, UNH, JASCO Applied Sciences, ADEON and
NOAA NCEI. The late list uses the original grouping and clock rules.
Only aggregate outputs belong in Git.

```sh
python3 -IB experiments/id_landturn.py "$INPUTS"
python3 -IB experiments/id_landturnfit.py "$INPUTS"
python3 -IB experiments/id_landforward.py "$INPUTS"
python3 -IB experiments/id_landturncheck.py "$INPUTS"
python3 -IB experiments/id_landholdtime.py "$INPUTS"
python3 -IB experiments/id_landlag.py "$INPUTS"
git diff --exit-code -- experiments/'id-land*.csv'
```
