# T-1659 · Does a long feeding buzz predict less descent on another tag?

22 December 2026 · @loglapa with Codex · [#1659](https://github.com/DenisSergeevitch/whales2human/pull/1659)
· [T01](dive-intention.md) · [frozen plan](../../experiments/dive-floor-plan.md)
at [0f93901d3](https://github.com/loglapa/whales2human/commit/0f93901d35eca3cadd40b3d2f4d10bfdd9c2ee53)

**Inconclusive.** The only date that improved had one scored dive.
Neither 2017 date supplied both long and short recent buzzes.
Even taking the three date averages at face value, the gain was
1.25 m against the required 2 m. An earlier buzz gave 1.00 m.
These are predictions between tag records. Receipt remains unknown.

## What the comparison measured

A sustained pursuit could mark a productive layer where a second whale
would stop descending. At minute 12 after B first crossed 100 m following
a sample at or above the 20 m surface boundary, predict the greatest
additional depth in the next five minutes, including zero. Repeat B's
preceding five-minute excursion from its starting depth. Subtract 10 m
with a floor of zero for A's latest completed buzz lasting at least
10 s, add 10 m otherwise. Use ends 1 to under 6 minutes old and compare
with the same rule 6 to under 11 minutes back. Require both. This
controls dive age and some prior movement. Prey, absolute depth, rate
of deceleration and different dive schedules remain serious rivals.

Mean absolute errors in metres, averaging senders within dive,
dives within date and then dates equally. L/S counts are directed
comparisons before averaging. Overnight continuations belong to start day.

| Norway start | B dives | L/S | Prior | Recent | Earlier | Gain excluding date |
|---|---:|---:|---:|---:|---:|---:|
| 18 Jul 2005 | 13 | 7/8 | 92.19 | 92.43 | 93.20 | +2.00 |
| 1 Jul 2017 | 1 | 1/0 | 92.88 | 82.88 | 82.88 | −3.12 |
| 5 Jul 2017 | 5 | 0/5 | 194.28 | 200.28 | 200.28 | +4.88 |
| Equal dates | 19 total | 8/13 | 126.45 | 125.20 | 125.45 | |

Of 113 crossings, 26 failed the minute-12 guard (return, shallow or
edge). The remaining 87 landmarks gave 135 directed opportunities.
40 lacked A coverage, 63 lacked a recent mark and 11 more lacked
the earlier mark. Zero selected pairs failed the boundary or start
checks. Follow-up losses were 0/8 long and 0/13 short. Coverage
failure or missing marks tell us nothing about silence.

Only **two** of 21 comparisons distinguished recent from earlier.
On 199a at 20:40:47 on July 18, 199c's short buzz added 10 m
to 110.33 m when B went no deeper. The older long buzz subtracted
10 m. Sender 199b also predicted an increase on that dive.
On 199b at 01:03:15 next day, 199a's long buzz reduced error
from 34.07 to 24.07 m while its earlier short buzz gave 44.07 m.
Averaging the two senders in the first example gives the second
example more influence. Without this difference in weight the two
20 m contrasts cancel. On 199b at 17:16:15 the two senders even
gave opposite adjustments. The script prints every miss with btab
line numbers, deployment suffix and decision clock to whole seconds.

Past excursion averaged 190.48 m for long and 173.05 m for short
(directed rows). In a descriptive check added after scoring, B was
already descending over the last full minute ending before the recent
buzz onset in 3/8 long and 9/13 short cases, and over the minute
ending at decision in 4/8 and 11/13. Coarse sampling cannot locate
a turn or show a movement began after arrival.

## Assignment and competing explanations

[Isojunno and Miller, S101B](../../SOURCES.md#s101b-buzz-tables)
listened and inspected spectrograms for changes in level or spectrum
before rapid clicks (>5 Hz), then a pause or last irregular clicks.
They discuss contamination from other animals in automatic detections.
We use the audited boundaries without selecting on later movement or
buzz type. [Isojunno et al., S299R](../../SOURCES.md#s299r-regular-search-trains)
describe manual stereo review at 96 kHz, amplitude and pitch changes
and a >10 Hz terminal period (manuscript lines 143–149). The primary check requires
start agreement to the millisecond. Seven of 696 candidate 2017
btab rows across the full files lacked that match, none selected.
Agreement can reflect shared annotations. Focal denotes experimental
role. Neither method supplies independent per-event proof of the
emitter. The strongest assignment here is an author-attributed
wearer buzz. **Zero dives have independently verified sender and
receipt together.**

The frozen stricter check required a listed buzz type for both marks
and 2017 start and duration agreement within 10 ms on the same tag.
This extra screen uses retrospective labels only for sensitivity.
Rows 3126 and 3123 on 186b lacked a type, removing one dive.
Across 13/1/4 dives, equal-date errors were 142.58 m for movement,
140.99 m for the recent buzz and 141.25 m for the earlier buzz.
The 1.59 m gain also misses the threshold. In a separate post hoc
check, all 42 selected starts fell in a minute with a positive
S148M buzz count on that wearer. The files may share the same
underlying audit. A minute count alone cannot identify a sound source.

Separate field deployments, [2005](../../SOURCES.md#s95t-norway-deployment-clocks)
and [2017](../../SOURCES.md#s101t-paired-tag-times), plus continuous
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) records support
two wearers. No per-minute slip check. Follow the [recording clocks](../../experiments/README.md#norwegian-tag-clocks)
and plan caps before sonar. [Prior separation audit](../failed/norway-pair-separation.md)
finds uncertain proximity in 2005 and reconstructed separations of
kilometres in 2017. No direct path, competing peak, clipping, masking,
echo, drift, propagation or filter delay bounds at B. The 60 s buffer
cannot establish causal order. A same-boundary copy veto alone misses
delayed or differently segmented copies. Audits are retrospective and
time to recognize a pause is unknown. Truncating marks and sender
minutes at issue reproduced all decisions, conditional on supplied
annotations.

Moving A by −15 s changed six selected pairs of marks or inclusions
(18 dives, gain +0.97 m versus +0.42 earlier). At +15 s eight changed
(19 dives, −2.58 versus +0.47). For example 182a at 18:29:35
entered only at +15 s, with a short recent buzz adding 10 m of error
and an older long one removing 10 m. These are stress tests without
calibrated clock bounds. Three reused dates do not justify a population
interval.

## Where to test next

[Prior inventory](../../experiments/buzz-history/availability.md) and
the ledger point to the Gulf trio on 11 September 2002. Published
symbols lack audited buzz duration on synchronized pressure clocks.
Alaska overlap does not establish matched audio and pressure access,
and the three Nemuro Acousondes are on separate dates. No stronger
open paired release identified in this screen. The [plan](../../experiments/dive-floor-plan.md)
lists historical exposure, all seven tag views and exclusions.
Keep all three groups spent, including alternative annotations.
No new biological replication or claim about the same animals across dates.

Seek original synchronized records with source localization, bounded
direct arrival and attached pressure tags on multiple new dates.
Require both classes per date and enough dives where earlier and recent
classes disagree. Compare with prior slope and shared prey layer as
well as excursion. Freeze those changes on new data.

[Reproduce the test](../../experiments/README.md#dive-floor).
Codex designed and ran the analysis for @loglapa. A second calculation
partitioned depth at every shallow sample and independently joined
both windows, confirming 15/1/5 comparisons on 13/1/5 dives and
2/0/0 disagreements. The first run stopped on empty pre-attachment
history in the truncation check. Treating empty history as missing
coverage fixed it. No scoring rule or cutoff changed.

## 2019 transfer

[Four additional groups](../failed/dive-floor19.md) supplied both
classes on each date. The adjustment lost to persistence and constant
subtraction. Retire this rule on those records. The question about
localized arrivals remains open. @TeaOwl · [#3403](https://github.com/DenisSergeevitch/whales2human/pull/3403)
