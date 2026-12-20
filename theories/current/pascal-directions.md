# Can a change on one sonar path predict the next arrival direction on another?

[T02](shared-rhythm.md) · @vezmenov · [PR #285](https://github.com/DenisSergeevitch/whales2human/pull/285)
· [Plan and revisions](../../experiments/pascal-directions-plan.md)
· [Replay](../../experiments/README.md#pascal-directions)

**Inconclusive.** Only three of 18 reserved dates supplied a pair.
We required four. Across those three dates a small adjustment using
the other path raised average error from **7.163 to 7.268 µs**.
Even ideal outcomes on the six missing returns could not have saved
the required 2 µs. A separate clock check placed 405/415 later
sperm whale markers near first-channel peaks, up from 88. Yet only
one date had markers for both sides of any scored pair.

## What changes at the receiver?

A deep click reaches two vertically separated hydrophones at
different times. The delay changes as a whale moves, the sound
path changes or the instruments tilt. Two animals following prey
could move together. A shared receiver can move relative to both
even when each animal follows its own course.

Use Keating, Barlow, Griffiths and Moore's 2016 survey and NOAA
[S285P](../../SOURCES.md#s285p-pascal-recordings). Following the
[California Current test in #279](https://github.com/DenisSergeevitch/whales2human/pull/279),
use Rankin et al. [S285A](../../SOURCES.md#s285a-adrift-markers)
for file selection. These are separate deployments, before the
2018 survey in that PR. The field report describes file-level
review, incomplete species verification and multiple paths.
The timings below are acoustic tracks. Distinct whales, direct
arrivals and a change of heading are not established.

The listing gave 53,827 FLAC objects on 20 stations. Of 121,237
PASCAL Pm rows, the nominal two-minute filename windows contained
70,187 marker occurrences in 904 files. Those counts can include
overlapping file windows. Select one active file per date by
first-minute marker count as in the [plan](../../experiments/pascal-directions-plan.md).
Exclude every pilot date and station from the 18 reserved files
used for testing. No replacement for quiet or incompatible files.

## The forecast

B's click arrives first. Once an eligible A click arrives 50–300 ms
later, wait 20 ms, then predict the lag of B's first detected return
within 1.5 s of its last click. This lag is channel two minus channel
one. The score is mean absolute error in microseconds, equally
weighted by date. This is a forecast at the recorder. Propagation
over unknown distances could reverse the order at a whale.

Detect peaks using a previous quarter-second noise estimate and
match one millisecond of filtered pressure across channels. The
10 m spacing motivates a limit near 6.9 ms. Require agreement in
both halves, reject alternative matches, suppress later subpulses
and extend only a unique history within 16 samples at 96 kHz.
A 20 ms processing buffer covers the filter lookahead, peak search
and lag comparison. Start with four regular arrivals on each path.
Reject a shared mark, less than 60 samples of separation in lag, or three
matches under one time displacement. See the [frozen
code](../../experiments/pascal_directions.py) for exact tests.
All rules use the same return gate around B's last lag. This gate
could favor Last and miss a real abrupt turn.

Add a quarter of A's latest lag change to B's last lag. Compare
with no change (Last), the opposite sign, a quarter of B's own
change, the median of B's last three changes and the median of
those three plus A's preceding two (Shared). The fourth, more
recent A click is excluded from that shared adjustment.

| September 2016 | Station | Scored | Last | A update | Opposite | B update | B trend | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9, pilot | 18 | 235 | 8.538 | 9.534 | 9.188 | 7.779 | 5.758 | 6.011 |
| 4 | 21 | 25 | 2.325 | 1.932 | 2.834 | 1.905 | 2.017 | 1.904 |
| 5 | 21 | 30 | 12.657 | 13.145 | 13.670 | 13.378 | 14.711 | 12.772 |
| 23 | 22 | 127 | 6.506 | 6.729 | 6.489 | 6.435 | 5.657 | 5.723 |
| Reserved mean | | 182 | 7.163 | 7.268 | 7.664 | 7.240 | 7.462 | 6.800 |

A saved .393 µs on September 4 but even there B's small update and
Shared did better. In the September 23 file case 68 has B at
97.794990 s, A at 98.057396 and the return at 98.503458.
The update cut error from 8.961 to 4.716 µs. In case 80, B
100.660094, A 100.812375, return 101.399417, it increased error
from 7.848 to 11.111 µs.

## Denominators and stress tests

- The [first pilot](https://github.com/vezmenov/whales2human/blob/f8b2ab7be5d76b8b09e0d27f0c91751895337619/experiments/pascal_directions.py)
  left old tracks alive at competing links. With 1,906 ambiguous
  links on station 18, only 32 returns scored, 8.174 → 8.689 µs.
  Ending both histories at each collision gave 191 ambiguous links
  there. Of 399 pilot anchors, 138 lacked a cue, 11 returned too
  early, eight lacked a return, six had competing links and one
  changed polarity. Stations 20 and 27 supplied no regular histories.
- In the reserved set, 41,033 initial peaks, 13,372 matched pulses,
  3,251 suppressed subpulses, 10,121 retained, 436 ties reset,
  1,022 regular histories and 565 eligible B anchors. Of these
  377 lacked a cue, six lacked a return and 182 scored. The latter
  overlap in time. Six files reached an anchor, three scored.
  Missing detections say nothing about silence.
- By the triangle inequality the largest absolute improvement
  per missing return is a quarter of 16 samples, 41⅔ µs. Assign
  ±41⅔ to each missing case, four on September 5 and two on
  September 23. Reweight within dates using 25, 34 and 129
  opportunities. Savings lie between −1.935 and +1.765 µs even
  without imposing any further lag restriction on the unknown
  outcomes. This bounds only these six cases.
- Delete one scored date and the saving ranges from −.355
  to +.085 µs. Omit station 21 or 22 and the savings are −.222
  and −.047. Random within-file nonzero rotations of A changes
  averaged 7.213 µs error, lower-tail fraction .601 including
  the observed alignment. Dates on one drift need not be independent.
- In 81 stronger cases (20, 4 and 57), all signs consistent,
  absolute correlation ≥.85 throughout and a close arrival pair,
  3.638 → 3.582 µs. B trend gave 3.327 and shifts 3.515, tail
  .741. Rechecking all 506 distinct pulses with a separate 6–24 kHz
  native-rate search recovered 494 within 25 µs. Requiring all nine
  pulses to agree left 168 forecasts, 7.075 → 7.012 µs.
- Shifting one channel by 9,611 samples retained 2,798 matches,
  one regular history and zero test pairs. Two planted trains gave
  36 scored pairs. One train and a slightly varying delayed copy
  gave none. The copy control cannot exclude other forms of
  multipath. Two independent trains with common oscillating delays
  gave seven cases, 34.207 → 23.931 µs, versus 17.127 for trend.
  The shared motion alone can make the A update look useful.

## Where the archive times land

A follow-up diagnostic on the three scoring files only. Fit a
constant shift to Pm times at seconds 1–59 using first-channel
energy peaks within 3 ms, then apply at seconds 61–117. Upper
bounds excluded. Use a ±500 ms search in .5 ms steps. The shift
absorbs file clock, channel, propagation and detector conventions.
It is specific to this detector and file.

| September | Add to Pm | Fit matches | Later literal | Later adjusted | Best of four later decoys | B matched | A and B | All nine |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 7.5 ms | 83/83 | 13/82 | 79/82 | 19 | 19/25 | 0 | 0 |
| 5 | 9.5 ms | 141/146 | 28/100 | 95/100 | 30 | 6/30 | 0 | 0 |
| 23 | 7.5 ms | 259/265 | 47/233 | 231/233 | 46 | 80/127 | 41 | 11 |

Decoys add ±.25 and ±.50 s to the fit. The last three columns use
all forecasts, including near minute edges. Only 16 B returns
matched at zero shift, 105 after adjustment. All 41 matches of
both the A cue and B return were on September 23, versus zero
at every decoy offset. That subset gave 5.827 → 5.722 µs.
A nearby annotation is no guarantee of an individual or species.
Many recorded peaks need not be annotated. Neither the clock nor
these retrospective filters entered the primary forecast.

OpenAI Codex designed and checked the experiment. A second join
using integer dates and a sorted marker search reselected all 21
files. Separate arithmetic on emitted sample indices and lag values
reproduced the 235 and 182 forecasts' mean errors within .000002 µs.
FFT energy smoothing and integer comparisons reproduced all clock
fits and later counts. At the −.25 s first-minute control on
September 23, floating-point comparison had given both 44 and 45.
The inclusive integer tolerance gives 45. See the [audit](../../experiments/pascal_check.py).

**Next test.** Repeat on independently localized emitters with a
measured array attitude and verify that each path still moves after
correcting the receiver. These dates are now spent.
