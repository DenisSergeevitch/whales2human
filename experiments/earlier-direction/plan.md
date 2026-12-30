# Does the newly heard direction beat an earlier loud one?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit.
[Movement and hunting](../../theories/current/listener-summary.md) ·
[Listener forecasts](../../theories/current/listener-map.md).

Closest is [T-3234](../recheck-adeon-new-track-directional-pace/README.md):
on its very same ADEON encounters, a gain over a loud track from a finished
recording, especially when it and the new direction predict opposite changes,
would distinguish information specific to that direction from selecting an
audible sample of local hunting pace.

I saw the published results (58 scored, 3 matched with no directional
disagreement, 83 continuing), not the cases. Its false source must itself
arrive and match the absolute pace gap. Here we deliberately remove both
requirements. A past track could even be the same animal. This tests whether
we need the *current* pace measurement, conditional on exactly the original
offline choices. [Shared pace](../../discoveries/shared-pace.md) lasts beyond
one file. [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)
warns that detection depends on pace even at equal level. Loudness here
describes detected clicks only. No causal inference or translation check.

## Data and selection

Use the [86 hashes](../recheck-adeon-new-track-directional-pace/inputs.sha256)
as of 688c1c21d13bbab93de7e434a090ea90a0ef49f1 including the
[day repair](../whale-minutes/replay-versions.md). Reuse @SeiOkami's
[plan](../recheck-adeon-new-track-directional-pace/plan.md) and scorer.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by University of New Hampshire and JASCO via NOAA NCEI (2020),
[minute tables](../../tools/whale-minutes.md) by @lemonleks and
[S-AEONS](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops)
inventory by @abarsegov. Citation requested, no named raw licence. Only
derived diagnostics and code. No new sample, training, holdout or reservation.
Use all intersecting UTC starts in that inventory (BLE, CHB, HAT, JAX,
SAV, VAC, WIL, deployments 2017–2020). Join consecutive start dates within
two days at each site transitively before selection, including across years,
midnight and simultaneous Blake instruments. List scored groups by first
date. No independence claimed between sites or repeated animals.

Copy the following T-3234 rules for both new and continuing cases. Match
exact recorder and UTC filename stamp, skip other-species days and missing
or <70% file fit. Minute j is [60j,60j+60) seconds from file start. Usable
means ≥20 clicks, finite bearing, median regular interval 0.35–2 s inclusive.
Use shortest circular distances in integer tenths of degrees. For new A with
first accepted window centre F, require F−30 ≥60 s, a=ceil(F/60),
p=floor((F−30)/60)−1 ≥1. For continuing A try a=3 through 7, p=a−2,
A usable a−3 through a. In both require duration ≥60(a+2), A usable at a,
resident B supported from or before 60(p−1) (first centre minus 30),
usable p−1 through a with successive bearings ≤15° apart. Require ≥15 dB
over background at A(a), B(p−1,p,a). At a require A and B ≥30° apart
and each ≥30° from every third bearing with clicks. For new cases veto
a third track with clicks at a−1 within 15° of A(a). Take earliest a,
then lowest A and B numbers once per file per panel. Issue at end of a.
Target B(a+1) needs usable pace, last centre +30 ≥60(a+2) and bearing
within 15° of B(a), else missing without replacement. Check deleting
future minute rows leaves features unchanged. File fit, day type and track
construction use the future. [T-3450](../prefix-replay/README.md) shows
the five windows for new A cannot finish in time. No live forecast.

## A control that cannot use the current arrival

In the same deployment and UTC start date take the latest other intersecting
file ending 0–10,800 s before focal file start, with fit ≥70 and at least
one eligible track at the **same minute index a**. Require a full minute,
usable pace, ≥15 dB, whole-track unevenness [0.5,10) and ≥60 steady
intervals. Take the loudest eligible minute, lowest numeric track on ties.
No match on A's interval, B's future, or any target. Keep unmatched cases
in the flow. Apply the same control to continuations as a negative control
for novelty. No new direction is required there.

[Known faults](../../tools/known-faults.csv): use T-2986 local bearings
only, no absolute headings, speed errors, range, depth or verticals.
Never infer silence from gaps. Exclude VAC2018-510 and VAC2019-510 donor
tracks with both whole interval ≥1.4 and low ≥0.9 and files ending at or
after 2019-07-11 13:47 or 2020-06-30 16:47 UTC respectively. Retain the
parent focal panel for comparability, flag these same faults on A or B
and repeat without them, requiring both tracks pass donor whole-track
quality and day kind sperm. Dead stretches give no negative cases.

## Scores and uncertainty

Natural log intervals. Let x=B(a), y=B(a+1), d=B(p)−B(p−1).
Compare persistence x, trend f=x+clip(d,±log 1.10), and f plus a quarter
of clip(z−x,±log 1.25) for z=A(a) or the earlier loud direction.
Use absolute error, average within encounters then equally between them.
Primary gain is earlier minus current error on all matched scored new
cases. Show both adjustments against both B baselines, count opposite
nonzero signs of z−x and report that subset. Report every miss, missing
target by reason and encounter contributions. Resample whole group means
10,000 times with Python Random(3234).choices in sorted (site,first date)
order, report sorted indices 250 and 9749, and leave out each encounter.
For a lead diagnostic compare sign(A(a)−B(p)) minus sign(control−B(p))
times d, versus the corresponding signs relative to x times y−f after
issue. A lead is a retrospective check for change already under way.

First support starts 0 or 30 s into the preceding
minute (use F−30 exactly). Repeat on matched new rows with usable A(a−1),
without a further level gate, replacing only A's pace. Report sign reversals
and the envelope obtained by taking the worse and better of those two
current errors per case before averaging. This brackets two observable
pace choices only. [T-1760](../../theories/current/newcomer.md) and
[#3944](https://github.com/DenisSergeevitch/whales2human/pull/3944)
warn of earlier activity. Actual onset may precede the file. Neither direct
paths, echoes, arrival at B nor two whales are verified by an array track.
No inferred clock offset or propagation correction.

Require ≥15 matched groups as in T-3234, opposing predictions in ≥15 groups,
positive lower limits over the earlier control and both B baselines,
positive gain over the control without any one group, larger gain than
continuations, post projection above lead, and positive worst timing gain
and quality-subset gain. Otherwise no robust specificity, with inadequate
coverage undecided. This audits the score, never excludes a response.
Reproduce with Python 3.11+ from root using
`python3 -I experiments/earlier-direction/audit.py` and
`python3 -I experiments/earlier-direction/check.py`. Independently rebuild
the control and paired score from source rows and T-3234's second reader.

### Implementation note, 28 December 2026, before scoring

Latest means latest file end, then latest start in a tie, then loudest
eligible minute in that file. Both time limits include equality. The
quality repeat uses the same matched scored cases filtered after selection.
Report locators and derived errors only. A change of sign requires two
strictly opposite signs. Zero is neither direction.
