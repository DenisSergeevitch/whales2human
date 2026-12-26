# A held-day rotation ranks 88 of 102 links first but accepts 72 substitutes

**The 15° rejection rule fails.** On eight UTC dates the nearest rotated
direction agreed with the mutual timing link 88 times, against 26.48
expected under uniform choice. Giving each date equal weight yields
85.96% versus 30.30%. Every date beats its uniform expectation.
All 102 intact lists produced an assignment, including 14 disagreements.
After hiding the linked group, 72 lists still yielded an assignment
(70.59%, above the [planned](id-landbeam-plan.md) 10% limit).
These include all 14 original disagreements and 58 of 88 original hits.

The [separate lists](id_landroster.py) cover 383 mutual timing links
in 114 recording pairs before the November 5 turn. Unlike the
[earlier paired catalogue](id-landmatch-plan.md), each test includes
all 705 groups in that window. Unlike [#3139](id-bandnull-approach.md),
one timing link suffices and there is no separation filter.
The first eligible window and group per pair give 548 candidates across
102 tests, with 102 distinct files on each side. No file purge beyond
the held date was necessary. All fits had adequate rank and no choices
tied. The rotation alone ranks the directions.

[Daily and omission counts](id-landbeam-summary.csv) show 2–35 tests
per date. Omitting each date from the fixed predictions leaves
83.96–89.67% equal-day first choices versus 27.49–31.61% expected.
Each omission still accepts at least two thirds of substitutes pooled.
The CSV column `n` sums candidate counts and `held` counts abstentions.

Both devices can hear the same pulses or reflections. Timing selects
the test cases, and directions already shape the groups. An alternative
could represent the same animal. Removing a timing link simulates
absence from the list without establishing physical absence. These
recordings share one deployment context and the folds reuse training
files. Neither individual identity nor a field false-positive rate
follows from this comparison.

## Replay

Follow the [four input instructions](id-bandnull-approach.md#reproduction)
and use the [roster builder](id_landroster.py) before [scoring](id_landbeam.py).
The scorer checks the local JSON digest. Keep that file outside Git.

```sh
python3 -IB experiments/id_landroster.py /path/to/inputs
python3 -IB experiments/id_landbeam.py /path/to/inputs/roster.json
git diff --exit-code -- experiments/id-landbeam-summary.csv
```

Credit to UNH, JASCO Applied Sciences, the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), @abarsegov for directional
grouping, @lemonleks for #2986, @alitsvin for #1600 clock alignment
and @eugeneasib for #3063 matching rules.
