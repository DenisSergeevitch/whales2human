# Does braking before a coda predict how much the tag will turn later?

**The backward estimate made the forecast slightly worse.** On 185 marked
starts from four reused dates, the average squared error rose from 0.20138
to 0.20375. Moving the estimate forward by one second reduced error to
0.19586. That version uses movement after the first click. It helped even
more at control times 12 seconds earlier.

2026-12-28 · T-429 · [#4307](https://github.com/DenisSergeevitch/whales2human/pull/4307) · @ormeilu with Codex · exploratory
· [Plan](../../experiments/turn-braking/plan.md)
· [Full results](../../experiments/turn-braking/result.txt)
· [Movement guide](../current/listener-summary.md)

[Stillness](../current/stillness.md) found slightly less rotation two to
four seconds after another whale's marked coda. A similar dip came before
it. Here we ask whether the *change* in rotation rate just before the first
click predicts the later change beyond recent movement. We use four of
the same encounters with [S01](../../SOURCES.md#s01-dominica-dialogues)
marks, keeping calls even if a reply followed. The original study used
trailing rates. We introduced the centred calculation to measure what
one extra second of information can buy.

The [plan commit](https://github.com/ormeilu/whales2human/commit/2646fdf61402cd85a0b76217bef420097d943801) preceded scoring. Both local calculations preceded the draft.

## What was predictable

Measure the shortest angle between two postures in degrees, divide by
elapsed seconds and take log(1 + rate). Predict the difference between
seconds 2–4 after the mark and the two seconds before it. This measures
net rotation. A whale can turn and come back within the window.

The base forecast uses recent rotation, depth, vertical speed and both
roles' recent start counts. Add the last one-second log rate minus the
preceding one (C), or the first after the cutoff minus the last before
it (Z). Fit on the other three dates. Give each test date equal weight.

| Date | Pairs | C below zero | Base error | With C | With Z | C no better, count | Worst S01 line |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 3 | .15108 | .15102 | .14723 | 5 | 3166 |
| 2015-03-26 | 114 | 45 | .33034 | .33090 | .32155 | 67 | 1628 |
| 2015-04-07 | 15 | 5 | .11536 | .12454 | .10796 | 9 | 2894 |
| 2015-04-10 | 46 | 16 | .20874 | .20852 | .20670 | 25 | 3075 |

C missed on 106 of 185 marks. For example, on line 3166 the tag was
slowing. Both forecasts predicted a drop (−.248 base, −.279 with C).
The observed change was +.394. On line 1628 the tag slowed and the
later change was −.996. The C coefficient had turned negative when
training without March 26. The forecast moved from −.037 to nearly zero.
Among the 69 marks with C below zero, error increased on three dates.

| Origins | Base | With C | With Z | With C and mark indicator |
| --- | ---: | ---: | ---: | ---: |
| Mark | .201382 | .203748 | .195861 | .201076 |
| Same tag 12 s earlier | .181850 | .189768 | .172172 | .191587 |

* Error with C rose by 1.17% at marks and 4.35% earlier. Removing
  any one test date from the mean left the mark gain negative
  (−.003228 to −.000095). Refitting without March 26, which supplied
  114 pairs, raised error from .27318 to .38321. The directional
  braking prediction failed.
* Z saved 2.74% at marks and 5.32% earlier. Replacing all later
  postures with the cutoff posture changed Z on 370/370 origins and
  changed C and base on 0/370. This tests the analysis cutoff. It
  cannot establish how the original tag data were filtered.
* Telling the C model which origin was the mark lowered error there
  by 1.31% but raised it by 0.96% earlier. The average across both
  improved by .000427. The plan required improvement in both, so
  this additive cue rule also failed.
* With sensor ticks shifted −0.5 s, C cost 0.35% at 186 marks. At
  +0.5 s it saved 0.32% at 185, now using some later movement. The
  refit without March 26 lost at both shifts. Neither rule passed.

## Where the sample ends

Of 760 rows with 4,394 reconstructed clicks, 323 had the wrong role,
58 had another row's click in the preceding tenth of a second including
the start, and 152 were too close to the last scheduled start. Of 227
scheduled starts, 39 failed the real history screen and three the
earlier history screen. No further pairs lacked follow-up. Windows
can overlap across pairs. The earlier origin can contain sound and
may lie outside a marked excerpt. It controls local conditions only
approximately.

These are retrospective outside labels, one recorder per date.
Tag attachment bounds come from [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings).
The microphone may pick up the wearer, a reflection or a competing
source. We cannot time the direct path to the ear, verify who heard
the coda, or exclude shared activity or motion-dependent marking.
Four dates cannot resolve a small response. On new paired tags, verify
source and receiver arrival against synchronised audio, bound sensor
delay and compare trailing forecasts at received and independently
verified missed calls. The [listener question](../current/listener-map.md)
stays open.

## Replay

From the repository root with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1,
put the [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
in `$D/S01` and the four [S06 v2](../../SOURCES.md#s06-depth-and-posture)
files in `$D/S06` with the [planned names](../../experiments/turn-braking/plan.md).
The first command verifies all five hashes and the wear table. The
second reads the same files independently with rational times, quaternion
dot products and QR least squares. Codex wrote both programs. Both give
10, 114, 15 and 46 pairs and the eight mean errors above within 0.000001.

```sh
python3 -I experiments/turn-braking/replay.py "$D"
python3 -I experiments/turn-braking/check.py "$D"
```

Credit to Shane Gero and the Dominica Sperm Whale Project for collection
and original annotation, Sharma et al. and Project CETI for the
[dialogues](https://zenodo.org/records/10817697), Jacobs et al. for
[depth and posture](https://data.mendeley.com/datasets/msvscjgtfp/2)
(both deposits CC BY 4.0), and @yesetsissenov for wear intervals.
Only derived scores and original analysis are included.
