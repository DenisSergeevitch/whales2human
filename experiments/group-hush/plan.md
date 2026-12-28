# Do two search tracks break together after a coda?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-2256](../../theories/failed/coda-hush.md), before counting joint gaps.

Closest is [#3165](../track-persistence/README.md) on the same 46 Hawaiian
tables, including all six encounters behind the 70/448 corrected pauses.
It bounded a habit shared throughout a field encounter without planting
one. Two separated tracks breaking together **while marks still arrive**
more often after a coda than at matched times or with independent stops
would distinguish a joint interruption from coincidence and total dropout.

I know the marginal results, track recurrence, calibration and lower bound
there, [#2999](../../theories/current/coda-search-phase.md), the coda
table format and example rows, and the warning about classification on
[other arrays](../../theories/failed/coda-listeners.md). I checked LOG,
open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
See the [listener guide](../../theories/current/listener-summary.md).
No fitted parameters, split, reserved recordings or claim of replication.
This can test whether the record distinguishes a **specified** collective
break from lost marks. It cannot pass a listener check.

## Inputs and clock

Use [S08](../../SOURCES.md#s08-hawaiian-array), NOAA PIFSC HICEAS 2017,
edited for DCLDE, NOAA NCEI [2022](https://doi.org/10.25921/e12p-gj65).
Cite the archive, no warranty, publish summaries only. Use T-1171,
T-1415 and T-2256 derived marks by @lemonleks, @yesetsissenov and
@kateryna-che and the reader and tracker from @GusevV1987.
At bac1ad04c8 check [pins](../recurring-tracks/pins.tsv) for the click
texts, detections and codas, including decoded digests per table.
Use [the field inventory](../hawaii-coda-effect-detections.csv) as in
[the earlier plan](../recurring-tracks/plan.md). Match table date and suffix
(detection 53,121,287,264 for the four bare dates July 16, July 31,
Sep 18, Oct 28). One field label including all views across midnight.
The [register](../../tools/encounter-register.md) lacks S08.
All dates are spent, including 1706-41 (Jul 15–16), 1706-121 (Jul 31–Aug 1),
1705-97 (Sep 4–5), 1706-285 (Sep 18–19), 1705-196 (Oct 2), 1705-264
(Oct 28–29). No inference of independence between tables, animals or
excerpts. Check without July 15–16 and separately without Jul 31–Aug 1
because of [July front-phone problems](../../tools/known-faults.md).
No level or sensor health interpretation from these pooled detections.

Use 472537 marks in file order. Time is cumulative steps / 100000 s
from each table's zero, delay in ms / 10000 from integer units, no
offsets. All 844 listed codas are fixed external annotations. Recover
A delay as in the earlier plan, assigning each mark to the nearest
median of the last up to four delays within .12 ms among runs last
seen ≤.45 s ago, earliest created on ties, else start a run. Require
a unique ≥3 mark run with the two listed endpoints and median within
.000050001 ms of the printed delay. Never reclassify the annotations.

Decision t = listed last click + 1 s, allowing the .45 s run timeout
and 1.5 × .45 s isolation check of [the finder](../array_codas.py).
This is conditional on a supplied coda label and direction. The original
finder also used whole-recording information. No claim of live cue
detection. Require listed start ≥0 and t+16 ≤ last original mark as
an edge proxy only. No synchronized tag, verified direct arrival,
movement, range, exposure or continuous coverage. Order at the array
need not hold at B or C. An echo, beam turn, competing path, selective
masking, shared activity or a swapped identity may survive.

## New outcome on the corrected histories

Use [the tracking equations](../recurring-tracks/plan.md#reconstruct-the-track-before-counting).
Start each unmatched mark with delay d=z, velocity u=0, p=v=.02²,
c=0. Up to 12 s since last mark, h, use P=p+2hc+h²v+.08²h³/3,
C=c+hv+.08²h²/2, E=z−d−uh. Join minimum |E|/min(.25,4√(P+.02²))
strictly below 1, earliest created on ties. With a=P/(P+.02²),
b=C/(P+.02²), jointly update d←d+uh+aE, u←u+bE, p←(1−a)P,
c←(1−a)C, v←v+.08²h−bC. Discard marks ≤.030 s from the preceding
raw track mark. Use nine raw marks minimum, already required in history.

For each track beginning by t−15 require ≥9 kept marks in [t−15,t).
Of gaps wholly inside require ≥8 within |gap/median−1| < .25 where
median is strictly between .3 and 2 s and taken over that gap plus
up to five either side on the track, truncating before t. m is the median
of qualifying gaps. Require every in-window gap < max(4,3m), last mark
age ≤2m and history median delay ≥1 ms away from A. Keep all n such
tracks for group size and cutting. Test just the extremes B,C by median
delay (tie by first raw index), requiring span ≥1 ms. This gives one
pair per call whatever the crowd. Veto a possible echo if any .003 s
closed interval of pairwise time differences of their history marks
with absolute lag <2 s contains ≥80% of the smaller history count
([adapted screen](../coda-hush/after_review.py)). No alternate pairs.

Starting at the last pre-t mark, find each track's first gap ≥max(4,3m)
or terminal mark with left endpoint ≤t+4. Terminal means loss. A gap
starting before t is already underway and cannot score. A new pause
requires a left mark in [t,t+4] and a return. Both new pauses with
overlap ≥2 s are joint. Require at least one raw mark strictly inside
the central half of the overlap for a witnessed joint pause W. This
rejects a complete blackout there, without proving steady coverage.
Also count both lost L, joint without witness, and all n newly paused.
Keep losses and early gaps in denominators. Do not equate any gap to
silence. Check future truncation and adding a mark at t on synthetic data.

## Comparison and full decision for this endpoint

For each cue translate both ends by ±60,90,…,600 s without wrapping
(negative then positive at each distance). Rebuild eligibility and
outcomes identically. Match within that cue's table and exact n. Rank
by sum over B,C of absolute differences in log m and in age/m, then
shift order. Use nearest five or all if fewer, abstain below three.
These controls can include other calls. Repeat the entire comparison
20 s early (including moved times), so follow-up ends before t.
Independent stops benchmark I for each matched cue is the fraction
of ordered distinct control pairs where B pauses in one and C in the
other, even without requiring overlap or witness. Compare also to
independent planted responses at identical marginal selection probability.

Primary D = mean W minus mean matched W, weighting calls equally.
Report encounter counts, W, matched expectation, I, losses, early
comparison, group sizes, cue row locators for joint events and misses,
and range of D deleting each contributing encounter. Repeats make
these descriptive, no independent-call p values. A candidate requires
≥3 fields each with ≥5 matched cues, D ≥.05 (one additional joint break
in twenty), mean W > mean I, D positive deleting any contributing field,
and neither the early D nor excess L over matched L ≥ D/2. Missing
early comparison or insufficient fields means unsupported. Otherwise
failure of any gate rejects this prediction on the tables. No population
exclusion. These are all gates for this new test, separate from the
old marginal rule. Independently recount real pair outcomes and matches
with a second implementation sharing the tracker.

## What could this study detect?

The old six fields could in principle supply three with five joint
opportunities, but an encounter-wide 20% draw may miss all six with
probability .8^6. Calibrate our **entire** decision on the actual tables.
Use 100 trials k=0…99, C++ mt19937_64 seeded 2256000+k, U = upper
53 bits × 2^−53. Draw one U per sorted distinct field, then for each
table in [reader](../recurring-tracks/records.py) order one shift
(60+540U) times (−1 if next U <.5 else 1). Translate listed calls
together, keep only starts ≥0 and ends ≤original last mark. Apply edges
again at every evaluation. On this unedited schedule, in table and CSV
order for each edge-valid cue with an eligible separated echo-clean pair
(before matching), draw U for cue selection then independent U per
track sorted by median delay. All arms use these same draws.

Compare uncut, independent tracks per cue at .20, whole cue at .20,
whole field at .20 and .10, and whole-field blackout at .20. Select
when corresponding U < rate. Remove raw marks on selected eligible
tracks (all n for selected cue or field), strictly between t+2 and t+8,
taking the union across cues before retracking. Blackout removes **all**
marks there. Two seconds allow a post-decision mark, six seconds fit
the [earlier cuts](../track-persistence/plan.md). Refit tracks, histories,
matches, earlier controls and all gates. No synthetic coda sounds.
This calibrates downstream of fixed annotations only. Also repeat
decisions without Oct 28–29 (largest corrected case count), deleting
the field throughout. Report passes and unsupported over all 100,
Wilson 95% ranges with z=1.96 and how often D ≤ real D where defined.
Fix errors and rerun same seeds only. If uncut, independent or blackout
passes exceed 5/100, distrust specificity. Below 80/100 field passes
do not read a miss as excluding even this strong shared response.
Ranges refer to schedules on this survey only.

Replay from root with C++17 -O2 -ffp-contract=off, Python 3.12 and
NumPy 1.26.4. Compile experiments/group-hush/score.cpp to WORK/score
outside Git, run python3 -IB experiments/group-hush/run.py WORK/score.
Keep every trial, including scores that go against the hypothesis.
