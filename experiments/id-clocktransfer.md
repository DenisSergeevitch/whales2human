# Transferring the capped clock search to held-out date codes

[Plan](id-clocktransfer-plan.md) · [Frozen method](id-clockflex.md) · [Code](id_clocktransfer.py) · [Full scan](id-clocktransfer.csv) · [Contrasts](id_clockcontrast.py)

We froze the repair after development on eight date codes and changed the lists. We used the first eligible tag per nominal day, excluded the development and reference dates and their neighbors, skipped adjacent days, sorted by a hash of the tag code and paired neighbors without replacement. [Independent selection](id-clockdates.md) and [baseline reconstruction](id-clockbaseout.md) yielded the same ordered 80 tags. The experiment asks whether we can align two click lists after recording. A tag names a recorder, not necessarily the source of a sound.

## What was held out?

The dates are tag-name proxies. These lists were held out of this algorithm comparison, not every prior archive analysis. There were 119 qualifying tags from 92 nominal dates. Spacing left 81 tags and one went unused. None of the 150 complete timestamp sets were identical. But [#2964](buzz-marks/README.md#the-click-lists-of-s429c) flagged sw19_243a. Pair 27 uses it and pair 37 uses sw19_241a. They share 60,399 exact elapsed-time values, 44.66% of the smaller set. The earlier 91% used a 2 ms allowance. We report the fixed roster for audit, omit the suspect list and then omit both sides without re-pairing. The other time fault sw15_078c did not enter. We make no assumption that the remaining recordings represent independent animals.

For each pair we copied four eight-click trains at a known lag into an active background. The joint challenge removed click four in each of the first two copies and added 0.5 ms per second of elapsed source time within every train. The endpoint challenge instead removed click one. The blank was unchanged. A second negative retained only the first two intact copies. Both searches require three separated minutes and a positive must also locate the offset to within two seconds. The cap allows three receiver index steps per source gap and six across a missing interior click, with one fitted slope per train bounded by ±1 ms/s. No parameter was refitted across lists.

## Results

**After removing both pairs affected by the known overlap, the capped search recovered 35 of 38 joint challenges. The baseline recovered none.** Neither method recovered any endpoint challenge. These are artificial offsets on held-out lists from the same archive.

| Sample | Original cap / baseline | Joint cap / baseline | Endpoint cap / baseline | Blank triggers | Two-train triggers |
|---|---:|---:|---:|---:|---:|
| 40 attempts as scheduled | 36 / 32 | 36 / 0 | 0 / 0 | 0 of 40 | 0 of 39 |
| 39 without pair 27 | 35 / 31 | 35 / 0 | 0 / 0 | 0 of 39 | 0 of 38 |
| 38 without pairs 27 and 37 | 35 / 31 | 35 / 0 | 0 / 0 | 0 of 38 | 0 of 37 |

Pair 4 could not accommodate four insertions after 40 trials. It counts as a miss for every positive. Its blank was tested. No positive triggered at a wrong offset. The capped search gained four original and 35 joint hits without a loss on the 38 attempts. Dropping each remaining date and hence its entire pair gave 34–35 joint recoveries per 37 attempts. On the full roster the range was 35–36 per 39. The capped method passed the planned 23/28 fraction on the two primary positives. The endpoint diagnostic failed completely.

* [Direct checks on the inserted marks](id-clockwins.md) agreed with every original and joint decision. Pairs 0, 20 and 37 lacked enough support under the receiver step limit. Timing alone allowed every inserted train. Pair 30 had 13 candidate starts on its blank but reached only two separated minutes.
* [Local endpoint enumeration](id-clockendpoint.md) found no receiving mark within 2 ms of any of the 78 deleted first marks. Shifting the start one index later did not supply a match. The detector requires both endpoints of a source eight, so a missing first mark causes a different failure from a missing interior mark.

The imposed slope and omission pattern were known when designing the method. These results test transfer of that specific repair across backgrounds. Zero negative triggers here cannot guarantee a low false assignment rate in real overlapping scenes. No clock or identity in the archive was changed.

## Replay

Follow [the input and environment instructions](id-clockloss.md#replay) for S429C clall.txt from Tiago A. Marques and the original tag teams, @vezmenov's parent file and @raphaelorlev's pinned search.py. Keep inputs external. Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and a C++17 compiler as in the [previous replay](id-clockflex.md#checks-and-replay).

```sh
python3 -IB experiments/id_clockdates.py "$INPUTS"
python3 -IB experiments/id_clockbaseout.py "$INPUTS"
python3 -IB experiments/id_clocktransfer.py "$INPUTS"
python3 -IB experiments/id_clockwins.py "$INPUTS"
python3 -IB experiments/id_clockendpoint.py "$INPUTS"
python3 -IB experiments/id_clockcontrast.py
git diff --exit-code -- 'experiments/id-clock*.csv'
```

Expect unchanged tables and no additional or competing evidence messages. The ordered tag digest should match the baseline output. The contrast script counts any blank or two-train trigger as a failure.

## Endpoint follow-up

[Adding seven consecutive clicks](id-clockseven.md) rescued missing endpoints on fresh insertions, but two rival mixtures still returned a unique answer.
