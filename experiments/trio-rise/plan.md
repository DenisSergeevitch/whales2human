# Which companion increases effort first?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory, before scoring

[The closest test, T-372](../../theories/failed/trio-effort.md), ranked
one-minute activity by depth proximity on the July 2005 trio (44/96
versus 53/96 controls), and [T-641](../../theories/failed/third-depth.md)
used both that trio and September 2019 for depth convergence. On those
same encounters, a useful feeding cue should improve a forecast from
the two companions' own histories by favoring an earlier **new sustained
rise** in stroke count on the one without a recent buzz, even when
continuations and isolated peaks lose credit.

A whale already pursuing prey may have less reason to change effort.
Alternatively, the two whales' dive phases and recent efforts already
predict the order. The [movement guide](../../theories/current/listener-summary.md),
[stroke restart](../../theories/current/stroke-restart.md),
[within-dive comparison](../../theories/failed/buzz-effort-rank.md),
[range audit](../../theories/failed/norway-pair-separation.md),
[trio transfer](../../theories/failed/third-listener.md) and
[repair](../../theories/current/buzz-key.md) informed this test.
I saw their results and the public plans, including
[#3702](https://github.com/DenisSergeevitch/whales2human/pull/3702)
on pre-existing motion in Dominica. No scores for this rule seen.
Checked open drafts and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new or reserved sample.

## Two folds and the clocks

Use these two pinned mtab files outside git, one-based physical positions.
All views, roles and overnight extensions of each encounter stay together.
Train on one entire group and score the other, then reverse.

* 18–19 July 2005, sw05_199a/b/c, each in turn as A. Isojunno and
  the 2005/3S teams, [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  Manuscript_mtab_etab.Rd, SHA-256
  966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
  Tag_ID, Start_UTC, Session equal to Baseline, nBUZZ positive vs zero,
  fl_rate and depth_first. Use the UTC grid as printed (common 7200 s
  correction already in this clock). Includes the same animals as S23,
  S101B, S95T and S243C. No event-list substitution.
* 12–13 September 2019, sw19_255d as A only (pressure failure), b and c
  as companions. Drop a (same wearer as b), 254a (other experiment) and
  all other tags, following [field assignments](../../SOURCES.md#s164f-double-deployments)
  and [T-641's plan](../third-depth-plan.md). Wensveen et al. and 3S,
  [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) at 0a36e4c7,
  Supplementary_data.Rdata, SHA-256
  aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
  ind, datetime, fitBool_baseline true, BUZZ_pres, fluken and depth_first.
  Baseline can include later hours after sonar. As in
  [T-3375](../buzz-key/README.md), restore 255b zero flags throughout
  inclusive positive add_starts_per_row ranges in [reference.csv](../buzz-key/reference.csv),
  SHA-256 e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61.
  Expect 117 including 84 baseline. S300F plots and S2648R starts are
  other views, as is S429C. Separately run uncorrected and with 255b
  runs of depth ≥15 m (missing stays inside) containing ≥5 restorations
  excluded entirely, [as here](../stroke-repair-plan.md).

Round UTC to ms. All minutes are half-open, beginning at the listed
time and lasting 60 s. Assume the study teams' wearer labels and prompt
availability of completed bins. One vote per A minute, however many
starts. No pooling two recipient rows as separate trials. A detected
start vs explicit zero does not establish a separate source, direct
path, masking level or silence. There are no verified arrivals on both
companions here. Even 30 s at 1.5 km/s only allows a hypothetical 45 km
path at zero processing and clock error. Count verified listener cases
separately. Score the weaker question about table prediction.

## Decision and response

For each baseline A minute [s,s+60) with finite flag issue at s+90 s
([T-372 guard](../trio-effort-plan.md)). For each companion use three
consecutive complete minutes ending with the last one finished by s,
then all additional complete minutes finished by issue. Require baseline,
finite depth, stroke count and buzz flag throughout. Require the latest
completed pre-s minute's first depth ≥50 m on both to avoid surface
comparisons. Exactly one must have a listed start in its last **two**
pre-s minutes. Call that one P, the other Q. These proxies can misclassify
an ongoing chase. Report candidate minutes, first exclusions in that
order, separate later losses for both cue values and the overlapping
history and target coverage of each tag.

For each side set high to at least the median stroke count of the three
pre-s minutes plus two (one additional detection alone on a flat trace
cannot do it). Start with its first full minute beginning at or after
issue. Look for an onset in that minute or the next two. Require a low
minute immediately before onset and two consecutive high minutes from
it. Thus require four full target minutes, plus the intervening bin if
any between completed history and target, with finite baseline strokes
all the way on both. No later filter on depth or calls. This permits a
new rise after a fall. It cannot date individual fluke cycles.

Score +1 for Q alone or Q's onset minute ending by P's onset start,
−1 for P by the same rule, 0 for overlapping onset bins or neither.
This ranks observed bins in staggered windows, not the earliest physical
movement. Retain all zeros. Compare to first high in the same three
minutes ignoring both guards. For each such first high count previous
high first, otherwise next low, otherwise confirmed. Also count ongoing
runs back into the last pre-s bin. Challenge both detectors with one
isolated high at each of the three possible positions in otherwise flat
zero counts, and pairs of consecutive highs there (high = 10).

## Forecast and rejection

From P then Q use each of the three pre-s bins plus the last bin
completed by issue (repeat if necessary). Per bin include first depth
in m /200, stroke count /5 and binary start flag, plus per side the
last minus first selected depth /50. Thus both depth and change enter.
Use mean signed score of up to 20 nearest complete opposite-group cases
(all flags on A pooled, L1 distance, ties by A table position).
No A feature. Require at least one neighbour. Add 0.20 capped at +1
only on marked A minutes. This corresponds to flipping one P lead in
ten to Q. Evaluate mean squared error on marked rows, report zero rows
and signs separately. Weight groups equally. Report misses by row.
Freeze P/Q and features before looking at targets and check with future
rows removed. Rebuild the primary score independently from source.

Require ≥10 marked and ≥10 zero rows per group, else inconclusive.
Require ≥5% error reduction in each direction and positive saving on
each after moving A alone ±15 s (rebuild everything). Compare with
the identical update assigned by flags rolled forward one third (floor)
of each contiguous A baseline run with finite flags, scoring those
pseudo-marks. Require larger savings than rolled in each group.
Retire this fixed update on a supported primary loss, otherwise keep
a partial pass inconclusive. Report each group's saving (the remaining
test when omitting the other from the average with training fixed),
and whether removing any one UTC hour of marked test rows flips it.
A replay with the first-high outcome retrains on first highs.

## What could this study detect?

Even two independent positive group signs give at best 1/4 one-sided,
one gives 1/2 and removing either leaves no separate training and test
pair. Shared training, overlapping minutes, sonar history and unknown
prey conditions further limit inference. This can refute the fixed
update or expose mistaken onsets on reused tables. It cannot exclude
a response, advance Listener or show power on a fresh population.

Replay with Python 3.12 and rdata 1.1.0 from the repository root:
`python -I experiments/trio-rise/run.py "$D"` with the two files above.
