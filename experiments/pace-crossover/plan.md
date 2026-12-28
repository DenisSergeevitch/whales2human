# Does choosing by pace ever require changing partners?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· exploratory measurement audit before scoring

The closest result, [T-3368](../../theories/current/pace-depth-choice.md)
by @ormeilu, shares all four Blake Escarpment (BLE) deployments.
A changing acoustic signal could distinguish B's next depth from
stable attention to one track or a persistent preference for the deeper
layer **only if choosing by pace can beat every such fixed choice on
the same trios**. Test whether even perfect alignment could clear
the parent's 1 m target. Seeing a rank change since the previous minute
does not ensure that both assignments yielded distinguishable forecasts.

I read the parent scores, including +0.375 m against pooling, the rank
change subgroup and missingness bounds, [movement guide](../../theories/current/listener-summary.md),
[T-1581](../../theories/failed/depth-direction.md), [faults](../../tools/known-faults.md),
[overlaps](../../SOURCES.md#which-recordings-overlap), current drafts,
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
headers and date coverage. No new scores.

## Published input and clock

Use [97 pinned tables](inputs.sha256) from [T-2986](../../tools/whale-minutes.md)
at 4180abda4230699e1142fb0e3095193455c0a90c by @lemonleks,
using @abarsegov's tracking methods. University of New Hampshire,
JASCO Applied Sciences, the ADEON and AEON teams and NOAA NCEI
([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), archive terms apply).
Day kind includes [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
context from Martin and Miksis-Olds, CC BY 4.0. No original audio.

One spent sample, no training, reservation or holdout. Primary panel:
all listed UTC days of BLE2017-501, BLE2018-508, BLE2018-384 and
BLE2019-705 (20171202–20201127). Context only: all remaining 28
deployments (20171216–20250409), together. For each panel group
all its days.csv dates, including unscored ones, into maximal runs of
consecutive dates. Use file start day throughout. No independence
assumed across panels, animals, overlapping deployments or dates.
Never join tracks across files or releases.

## Rebuild the [parent rule](../pace-depth-choice/plan.md)

One recorder clock, no offsets, half-open minutes m from zero. At the
end of m require file length ≥60(m+1) s, fit ≥70, day kind other
than 'other' (blank allowed), and for all tracks whole-file steady
≥60 and 0.5 ≤ uneven <10, current bearing, depth and interval
(median of at least five steady gaps ending in m). Missing required
values fail. Require focal B's depth also at m−1. Of the other
eligible tracks choose the pair X,Y maximizing the smallest pairwise
circular bearing gap among B,X,Y (integer tenths of a degree).
Break ties by the lexicographically first pair of ascending numeric
IDs. Abstain below 20° or when the pair's intervals tie, no retries.

Depth in metres positive down. Project H = 2B(m) − B(m−1).
Clip X and Y's depths in m separately to [H−10,H+10]. F uses the
one with shorter interval. Retain identical forecasts. Score absolute
error on B(m+2), 60–120 s after issue, if file seconds ≥60(m+3)
and depth present. Average decisions within file, files within run,
runs within panel, equally at each step. Replay H, midpoint, slower,
deeper and F. Later minute rows cannot inform forecasts. Tracking,
whole-file screens and day labels remain retrospective
([#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700),
[#3774](https://github.com/DenisSergeevitch/whales2human/pull/3774)).

## What could this study detect?

Primary rival class per file and ordered (B,X,Y) block:
always X, always Y, always deeper or always shallower, using today's
clipped projections at each decision. Select the best in hindsight
for each block separately. This is a separability test, never a live
predictor. The gain is rival minus F absolute error. The largest
possible gain with decisions held fixed is the minimum over rivals
of the sum of absolute forecast differences in the block, attained
by setting each target to F. Normalize by **all** scored decisions
within file. Report also the ceiling above each fixed track alone
(best X or Y) and each fixed depth rank alone (best high or low),
and the expanded class allowing one change between any two of the
four rules at any boundary of the block in chronological order.

Hypothesis: even the primary ceiling falls below 1 m, one tenth of
the parent's maximum correction. At ≥1 m the design objection fails.
Empty panel is inconclusive. This is an exact finite-table bound.
Check every single-run deletion, report gains and ceilings by run
and count blocks supplying positive ceiling. No biological power,
absence, prediction success or progress claim. Recompute including
all issued rows with missing targets set to F or to the opposite
forecast, the two sharp conditional gain endpoints, keeping all
observed targets. Neither fills in a real movement history.

Check finer blocks by splitting on the sign (−, 0, +) of
B(m)−B(m−1) to allow an already moving track a different choice.
Repeat the original blocks separately with minimum gap 40°,
kind 'sperm' only, and equal decision weights panel-wide. Reconstruct
the primary result independently. From the repository root run
`python3 -I experiments/pace-crossover/score.py` (add `--cases` for
all decisions) and `python3 -I experiments/pace-crossover/check.py`.

Use T-2986's corrected orientations and depths, no speed error
columns. Bearing reflections preserve angular gaps. Missed or
masked clicks, mixed sources, wrong species, wrong direct paths,
track changes, shared prey or correlated echo errors can affect
both sides. No blank implies silence. The 8 or 16 kHz array
cannot show that B heard either source or when any movement began.
