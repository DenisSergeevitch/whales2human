# Are later departures specific to the timing of the first click?

26 December 2026 · @vellitbot with OpenAI Codex · Local follow-up to
[T-1362](../../theories/current/first-click-cue.md), [#3150](../first-click-followers/plan.md)
and [#3518](../gulf-first-click/plan.md).

Closest is #3518. We exclude its entire Gulf encounter. There all seven
later starts also fit the first whale's departure alone. If actual click
timing matters, a departure in the next two minutes should be more common
at actual than at substitute times on the same dive, with the other
whale still shallow in both cases. A resolved earlier departure rules
out that listed first click as its trigger, assuming correctly aligned
lists and tracks. Leave travel time at zero to favour the click.

## Inventory before joining outcomes

All are separate field dates from 2002. None is new to the repository.
Prior results read include the selected counts of #3518, #3150 and
[#1384](../../theories/current/left-before-click.md), the #1363
synchrony comparison, #2501's 3–15 minute hunt counts and the Norway
pressure and proximity notes. No scoring, fitting or threshold selection
on the new joins yet. Keep every instrument on a date together through
midnight. No claim that individuals or social units differ across dates.
The common click catalogue is not independent annotation.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
Marques et al. and field teams, clall.txt (revision f35af43).
For Dominica use [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs,
Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, DSWP v2, CC BY 4.0,
p and fs. [Exact digests for all 18 files](../three-more-pairs/inputs.sha256).
Norway uses [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Wensveen et al. 2025 and the 3S teams, Supplementary_data.Rdata at
0a36e4c, SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Use mtab ind, numeric UTC datetime and depth_first only. Local analysis,
no tracks or detections redistributed. Separate S429C/S160W terms unclear.

| Group and role | Dates, tags and seconds to add to elapsed time |
| --- | --- |
| D-new, outside #3150, no selection for synchrony, proximity unknown | 2014-04-16 sw14_106 a 0 b 12898, 2014-04-24 sw14_114 a 0 b 4286, 2015-04-10 sw15_100 a 0 b 2751. [#2501](../three-more-pairs/three_more_pairs.py), tag-on times checked with photos. |
| N-new, outside #3150, proximity unknown, separate sensitivity only | 2019-09-12 sw19_255 b 25901 c 28993, 2019-09-16 sw19_259 a 33921 b 37725. UTC from midnight, [field log](../return-gap-spacing-plan.md). |
| D-old, subset of #1384. Use [#3150 clocks](../first-click-followers/plan.md), based partly on shared clicks | 2014-04-29 sw14_119 a 0 b 1870.17, 2015-03-02 sw15_061 b 0 c 3833.84, 2015-03-19 sw15_078 a 0 b 1224.22 c 2466.84 up to tag second 16316 inclusive, 2015-03-31 sw15_090 a 0 b 1449.72, 2015-04-01 sw15_091 a 0 b 2011.47 |
| N-old, #3150, field support for proximity [#401](../../theories/failed/norway-pair-separation.md) | 2019-08-29 sw19_241 a 30765.4 b 34995.4 UTC seconds from midnight [#505](../../theories/current/pressure-time.md). Separately report pairs before both trains' tenth marks reach 60180 s UTC, the first protocol cutoff in [#1598](../coda_1598.py). |

No 078d pressure, omit the unsynchronized segment after 078c's jump.
Other tags and repeat annotations on these dates do not increase N.
Exclude same-body 248 and 250 and the other unpaired Norwegian streams.
Norway includes exposure days, always report Dominica alone. Azores
2010 plots have coarse spacing and uncertain origins, no comparable
pressure input ([archive audit](../../theories/failed/buzz-mean.md#two-azores-windows-to-look-for)).
No synchronized direct arrivals verified. Underwater co-presence and
audibility unknown. No contact or playback.

## Signals and time

Use the full listed span per tag except the following screens.
For S06 take time i/fs for zero-based i, clip before the [wear ends](../../tools/s06.py)
(106a/b 30625/32120, 114a/b 27988/23360, 100a/b 20510/33920,
119a/b 33440/31580, 061b/c 26800/21860, 078a/b/c 35570/file end/36143,
090a/b 36851/32480, 091a/b 31520/29540 tag s). Use file end if earlier.
On 091a add 11.23 s from pressure time 6432 s to match the click clock.
Mark the [S06 fault intervals](../../tools/s06.py) plus one second each
side missing, never bridge a gap. No angles or label-derived outcomes.
On 078c apply the stated split to both streams. Norway uses actual
minute samples without interpolation. Keep marks only within each tag's
pressure span. A missing annotation is never evidence of silence.
No use of modelled states, coda labels, inferred catches or buzz counts.
The click lists differ in short gaps. Retain the inherited ten-mark
criterion, separately flag starts containing any of the first nine
gaps ≤0.25 s. Check shared marks on each pair by [#1229](../companion-stop/companion_stop.py):
five marks beginning <2.5 s apart with four gaps each differing by
<2 ms, testing starts −9 to +9 positions around the first mark at or
after the reference. Flag a start within <60 s of any matched mark on
its list. Report results excluding either flag. These screens cannot
establish that any specific whale emitted, received or heard a sound.

## Tests

1. Timing audit. Repeat [#3150](../first-click-followers/plan.md).
Sort unique sss, first z per tie. First mark or gap >300 s, ≥10 marks
in [t,t+60). Scan adjacent starts sorted by time then tag per unordered
pair. Different tags A then B, lag ≤600 s, neither already used, both
lists started by A−300, no B mark in [A−300,A−3). Consume both on
acceptance. Report all pairs, then those with finite z on B and
lag ≥z/2 as in #3518, counting each B once using the earliest passing
A. Use the last pressure sample at or before B's start (age <1 step).
Require ≥10 m and walk back contiguously to the last <10 m point L,
otherwise abstain. Let D be the next point. L>A means after, D<A before,
else unresolved. Repeat at 5 and 25 m. Require same order with ±30 s
cue error over all thresholds for stable timing. Report B shallow at
the preceding sample at A, and at A's own D (if resolved). Never count
B's later crossing alone as presence at the surface during A's click.
2. Timing specificity. Avoid conditioning on B starting to click. All
directions, including A trains with **no** B train. Use the first
train per resolved 10 m crossing of A with delay in (0,600] s from L.
For each such t, B must be <10 m at every sampled time from t−60
through t including the sample at or just before t−60. Require complete
B coverage through t+150 (including the sample at or just after).
Score 1 for the first sampled crossing to ≥10 m in (t,t+120] staying
≥10 m through 30 s after that crossing (include the first sample at
or after 30 s), otherwise 0. Use each other qualifying delay on A's tag
as a substitute, added to this same L. Apply identical B screens to
each. Require at least one supported alternative, weight alternatives
equally per case, cases equally per date, dates equally within each
group. For Norway require adjacent 60 s observations. Also report the
10th-mark timing in test 1. On the three-tag day screen each
list against either companion and score every ordered dyad in test 2.
In test 1 flag either member of the selected link, without replacing
the cue. In test 2 apply exclusions after selecting the first train.
The first mark is selected retrospectively.
No claim of an online forecast.
3. Report exclusions, cases by date, misses, shared flags, and
leave-one-date estimates. Repeat test 2 excluding flagged actual and
donor starts. Aim for a positive timing difference in D-new on at least
two informative dates, still positive with each date removed and after
the screens. Otherwise inconclusive. Inspect all other groups separately.
With only three D-new days even three positive signs have one-sided
probability 1/8 under independent fair signs. No absence or power claim.
With no source-confirmed arrivals, no size of contrast can establish
a response here. An independent implementation will recount key outcomes.

Use Python 3.11, numpy, scipy, rdata. Run
`python -I experiments/first-click-transfer/score.py D` and
`python -I experiments/first-click-transfer/check.py D`.
D holds clall.txt, S06/ and Supplementary_data.Rdata. No reserved
encounters, no training, no goalpost changes after scoring.
