# Plan: can a turning recorder alone make whales share a course?

Owner @sergey-nechaev, with Claude Code. Written on 26 December 2026, 07:23 UTC, before the runs named below.

**The question.** Whales heard at the same time off Cape Hatteras [drift the same way round the recorder](../../discoveries/shared-course-hatteras.md) (T-1976, @abarsegov). A recorder that turns would do the same to all of them. That page says a turn is not excluded, because no two whales of the test were on opposite sides. Ships can tell. They give their place by radio, and [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) (T-3158, @lemonleks) has 490 recordings in which one is heard. Take the true direction of the ship out, and what still drifts is the recorder's turning plus all errors.

@lemonleks asked for this after [a comment of ours](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191), and gave the main objection: which passages one leaves out decides the number.

## What we have seen

- **Seen, so exploratory:** all of `HAT2018-381` and `BLE2019-705`, and the first season at Hatteras. These numbers are in the comment. Also the drift pooled over the recorders of a site, for BLE, HAT, JAX, CHB, SAV and WIL.
- **Not seen:** the drift at `HAT2018-501`, `HAT2019-378`, `VAC2018-510` and `VAC2019-510` one by one, anything about the two recorders of the Virginia Canyons, and any drawn score for the four later seasons. The scores of the whales in these seasons are published on the page of T-1976. We computed them again and nothing else.

## Inputs

From #3158 at `071d1fc840`, folder `experiments/whale-minutes`: `ships-heard.csv.gz` (SHA-256 `afeac54c07fe4e68…`), `ships-passed.csv.gz` (`a14f05c1e1d9232e…`), `recorders.csv` (`5c5d41b30872180a…`). From `main`, folder `experiments/adeon`: `far-first-test.csv.gz`, `far-test.csv.gz`, `far-development.csv.gz`. No sound.

## Ships

1. **Recorders:** those with a value in the column `north`.
2. **Directions:** rows of `ships-heard.csv.gz` with `agree` above 0.65, between the first and the last position of the ship. A passage needs eight. The bearing is taken around the upward direction given by `lean` and `toward`.
3. **Fit,** one for each recorder: a north, a shift of its place (expected within 300 m to the east and to the north), a clock (within 60 s) and for each ship a length by which its noise comes after its antenna (0.4 ± 0.35 of the ship's length, taken as 30 m at least, at its middle speed, taken as 2 m/s at least). Errors of 2 degrees count one, each passage counts as ten directions, and large errors count less (`soft_l1`). Passages that miss by 15 degrees or more in the middle are left out, and the fit is made once more.
4. **Windows:** the median of heard minus true over 60 s, every 30 s, with six directions or more. Whales are followed in the same way.
5. **Stretches:** 180 s from the first window on, with five windows or more. The drift is the least squares slope in degrees a minute.
6. **Usable stretches.** We compute how the slope would change if the recorder's place were wrong by 100 m to the east, by 100 m to the north, and its clock by 15 s. If the root of the sum of the three squares is below 0.2 degrees a minute, the stretch is used. This looks only at where the ship was, never at what was heard. The table of all stretches by this number is printed too.
7. A recorder gets a number if it has eight usable stretches in five passages.

## Whales

8. **Pairs and score** are those of [far.py](../adeon/far.py): two whales in one recording, 12 degrees apart or more, together for 120 s or more, with four windows each. Each drift is divided by its error and cut at ±3. The score is the sum of cos(angle between them) times both, divided by the sum of the sizes.
9. **Strangers.** In each pair one whale, by a coin, is replaced by a whale of the same table and place, but of another day, heard within 20 degrees of it (mean bearings). A random piece of it is taken, as long as the shorter of the three. If there is none, the pair is left out.
10. **The turn** is one rate for each recording, added to both bearings. It is drawn from the usable stretches of the ships at that place: `HAT2017-509`, `HAT2018-381`, `HAT2018-501`, `HAT2019-378` for Hatteras, `VAC2018-510`, `VAC2019-510` for the Virginia Canyons.
11. 2,000 tries for each season. For comparison the same without a turn, and 200 tries each with rates of 0.5, 1.0, 1.4 and 2.0 degrees a minute (standard deviation).

## Reading

For each of the four later seasons, with the whales' score S of the page:

- **"A turn alone does not make it"** if the tries reach S in fewer than 5%.
- **"The season cannot tell"** if tries without any turn already reach S in 5% or more.
- **"A turn stays possible"** otherwise.

**Expected:** the first reading at Hatteras 2018-2019 (S = +0.64), at Hatteras 2019-2020 (+0.46) and at the Virginia Canyons 2019-2020 (+0.64). At the Virginia Canyons 2018-2019 S is only +0.26, and we make no forecast. **The forecast fails** if one of the three gives "a turn stays possible".

**Would the ships show a turn?** Before anything is fitted, we add turns to the heard directions at `HAT2018-381` and `BLE2019-705`, one rate for each recording, with a standard deviation of 0.5 and of 1.4 degrees a minute, 100 times each. If turns of 1.4 leave less than 1.0 over (root mean square, in the middle of the 100), the fit swallows them, and none of the readings above is given.

## What this cannot show

- Ships and whales were heard on different days, and almost never at the same time. A recorder that turns only when whales are there, or only in a strong current, would escape.
- What the ships leave over is an upper limit. It holds errors of the ship's place, of the clock and of hearing.
- It says nothing about a current that carries all whales, the main rival on that page.
- It speaks about recorders. It is no evidence that whales listen to each other.
