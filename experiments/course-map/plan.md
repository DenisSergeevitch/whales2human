# Plan: does a whale turn after its companion's sounds? Nine sounds and three kinds of turning at once

Written on 2026-12-22 before the map was scored on the true timing of any pair. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Our first map ([T-1667](https://github.com/DenisSergeevitch/whales2human/pull/1667)) asked what one whale's sounds say about another's dive: departure, turn upwards, depth. It left out the course. Earlier tests of turning used single sounds and 20 seconds (T-369, T-527, T-1255). Companions do change course together (`research/course-minutes`), so a sound that goes before a turn is worth one look with all sounds at once.

**Data.** Thirteen tags on six Dominica dates: body direction and depth (S06, CC BY 4.0), click lists (S429C) and codas (S19A), both link only: only totals are printed. All dates have been used before, also by us. The compasses of 119b and 133b are broken (#1613): these two are callers only. 11 listeners, 35,504 moments ten seconds apart.

**Sounds of the caller** are the nine of T-1667, unchanged, from the same `data.py`.

**Turns of the listener**

1. angle between its mean course of the last minute and of the next one,
2. the same for the next three minutes,
3. how much nearer its next three minutes come to the course the caller had in the last minute.

**Rivals built in.** The listener's own forecast holds its turns of the last minutes, steadiness, depth, vertical speed and its own six click cues, fitted without the scored date. Taken out as well: what the caller itself does (depth, speed, at the surface, just gone under, deep, its own turn), the mean of each listener, and for the third turn the present angle between the two. Seconds within 330 s after clicks listed on both tags are dropped, as the caller is uncertain there.

**Score.** Degrees after the sound less without, 27 cells. Error from 999 seas in which each caller's record is moved 10 to 40 minutes.

**One verdict:** p of the largest |z| of the 27. At or below .03: "something is heard". Otherwise "nothing shown". At .05 the map was wrong in 7.8% of 999 fresh slid seas, at .03 in 4.5%.

**Bounds, whatever the verdict:** "10 degrees either way excluded" if the 95% interval of a cell lies inside.

**Sensitivity, slid records only** ([output](output.txt)). A turn larger by 10 degrees after the sound is found by its cell in 76 to 100% of seas. The mean turn is 30 degrees in a minute.

**Control, already run:** each whale's own sounds against its own turns. A pause in its clicks goes before a turn larger by 7.8 degrees, silence after clicking before a smaller one (largest |z| 7.8, needed 3.0). So the method sees the link between sound and turning where there is one.

**Afterwards.** Without each date (`--extra`), a second program. Any cell above the limit would have to survive both. Shared prey can make a cell positive.

**Seen before writing this.** All numbers above, T-1667, and that common turns do not follow codas (`research/coda-turn`, ten minutes, p .89). A first `--plan` run without the control. No sound of one whale against the course of another over a minute.
