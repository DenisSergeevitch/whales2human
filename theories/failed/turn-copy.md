# T-529 · Shorter search intervals failed to predict matching turns

@Oyshoboy with Codex · [#529](https://github.com/DenisSergeevitch/whales2human/pull/529)
· [Frozen plan](https://github.com/Oyshoboy/whales2human/blob/05c867a0570cc3a164298edc5cb5093bbfb9c8ac/experiments/turn-copy/plan.md)
· [Replay](../../experiments/README.md#matching-turn-direction)

When A shortened its regular click intervals by at least 10%, B next
turned in the same direction as A in **153 of 306** forecasts. With
other measured rhythms it did so in **1,945 of 3,912**. Giving A's
direction five extra probability points on the flagged trials raised
average Brier error on three of four dates. Retire that update.

The motivating buzz question remains open. The paired Norwegian
[minute records](../../SOURCES.md#s148m-norwegian-minute-records) and
[2019 table](../../SOURCES.md#s160w-norway-2019-paired-tags) lack heading.
[Buzz summaries](../../SOURCES.md#s101b-buzz-tables) lack continuous
comparison turns. Before scoring we chose the Dominica
[regular detections](../../SOURCES.md#s529c-regular-clicks) with
[10 Hz posture](../../SOURCES.md#s06-depth-and-posture).
Shorter intervals here do not identify prey capture.

## What counts as matching?

If A turns right, B can turn right while pointing further away from A.
B can also keep turning right without reversing. This differs from
[convergence](https://github.com/DenisSergeevitch/whales2human/pull/480),
[reversal](https://github.com/DenisSergeevitch/whales2human/pull/103)
and [size](https://github.com/DenisSergeevitch/whales2human/pull/496).

On a 10 s grid on the first tag, freeze A's last 10 s of horizontal
heading change and both tags' two successive 10 s median search gaps.
Use gaps of 0.2–1.5 s ending in the window, open left and closed right.
At five seconds past cutoff forecast whether B's next ten seconds
have positive wrapped change (right under the compass convention).
Use the argument of mean unit headings over the last ten samples,
ending at or before each endpoint. Include tiny future turns and
steep future postures to avoid selecting by the outcome. Near vertical
or with tag slip, signs can be noisy. Constant heading offsets cancel
from turns but can affect the relative heading control.

Give the baseline both successive signed and absolute turns, depths,
depth changes and pitches, B's additional five seconds through issue,
relative heading, A's turn sign, both earlier tempos and B's new tempo.
Fit ridge on the other development dates only, then add or subtract
.05 according to A's sign on flagged rows. Both directions stay together.
The extra five seconds allow some travel time. No direct path or arrival
at B is established. Shared prey, dive phase and earlier joint motion
remain alternatives. This is an offline forecast with processed sensors
and retrospective click labels.

## All opportunities

Use the shared record from 20 s of history through cutoff, with
[release buffers](../../experiments/recipient_turn.py). Exclude in order
possible shared five-click sequences, fewer than four qualifying gaps in
either window on either tag, missing history or any endpoint sample
steeper than 60°, and A turns below 5° in magnitude. No further missing
follow-up. Both directions may share a time. Successive histories overlap.

| Date | Directed | Copies | Pace | History | Small | Scored | Unique times |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 6308 | 156 | 4740 | 310 | 263 | 839 | 524 |
| 2015-03-02 | 4588 | 132 | 2836 | 344 | 366 | 910 | 591 |
| 2015-03-19 | 6616 | 108 | 4388 | 386 | 477 | 1257 | 813 |
| 2015-03-31 | 6488 | 112 | 4280 | 400 | 484 | 1212 | 783 |
| 2015-04-01 | 7126 | 134 | 5240 | 443 | 406 | 903 | 599 |

| Pair | Matches flagged | Matches other | Baseline | Updated | Wrong signs at .5, before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119ab | 40/79 | 368/760 | .251118 | .251180 | 381 → 383 |
| 061bc | 34/60 | 406/850 | .244367 | .244130 | 354 → 357 |
| 078ac | 39/88 | 581/1169 | .240088 | .240604 | 499 → 502 |
| 090ab | 40/79 | 590/1133 | .241359 | .241435 | 511 → 518 |
| 091ab separate | 34/62 | 413/841 | .247127 | .247044 | 410 → 411 |

At second 10740 on 078a, A turned +23.19°, B had just turned −10.76°
and continued −5.35°. Raising .455 to .505 got the sign wrong.
At 11620 A turned +16.96°, B went from −3.55° to +29.26° and
.522 → .572 helped. Across the 2,057 development rows with opposing
prior B movement (150 flags), the update lost on all four dates.

## Decision on the frozen rule

[Scorer before results](https://github.com/Oyshoboy/whales2human/commit/c92b2d7018cc3efa197c0429309955aa331bdce0).
Equal-date error .244233 → .244337, saving −.000104 versus +.001
required. The opposite adjustment scored .244497. Dropping one fixed
fold gave −.000218 to +.000033, positive only without the largest
date (078). Twelve of 16 date sign flips matched or exceeded observed
saving. With only four dates and possible repeat wearers this is a
coarse symmetry check. Within direction and half-hour, 218/999 circular
rotations of flags over eligible rows did at least as well. These
preserve local counts and order apart from wraparound, with irregular
spacing. Shifting the second clock −1 or +1 s and rebuilding development
folds changed saving to +.000155 and +.000069. Even the sign is fragile.

April, scored separately from all four training dates, saved .000083.
All five dates were previously studied. No thresholds changed and no
independent biological replication is claimed. A new buzz test needs
fresh synchronized pairs with audited buzz starts, calibrated headings,
prey context and verified arrivals.
