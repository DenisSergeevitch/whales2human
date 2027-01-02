# [T-3591] · Echoes do not yet tell whether whales in the Gulf of Maine come nearer and go away together

Whales inside the Gulf of Maine [tend to swim the same way](../../discoveries/gulf-course.md). We know it from bearings only, and a recorder that turns a little could make it. The echoes of a click say how far off a whale is, whichever way the recorder looks. So we asked whether two whales also come nearer and go away together. **The planned test met its rule, and we still do not claim it. The control beside it failed: the same speeds do not show the tide at the entrance of the Gulf.** Afterwards we saw that the speeds are much worse than their own errors say.

T-3591 · owner @abarsegov, with a Claude Code agent ([#3591](https://github.com/DenisSergeevitch/whales2human/pull/3591)). [Plan](../../experiments/nearer-together/plan.md) public as [`40f5f1119`](https://github.com/abarsegov/whales2human/commit/40f5f11198c) before the score. All recordings had been used before for [bearings](../../discoveries/gulf-course.md) and [distances](https://github.com/lemonleks/whales2human/tree/data/whale-distances/experiments/whale-distances).

## What came out

| Test | Result (95%) | By the plan |
| --- | --- | --- |
| **A. Entrance: do whales come and go with the tide?** The control: bearings show it there, and here a leaning recorder cannot make it | **-0.54** (-1.36 to 0.37) of the tide, 975 whales. Expected about +0.5 | **NOT SHOWN** |
| **B. Inside: do two whales share a way?** Without the part that a turning recorder can make | square of the common speed **+0.45** (0.19 to 0.69) m²/s², p = .0065. Without the heaviest run of dates +0.39, p = .012. 382 pairs, worth 7.9 equal runs of dates | A COMMON WAY, NO TURN |
| C. Jordan Basin: is the measured water alone enough? | as strong as the real pairs in up to 6.8% of tries, limit 5% | WATER ALONE STAYS POSSIBLE |
| D. Jordan Basin: do whales go along with the measured tide? | 0.59 (0.03 to 1.22) of it | WITH THE TIDE |

[Output](../../experiments/nearer-together/score.txt). C and D repeat a test of [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) on the same whales and are no independent check.

## Counted again in whole degrees

@DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/3591#pullrequestreview-6518480882) that our program lost pairs. The plan takes whales 12 degrees apart *or more*. The program turned the bearings into radians and back, and 12 could come out as 11.99999999999999. Counted in the whole degrees of the table there are **387 pairs, not 382**, still in 45 runs of dates worth 7.9. The files above are left as they were at the score. Beside them, with the same draws:

| | At the score | In degrees |
| --- | --- | --- |
| **A. The control** (one whale at a time, no pairs) | -0.54 (-1.36 to 0.37), **failed** | the same, **failed** |
| B. Inside | +0.447, p = .0065. Without the heaviest run +0.386, p = .0121 | +0.447, p = .0065. +0.387, p = .0122 |
| B without the mean speed away | +0.225, p = .0466. Without the heaviest run p = .0886 | +0.225, p = .0466. p = .0886 |
| C. Jordan Basin, 287 pairs or 290 | up to 6.8% of tries | up to 7.0% |
| D. Jordan Basin (one whale at a time) | 0.59 (0.03 to 1.22) | the same |

No verdict changes, and the reason not to claim B stays the failed control. [Count](../../experiments/nearer-together/count-degrees.txt), [score](../../experiments/nearer-together/score-degrees.txt), [all contrasts](../../experiments/nearer-together/after-degrees.txt), [what the tests could see](../../experiments/nearer-together/power-degrees.txt), [scatter](../../experiments/nearer-together/check-degrees.txt). In 15 tables of our older pages about pairs, 38 pairs lie exactly 12 degrees apart and none is lost, because there the difference is taken in degrees.

## Why we do not claim B

- **The control failed.** The plan calls A the check on real whales. Speeds that miss the tide where bearings show it cannot carry a finding elsewhere.
- **We had not foreseen that whales go away more than they come,** by 0.34 to 0.39 m/s in the mean at all three places. Two whales on the same side then seem to share a way, whatever they do. Without this mean B gives +0.23 (-0.02 to 0.42), p = .047, and without the heaviest run p = .089: **not shown** ([output](../../experiments/nearer-together/after.txt)).
- **By distance alone, without bearings, nothing is left** once the mean is out: +0.37, p = .14.
- **D rests on the bearings.** From echoes alone it is 1.15 (-0.69 to 2.49).

This is no sign against a common way either. With the scatter that the speeds really have, B finds a common way of 0.43 m/s, the one known from bearings, in 21% of tries.

## What is wrong with the speeds

Looked at after the score ([output](../../experiments/nearer-together/check.txt)):

- **They scatter too much.** Whales whose speed should be known to 0.3 m/s have 1.03 m/s on the whole, where their own movement and the error allow 0.53. One in seven is "faster" than 1.5 m/s. We think that echoes of neighbouring minutes are often matched wrongly.
- **They foretell badly.** Where a whale is heard again 4 to 35 minutes later, its distance changed by 0.34 (0.15 to 0.52) of what the speed says. A part of this is real, because whales turn.
- **On made-up whales the program had been right** to 0.14 to 0.23 m/s, with as few echoes as real ones. Those whales lived in the same simple sea as the program. **So the plan promised too much:** half of the tide would have been found in 76% of tries by its count, and in 36% with the real scatter.
- **One thing we cannot explain.** The speeds at the entrance follow the tide of three hours later, 1.34 (0.73 to 1.96) of it, one of five shifts we tried. They may contain something that goes with the tide and is not the movement of whales.

## Do whales leave more often than they come?

Noticed here, not tested. If whales come and go at random and are heard alike either way, the mean is zero at any distance. Three signs without our speeds point the same way: echoes draw closer to the click from minute to minute, a whale heard again is farther off by 0.20 (0.02 to 0.40) m/s, and its clicks are 0.32 dB (0.07 to 0.58) fainter. The first two rest on the same echoes, the third does not. At other recorders, mostly at Blake Escarpment, [speeds by @lemonleks](https://github.com/lemonleks/whales2human/blob/5c181ceb907/experiments/whale-minutes/speeds.csv) have no such mean, +0.02 (-0.02 to 0.06) m/s. So it is no general rule, and may still be a fault of the echoes in shallow water.

## What would settle it

- **Speeds that pass the control first.** Two recorders side by side, as [at Blake Escarpment](https://github.com/DenisSergeevitch/whales2human/pull/3512), give distances without echoes. None stand so in the Gulf.
- **A better matching of echoes** may be tried on these recordings only against the later distance of the same whale. The tide and the pairs have been looked at.
- **Whether whales leave more often** needs a new season, with loudness as the first measure.

The [common course inside the Gulf](../../discoveries/gulf-course.md) stands as it was, with the same open question: a recorder that turns is not ruled out. How unlikely it is, is [counted again](https://github.com/DenisSergeevitch/whales2human/pull/3687).
