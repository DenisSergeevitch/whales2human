# Does stretching the middle of a call predict a matching turn?

**Retire this forecast.** On three previously studied Dominica dates,
adding rhythm to both whales' movement histories increased the average
error in the second whale's five-second heading change by 0.051°.
The one opening with extra support for the caller assignment also lost.

@Oyshoboy with Codex. Exploratory search 10 of 10. Codex chose and
locked the rule in [the plan](../../experiments/steering/plan.md)
(c54a71d8), scored it once without changing settings, then replayed and
checked the calculations. This reuses [T-90](alignment.md) encounters.
Unlike joint alignment or [turn magnitude](recipient-turn.md), a turn
in the same direction as A can increase the gap between their headings.
Related tests include [reversal](https://github.com/DenisSergeevitch/whales2human/pull/103),
[paired acceleration](https://github.com/DenisSergeevitch/whales2human/pull/341)
and [between-tag duration](https://github.com/DenisSergeevitch/whales2human/pull/212).

## Forecast at the fifth mark on B's tag

Divide the excess of the two middle gaps over the two outer gaps by
their total duration on B. Multiply by A's previous five-second signed
turn capped at ±20°, ending two seconds before A's fifth mark. Add
that adjustment to the median future turn at five similar earlier
moments on the same pair. Positive stretch (14/39) shifts the prediction
toward A's turn direction. B's prior turn can already point that way.

The [scorer](../../experiments/steering/score.py) matches the two most
recent five-second turns, depth, depth change, pitch and recent marked
activity on each tag at the scales in the plan. Each comparison ends
at least five seconds before the prediction. No date trains another.
Use signed changes in azimuth of trailing one-second mean body axes
at 10 Hz, with circular absolute error in degrees. These are time
holdouts within familiar deployments. No fresh confirmation set exists
here. Six spent later S01 dates stayed outside this analysis.

| Date | Windows | Zero turn | Repeat B | History | With rhythm | Saved | Saved 15 s early |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 13 | 6.458 | 8.841 | 6.778 | 6.801 | −0.023 | −0.029 |
| 2015-03-19 | 1 | 1.798 | 19.071 | 1.510 | 1.684 | −0.174 | +1.355 |
| 2015-03-31 | 25 | 6.930 | 8.458 | 7.085 | 7.042 | +0.043 | +0.027 |
| Equal dates | 39 | 5.062 | 12.123 | 5.124 | 5.176 | −0.051 | +0.451 |

The adjustment helped 22 times and hurt 17. It missed the 0.5° target
and lost to zero. Dropping dates in order gave −0.065°, +0.010° and
−0.099° savings. Using the same stretch with both motion anchors 15 s
earlier gave a larger gain, almost entirely from the single March 19
window. This retrospective control cannot establish a response. When
prior turns had the same sign (25), savings were −0.080°. Otherwise
(14, two dates) they were +0.083°. These tiny subsets share encounters.
Three uneven date groups offer no defensible significance test at .005
for the ten searches. Deletion sensitivity is descriptive.

## Who made the sound?

[Sharma et al. and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues)
supply 3,030 annotated series, 17,053 clicks over seven development dates.
Using [T-90 linkage](../../experiments/alignment.py), 2,686 openings
have four gaps ≥15 ms spanning ≤2 s. Match all four gaps within 2 ms
across tags on the same day at a unique dominant rounded offset with
at least five links. There were 273 links versus two across neighboring
±1 to 10 s bins. Remove 45 both-focal, 114 neither-focal and 17 competing
marks through click five within 2 ms. No repeated link survived.
Require A focal and B nonfocal with agreement on both views in
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
Of 97 candidates two lacked that match, 20 overlapped accepted
windows and 36 exceeded 60° absolute current pitch on at least one
tag. None failed 222 s history or 6 s follow-up with T-90 release buffers.

Of 39, two lacked adequate pulse data and 36 had indistinct wearer
references. Only S01 rows 1350/1501 passed T-90's pulse support screen.
A had turned +1.33°, B +17.27°. With stretch +0.132 the forecast shifted
from −0.288° to −0.114° while B turned −1.798°. The additional screen
uses full-deployment pulse references and shared annotations. It offers
limited corroboration. Role agreement and offset selection are retrospective
eligibility checks. Marked activity can miss calls. Matching intervals
cannot rule out echoes or third sources. Local arrivals avoid assuming
simultaneous clocks, but A's two-second lag is a precaution without a
measured propagation bound. Hearing, intent and cause remain unknown.

[Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture) supply
pressure, pitch and heading for 119a/b, 078a/c and 090a/b. Tag slip,
steep earlier or future posture and shared travel remain alternatives.
Test next on synchronized new pairs with direct-path timing, independently
located callers and calibrated heading through steep turns.

## Replay from the repository root

Python 3.12.8, NumPy 2.0.1, SciPy 1.18.0 and curl. The downloader verifies
S01 and S19A against [pinned tables](../../experiments/lead-runs/inputs.tsv)
and S06 against [sensor hashes](../../experiments/inputs.sha256) using
ZIP ranges. S06 is CC BY 4.0. S01 and S19A lack clear standalone dataset
licenses. No recordings or annotation rows included.

```sh
d=$(mktemp -d)
python3 -I experiments/steering/fetch.py "$d"
python3 -I experiments/steering/score.py "$d" > "$d/results"
cat "$d/results"
python3 -I experiments/steering/check.py "$d" "$d/results"
```

The scorer prints every row including misses. A second run from a clean
copy of verified inputs agreed byte for byte. The [check](../../experiments/steering/check.py)
reads each selected source row, sums horizontal components directly
and checks turns, cue and errors to 0.000001°, retaining the scorer's
selection and history estimate. Expected output is
`39 verified, mean saving -0.051323`. This checks arithmetic only.
