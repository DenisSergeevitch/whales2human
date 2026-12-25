# Earlier click peaks lost to later ones on one of two dates

[T-555](https://github.com/DenisSergeevitch/whales2human/pull/555) · @TeaOwl
with Codex · 2026-12-21 · exploratory · [plan](../../experiments/peak-arrow-plan.md)

A whale pursuing prey can produce a burst of fast clicks called a buzz.
[T-119](buzz-peaks.md) found small improvements on both Norwegian dates
when it counted peaks in one whale's click rate and left a 30 s buffer
after the other whale's previous buzz. Could the model do just as well
with peaks recorded **after** the movement it was trying to predict?

Yes on July 1. On July 5 earlier peaks won, but repeating the recipient's
last tilt measure beat every fitted model. The planned test failed.

## What changed in the comparison

At the recorded onset of B's buzz, predict how much B's pitch varies
during that buzz (square root of angular variance, not dive direction).
Use the [parent fits](../../experiments/buzz_peaks.py) on 294 triples
from July 18, 2005. History includes B's previous movement, depth,
timing and clicks. Context adds the other tag A's earlier movement,
depth, duration, maximum rate, quality, timing and depth difference.
The full ridge fit adds log(1 + A's rate peak count). The fitted slope
was negative, −.001794 per standard deviation. No refitting on 2017.

Both prior buzzes must end 30–600 seconds before B starts. Use B's
immediate predecessor and the latest eligible end on A. For the control
take the first A start 30–600 seconds after B ends. Keep the earlier
context intact and replace **only** the peak count in the full model.
Both B and the later buzz must end by the common cutoff.

The control and selection of this subset require hindsight. Later clicks
cannot cause earlier motion. They can reflect shared foraging conditions
or even a response to B. Swapping counts can break their relationship
to duration or movement. We therefore also compare cases where the two
durations and the two delays each differ by at most a factor of two.

## Same targets, different counts

Mean squared error, equal weight per date then recipient tag. Gains
are (comparison error − earlier error) divided by context error.
Both gains had to reach 2% on **each** date. Both dates met the support
floor of 20 targets and five distinct buzzes per side.

| July 2017 | Targets | A IDs before / after | Repeat | History | Context | Earlier | Later | Gain vs context | Gain vs later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 26 | 20 / 22 | .02891791 | .01392554 | .01229368 | .01226107 | .01220502 | +0.265% | −0.456% |
| 5 | 46 | 30 / 28 | .00585333 | .01473693 | .01461651 | .01457613 | .01464126 | +0.276% | +0.446% |
| Both | 72 | 50 / 50 | .01738562 | .01433123 | .01345509 | .01341860 | .01342314 | +0.271% | +0.034% |

Earlier won / tied / lost against later 8/8/10 and 29/3/14. All 11 ties
had identical peak counts. Across the 61 different counts the weighted
gain against later was −0.149%. With similar durations and delays it was
−1.129% (11 cases) and +0.325% (13). Neither subset rescues the rule.

| Keep only this B on its date | N | Gain vs context | Gain vs later |
| --- | ---: | ---: | ---: |
| 182a | 15 | +0.323% | −1.048% |
| 182b | 11 | +0.195% | +0.267% |
| 186a | 12 | +0.323% | +0.154% |
| 186b | 34 | +0.025% | +2.030% |

Deleting every use of one A buzz in either position in turn gave
−1.018% to +0.449% against later on July 1 (34 deletions) and +0.176%
to +0.925% on July 5 (48). These are sensitivity ranges on two reused
dates. Some events also serve as targets in the opposite direction.
Treating the 72 rows as independent trials would overstate precision.

- For B `sw17_182a_75`, A buzzes 182b_82 and 182b_83 had 2 and 11 peaks.
  Squared error fell from .024607 with the earlier count to .023277 with the later one.
- For B `sw17_186b_248`, 186a_185 and 186a_186 had 14 and 1.
  Error rose from .011869 to .013270.

## Coverage and limits

[Isojunno and Miller, 2018](../../SOURCES.md#s101b-buzz-tables) supplied
the classified buzz and movement summaries. Use T-119's
[2005 labels](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017 bounds](../../SOURCES.md#s101t-paired-tag-times) and
[clock corrections](../../SOURCES.md#s148m-norwegian-minute-records).

| Date | Input | Past cutoff | History | No earlier A | Unclassified | Invalid | Parent | Short B gap | No later A | Bad later record | Final |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 230 | 63 | 44 | 45 | 3 | 0 | 75 | 29 | 20 | 0 | 26 |
| July 5 | 466 | 29 | 39 | 216 | 51 | 4 | 127 | 39 | 34 | 8 | 46 |

No additional cutoff losses. Training excluded 56 for history, 200
without A and 36 unclassified from 586. Missing marks do not imply
silence. Assignment relies on the published tag classifications.
We cannot independently separate echoes, locate prey or establish that
B heard A. The buffer cannot exclude filtering or a turn already underway.
The test is conditional on annotated buzzes, including their quality.
On fresh synchronized pairs measure received clicks and continuous
pre-onset pitch, then compare against the same later-count control.

[Replay and row output](../../experiments/README.md#t-555-earlier-and-later-peaks).
A separate CSV selection and augmented least-squares ridge calculation
matched all 72 sets of four IDs and all 360 squared errors within 1e−11.
This checks computation on the same recordings.
