# T-521 · Did a drop in regular clicks predict a minute without detected strokes?

Neither warning came before a zero count. Both zero counts came without
a warning. Retire the five percentage point increase in predicted risk.
With just two warnings across two test deployments, the biological question
remains open.

@Oyshoboy · [#521](https://github.com/DenisSergeevitch/whales2human/pull/521)
· [frozen plan](../../experiments/stroke-stop-plan.md) at 866c03b6
· [replay](../../experiments/README.md#t-521-stroke-stop).
This extends [T-216](regular-time.md) from predicting marked regular time
to a movement transition. Codex planned and implemented both calculations.

## What the tags measure

Use [Isojunno and colleagues' S148M](../../SOURCES.md#s148m-norwegian-minute-records)
minute summaries and the separate wearers documented by
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
[S101T](../../SOURCES.md#s101t-paired-tag-times). Keep T-216's Start_UTC
alignment, with no adjustment from behavior. Fit on 18 July 2005
(199a→b, b→c, c→a). Test on 1 and 5 July 2017 (182 and 186, both directions).
Keep overnight records together. All dates have prior uses, so this is
exploratory with separate fitting and evaluation groups.
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) lacks RC_prop.

At B's first depth sample predict zero fl_rate in the minute starting
there, after at least three detections in each of two minutes. Require
five prior complete baseline bins. Use five complete A bins ending 60
to under 120 seconds before prediction. Both start depths (A last bin
and B forecast) must reach 100 m. After ≥45 seconds of marked regular
clicking, warn at ≤15 seconds in the next bin. Use T-216's 0–60 scale.
Other durations after ≥45 are references. Exclude either bin with a buzz
start or positive buzz duration. Zero detections cannot establish gliding.
Reduced regular time need not mean silence or even a single long pause.

Wearer labels come from the release independently of this pairing.
We cannot check individual echoes, competing whales, direct arrivals,
detector misses or whether B heard A. Minute summaries can hide a stop
already underway. The gap allows time for travel and clock error but
neither is bounded here. Shared prey and dive phase remain plausible.

## Where the prediction failed

Sequential losses count one opportunity per recipient minute. Coverage
includes recording edges and session restrictions. Missing counts refer
to incomplete measurements after those restrictions. No further outcomes
were missing. Four of the 46 buzz exclusions on 186 also passed the drop
threshold, versus none on 199 or 182.

| Group | Start | B coverage | B missing | B depth/activity | A coverage | A missing | A depth/activity | Buzz | Kept | Drops | Zeros | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 3110 | 15 | 483 | 1711 | 131 | 0 | 555 | 49 | 166 | 4 | 1 | 0 |
| 182 | 1951 | 1243 | 0 | 565 | 0 | 0 | 83 | 15 | 45 | 1 | 0 | 0 |
| 186 | 1834 | 762 | 2 | 316 | 372 | 2 | 245 | 46 | 89 | 1 | 2 | 0 |

B alone includes depth trends, stroke history, pitch and clicking.
Context adds A movement, prior regular time and depth separation.
Both ridge fits learned from only one positive training example in
the primary run. Compare mean Brier error (lower wins) against both
and against rotating the warning through eligible minutes within
direction, weighting direction medians by count. Rotations preserve
order across irregular gaps but cannot preserve exact elapsed time.

| Test | Group | Minutes | Drops | Zeros | B | Context | Context + warning | Rotated |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 182 | 45 | 1 | 0 | .00025951 | .00059407 | .00070029 | .00069728 |
| Primary | 186 | 89 | 1 | 2 | .02224602 | .02222828 | .02225637 | .02225637 |
| 120 s guard | 182 | 44 | 1 | 0 | .00119192 | .00147106 | .00163031 | .00159966 |
| 120 s guard | 186 | 86 | 1 | 1 | .01106769 | .01205455 | .01219265 | .01209229 |
| B nondeclining | 182 | 25 | 1 | 0 | .00054530 | .00118509 | .00140265 | .00139587 |
| B nondeclining | 186 | 52 | 0 | 0 | .00011079 | .00016533 | .00016533 | .00016533 |

The planned 1% gain failed on both groups. Dropping either leaves
an increase over context of .00002809 to .00010622. Dropping 186
removes every test stop. Two groups cannot support a precise population
interval. Neither reached five drops or five stops. Refit on 164
training rows (4 drops, 3 stops) for the longer gap and 101 (3, 1)
for nondeclining strokes. No variant had a hit.

Independent as-of joins reproduced every primary test cell. S148M
row pairs A→B 20714→21945 and 24101→24860 gave 4 and 7 detections
after warnings (101.2 and 67 seconds from A bin end to forecast).
23898→24657 and 24624→23870 gave zero without warnings (67 and
113 seconds). The first recount print failed on an absent End_UTC
field. Using bin start plus 60 seconds fixed the display. No rule
changed. Both test deployments are spent. Seek new synchronized
wearers with verified arrivals, continuous stroke traces and enough
transitions to separate prior slowing from a subsequent stop.
