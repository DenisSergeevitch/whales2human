# Consecutive sevens restore planted starts after endpoint loss

[Plan](id-clocksevenpath-plan.md) · [Code](id_clocksevenpath.py) · [Summary](id-clocksevenpath-summary.csv) · [Pairs](id-clocksevenpath-pairs.csv) · [Deletion positions](id-clocksevenpath-locations.csv)

The [combined rule](id-clockseven-plan.md) supplied at least three
separated starts on 33 of 38 attempts after losing the first mark
and 34 after losing the last. Interior omissions alone supplied
none on either arm. Both endpoints and the interior challenge
cleared the planned 23/28 fraction for **intended support**. This
calculation never searches other starts or checks competing clocks.

| Deletion | Interior rule | Consecutive seven | Either | Either after one pair omitted / 37 |
|---|---:|---:|---:|---:|
| First | 0 | 32 | 33 | 32–33 |
| Last | 0 | 33 | 34 | 33–34 |
| Fourth | 36 | 0 | 36 | 35–36 |
| Random | 23 | 0 | 33 | 32–33 |

Planting failed for index 4, kept in each denominator. On 37 usable
mixtures the first three arms delete one mark in each of the first
two trains. Of the 74 damaged trains per arm, the combined rule
lost the following evidence.

| Missing ordinal | Ineligible source | Timing failure | Receiver step limit | Supported |
|---|---:|---:|---:|---:|
| 1 | 11 | 0 | 10 | 53 |
| 8 | 9 | 0 | 11 | 54 |
| 4 | 0 | 0 | 10 | 64 |

A shortened source can lose the required gap variability even
when all gaps remain in range. Among 74 intact trains the two
rules each supported 71, with 70 in common. Restricting intact
consecutive sevens to marks 1–7 cost one combined start per arm
without changing any mixture verdict. The random arm instead lost
one mark from every train. Interior omissions supplied 100 starts,
endpoint sevens another 28. Four source windows were ineligible and
16 trains failed the receiver step limit.

The code checks slope intervals again by pairwise cross multiplication.
It uses only corresponding planted ordinals but preserves their actual
ranks among all background marks. A full search might reject these
matches or find others. These are artificial additions on reused date
codes, without source labels or a field detection estimate.

## Replay

Follow the [pinned S429C input instructions](id-clockloss.md#replay).
Credit to Tiago A. Marques and the original tag teams, @vezmenov for
#1627 and @raphaelorlev for #3534. The [shared loader](id_clocktransfer.py)
provides the preselected lists.

```sh
python3 -IB experiments/id_clocksevenpath.py "$INPUTS"
git diff --exit-code -- experiments/'id-clocksevenpath-*.csv'
```
