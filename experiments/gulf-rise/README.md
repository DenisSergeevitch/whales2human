# Scoring a frozen end-of-run forecast on Gulf depth

[Plan](plan.md) / [Result](../../theories/failed/gulf-rise.md) /
[Complete output](result.txt). T-3849, @TeaOwl with Codex.
One exploratory Gulf encounter. The end-of-run scores and the parent
Dominica transfer were known before testing this endpoint.

## Replay

Use Python 3.14 with NumPy 2.5.5 and pypdf 7.4.2. From the repository
root at the PR head, supply the two files below outside the checkout.

~~~
python -IB experiments/gulf-rise/score.py ../clall.txt ../latte.pdf
~~~

Both input digests are checked by the [plot reader](../gulf-warning/score.py).
No manual digitization. Expect 239 paired forecasts on 170 Gulf issues,
47 positive issues and 2.27461% saving relative to both histories.
The program checks all probabilities against the original held-out fold.
A separate Codex instance independently computed coverage, endpoint,
weights, four primary losses, prior-ascent check and run omissions
using the shared readers and parent predictions.

## From clicks to probabilities

Reuse @Waland2's [#3348 code](../paired-hunt-pace/score.py) and
[screen](../paired-hunt-pace/plan.md) at 22a67101046855142688b8787fb8c852e35fbcea.
From 3,276 attempts across eight dates, keep 777 ordered pairs and
708 recipient issues. See selection 0 for first exclusions. Fit only
on 538 non-Gulf pairs from seven dates in six blocks. Keep 31 March
and 1 April 2015 together. No Gulf outcomes enter fitting or scaling.

Runs split at gaps of at least eight minutes. At minutes 10 through 60
of a noninitial run, take the first B mark within five seconds. Both
runs must have sufficient earlier activity and depth at least 200 m.
Exclude B already far above peak depth or rising at least 50 m over
two minutes. Require depth separation of at least 25 m near the cue.
Reject five-mark patterns matching within 2 ms per interval with starts
within 2.5 s. The additional wide-copy check uses 65 s. Separate tag
names and screens cannot exclude echoes, shared sources or missed marks.
A later listed B mark at least 18 minutes out is a retrospective coverage
condition. It cannot prove continuous recording.

Use four one-minute bins ending at t for B and t minus 90 s for A.
Each requires ten adjacent within-bin intervals of 0.25 to 2.5 s.
The log median in bin three minus bin four is positive for a speedup.
The earlier control uses bins one and two. Own features include run
age, prior duration, depth history and B pace. Both adds A history
with mean log pace. Fit standardized logistic ridge with penalty 0.1
to a listed B ending within ten minutes. Training blocks have equal
weight. Split each issue's weight among eligible A tags and recompute
weights for subsets. Score squared probability errors before averaging
across A. The final four error counts use a 0.5 cutoff per pair.

## Independent movement check and limitations

Use @ormeilu's [#3746 extraction](../gulf-warning/plan.md) on LATTE
V2 page 379. Map rectangle centers to depth with b's ordered columns
at three-second steps from 40182 s. Keep ABC and clock additions
40164, 37731, 38055 s once. Start at 55200 s, an hour after air guns.
Use the exact B mark in microseconds. Require 120 plotted points per
six-minute history on B and A through their respective cutoffs and
200 on B in [0,600). All 239 pairs pass. Compare the preceding 30 s
median to both final 30 s medians. Use the smaller depth decrease.
Quiet requires each successive pair of B minute medians in its history
to show less than 20 m ascent. It leaves 61 issues with 12 rises.

The [clock audit](../../theories/failed/gulf-tag-depth-clock.md) failed
its accuracy criterion on b. Removing that tag in either role leaves
99 issues and 2.83% saving, still worse than own. A clock changes
rebuild eligibility and features using the same unshifted training
rows. Grid changes shift plotted times only. Each sign denotes the
seconds added to that clock. Gain at grid -60 was 1.45%, at +60
it was -0.33%. At 80 and 120 m thresholds gains were 2.18% and 1.34%.
The fitted speedup coefficient is positive (+0.1474). The run omission
range describes sensitivity within one encounter. The outcome split,
last-minute mark check, wider copy screen and common-panel comparison
are additional diagnostics. No resampling of minutes as independent trials.

## Credit

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques, [2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd),
  clall.txt under Related Files. Credit the SWSS/WHOI, Dominica Sperm
  Whale Project, Azores and other field and annotation teams.
* [S344L](../../SOURCES.md#s344l-three-tag-distances), Tiago A. Marques
  and Len Thomas, [LATTE V2](https://hdl.handle.net/10023/7720) (2015),
  measurements supplied by Mark Johnson. [Hashes](../gulf-warning/plan.md#instruments-and-overlap).
  Separate underlying data licenses unclear for both inputs. Local use
  only. No plot, depth trace or detection table redistributed.
* [S174G](../../SOURCES.md#s174g-gulf-trio) timing from Jochens and
  Biggs / SWSS via #996 and [S06](../../SOURCES.md#s06-depth-and-posture)
  v2 attachment bounds from Jacobs et al. (CC BY 4.0) via #1632,
  as used by #3348. No new material from either source.
