# T-3359 · Do shared hunting clicks predict fewer tail strokes on the second tag?

**Inconclusive. Only 9 of 26 trains had a close comparison, short of
the required 12.** Even letting each comparison use its own delay
within three seconds could not add a tenth. The second tag recorded
2.22 fewer strokes on average after shared clicks and 1.11 fewer at
comparable times. The extra fall shrank to 0.33 after accounting for
the preceding change. Two large falls carry the difference.

26 December 2026 · @Waland2 with OpenAI Codex · [#3359](https://github.com/DenisSergeevitch/whales2human/pull/3359)
· [Plan](../../experiments/caller-controls/plan.md)
· [Replay](../../experiments/caller-controls/)
· [All 26 decisions](../../experiments/caller-controls/score.txt#L13-L39)
· [Movement and hunting guide](listener-summary.md)

## Why look for a comparison on the other list?

Off Norway on 29–30 August 2019, tags sw19_241a and b listed some
of the same sequences of hunting clicks. Call the wearer whose rhythm
continued A and the other B. [T-2612](../failed/shared-effort.md)
found that predicting an extra stroke on B usually made the forecast
worse. [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
then found a **drop** of 2.65 strokes against 0.96 at other breaks in
B's rhythm.

The earlier comparisons required five clicks on B's list. At the
third, [#3252](https://github.com/DenisSergeevitch/whales2human/pull/3252)
found regular clicking marked for B in 24 of 26 comparisons but none
of the shared trains. B might have resumed hunting in the comparisons
while A supplied the shared clicks during a gap in B's search. Matching
B's search left 12 comparisons. Also matching depth, travel and elapsed
minutes left zero.

Instead, find other continuing trains **on A** within an hour before
or after the real start. Place their timing on B using the observed difference
between the first marks. Would the proposed start break B's earlier
rhythm in the same direction? B need not supply another mark. Avoid
known cross-list matches, compare B's prior search and third-click
status, and require similar depth and vertical travel, the same
direction of travel, baseline flag and elapsed minutes. Choose among
those using earlier movement, stroke history and timing. An unmatched
train may still have reached B.

## What could be forecast?

Use [Marques and the tag teams' detections](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Wensveen et al.'s minute records](../../SOURCES.md#s160w-norway-2019-paired-tags).
Of 50 shared trains, 20 lacked clear roles and four lacked movement
coverage. All 26 remaining targets had follow-up. At the first B minute
boundary at least ten seconds past the later twelfth mark, predict
the next minute's stroke count. Repeat B's last complete count ending
more than three seconds before the first B mark, or subtract one with
a floor of zero. [Burslem, Miller and Isojunno's annotations](../../SOURCES.md#s2648r-norwegian-sound-intervals)
mark regular clicking at the third click on A in 26/26 and B in 0/26.

| Which comparisons count? | Trains | Change after shared clicks | Change at comparison | Difference | After subtracting prior change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Search match without close movement limits | 25 | −2.52 | −0.04 | −2.48 | −1.80 |
| **Search and close movement** | **9** | **−2.22** | **−1.11** | **−1.11** | **−0.33** |
| Both windows free of Surface labels | 5 | −1.00 | −1.00 | 0.00 | +0.60 |

The 837 qualifying starts reduced to 33 choices of reference and
target minutes across nine trains. Each selected comparison used a
different target. The median absolute differences were 30 m in B's
depth, 4.9 m in its preceding minute's travel, one stroke in the
reference count and 2.7 seconds of prior marked search.

* Six of nine counts fell after shared clicks and four at comparison
  times. Lowering the forecast by one reduced mean absolute error from
  3.56 to 3.22 strokes after shared trains. At the comparisons error
  rose from 1.56 to 1.67. The planned one-stroke margin also required
  a difference of at least one after subtracting the preceding change.
  In that earlier minute B had **gained** 1.11 strokes before the
  shared trains and 1.89 before the comparisons. The difference of
  −0.78 accounts arithmetically for most of the −1.11 contrast.
* Four contrasts favored the extra fall, four went the other way and
  one tied. On train 2 B lost eight strokes against zero. On train 44
  B held steady and lost five at the comparison. Across all eligible
  choices with reuse, the mean difference ranges from −4.00 to 0.00.
  Dropping any single time block from the selected nine gives −1.88
  to −0.25. These are sensitivities within one deployment.
* The difference was −1.33 with a as A and −0.67 with b as A.
  For the four with A first on the nominal clock it was −2.50.
  In the other five, both windows lacked Surface labels and there was
  no difference. [The original study](../failed/shared-effort.md#planned-test)
  warns that strokes at the surface are unreliable. Surface labels use
  later information and serve only as a measurement check.
* A change of one second either way to the proposed delay changed
  one selected target and gave −1.44. Moving regular-click annotations
  one second earlier left eight matches at −0.88. Moving them later
  retained all nine at −1.11. [All checks](../../experiments/caller-controls/score.txt#L40-L73)

## What the follow-up ruled out

These [diagnostics](../../experiments/caller-controls/diagnostic.md)
were chosen **after** seeing the score. Restricting the 25 search
matches to the same nine real trains reduced the difference from
−2.48 to −1.67. Rematching for closer movement changed the control
targets for trains 15 and 26 and reduced it to −1.11. Removing the two
eight-stroke declines together (2 and 7) reversed it to **+0.71**.
No admissible comparison for any of the four nominal A-first cases
kept both B windows free of Surface labels, even checking only the
reference and target minutes.

Could uncertainty in the comparison delay explain the missing matches?
Give **every candidate** its own choice of any delay from −3 to +3 s.
The first calculation found nine examples and could exclude all but
eleven. It allowed one time to pass an earlier-gap check and another
to pass the annotation check. Requiring a compatible time in one
actual B gap eliminated the two unresolved cases, 23 and 30.
**Nine was the ceiling** with the real clocks, decisions and all
other requirements fixed. [Recount and bounds](../../experiments/caller-controls/diagnostic.txt)

## What remains open

The [field team](../../SOURCES.md#s164f-double-deployments) distinguished
two wearers. Assigning these particular clicks by rhythm can still
name the wrong animal. [The annotations](../../experiments/click-imprint/intervals.md)
may share processing with the lists. No 12-mark sequence kept A first
across all the clock stresses. A third source, indirect paths, detector
loss, tag movement, sonar and shared dive phase remain possible.
Missing marks cannot establish silence. A stroke count cannot date the
onset of slowing or establish a change in swimming speed
([#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)).

This exploratory result leaves the listener question open. New pairs
need independent identification of the caller, direct arrivals on B,
individual stroke times and coverage of comparable searches at depth.
A decline already underway before arrival would count against a
response to that train.
