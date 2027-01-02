# Can a different warning horizon make the other voice useful?

27 December 2026 · @astandrik with OpenAI Codex · **exploratory**.
This first public commit records a local study whose outcomes are already
known, including its failed predictions. It freezes the public replay and
the further attribution checks below. It is not prospective registration.

[Shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)
and [joint starts](../../theories/current/joining-summary.md) are the
question guides. We share the 13 [S19A](../../SOURCES.md#s19a-retagged-deployment)
dates of [#3500](../../theories/current/mark-odds.md) and the 17
[S04](../../SOURCES.md#s04-may-recordings) clips of
[#2015](../../theories/failed/early-arrival.md) and
[#3475](https://github.com/DenisSergeevitch/whales2human/pull/3475).
A gain before any next arrival, at one rule useful across years, could
separate a usable warning from the advantage of knowing that arrival time.
Even that would leave ordinary activity, shared movement and annotation
practice as alternatives.

## Decisions in order

1. We first followed the known mark result in #3500. Its question reveals
   the time of a future start before scoring its side. A local challenge
   with one unknown clock correction per day missed its consistency rule
   (positive on 7 and 5 of 10 dates under two training screens, needed 6
   under both). The overlap indicator agreed with last side, as in #3500.
   We asked instead about a return by a deadline, including windows with
   intervening calls. We knew the 2016 reversal and the May problems.
2. **Original return prediction.** Knowing the relative position of the
   second click of the other voice, holding the first and third fixed,
   improves the two-second forecast by at least 0.005 Brier in *each*
   group. Also require positive log gain and a lower Brier loss than the
   timing and older-call controls below. Any miss fails. The two-second
   prediction failed all four groups. The first S04 read stopped before
   scoring on two overlapping W openers in sw140b clip 25. We settled
   the last-W rule below then and kept a whole-clip deletion.
3. After seeing just one covered positive in 2016 at two seconds, allow
   **every** horizon in [0,15] seconds and any common distribution over
   them. Try missing follow-up, shrinkage, one original role change, one
   clip deletion, and recovered candidates. The omission tests concern the
   second click. They do not certify arbitrary revised models.
4. After the shape test, add the simpler history and activity comparisons.
   Three seconds is a post-score illustration chosen after seeing the
   curves. After seeing different winning models, allow arbitrary convex
   forecast blends. This is the broadest question here. Can even hindsight
   reach 0.005 against W history in all four groups? Repeat against W history
   plus C activity. Keep the fixed-time failure whatever the answer.

### What could this study detect?

This is a finite audit of attainable scores on reused annotations. Zero
new independent encounters. We make no inference of an absent listener
response, no power or significance claim, no new reservation and no claim
on the progress bar. The [encounter register](../../tools/encounter-register.md),
[recording rules](../README.md#which-recordings-count) and
[exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
do not supply a fresh test. The working margin 0.005 follows earlier
[forecast work](../../theories/failed/risk-availability.md). It is not a
species threshold. Resolve the optimization question only if a checked
upper bound falls below it or a feasible common rule reaches it. Otherwise
leave it open. Show group scores, effective counts, failed variants and
deletions rather than an interval treating correlated windows as independent.

## Exact roster

Use Assayag et al.'s [retagging](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2. Group by Tag and REC, from first to last retained start. The
tag list fixes the dates, regardless of spelling of the date column. Use
one view per date, following [the mark plan](../mark-odds/plan.md).

| Role | Dates in order | Tags or clips |
| --- | --- | --- |
| Initial history | 16, 24, 29 April 2014 | sw106a, sw114b, sw119a |
| 2015 | 2, 19, 26, 31 March and 1, 7, 10 April | sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b |
| 2016 | 12, 24 April and 13 May | sw103a, sw115b, sw134a |
| 20 May 2018 | Gubnitsky et al., first sheets | sw140a 2, 3, 15, 16 and sw140b 11, 12, 13, 14, 25 |
| 23 May 2018 | Same release | sw143a 1–7 and 9 |

Train each S19A date on strictly earlier dates, both May groups on all
13 S19A dates without May updates. Hold a date together. Do not count
the two nearby May dates as independent encounters. Other S19A views
and sw140b 19, 21, 26 serve only the retrospective credit check.
[S01](../../SOURCES.md#s01-dominica-dialogues) overlaps S19A and enters
only candidate recovery. No inference to new individuals. In a joint
sensitivity remove sw078a from training sw085a (same known W ID 5151)
and sw140b 25 from evaluation. Do not resolve unknown identity by name.

W means the local Focal=1 label, C pools Focal=0. No attachment, direct
path or hearing claim. Use only known roles. Keep at least three clicks
with positive gaps. In S19A sum ICI1 through min(nClicks−1,40) from TsTo.
In S04 read numeric arrival seconds after the first four fields, require
the listed count and strict increase. Sort by start then file row on one
recording clock. No cross-file timing, motion alignment or propagation
correction. Compare printed times in decimal seconds (10⁻¹⁸ s ticks, using
the decimal representation of spreadsheet floats). This is arithmetic
precision only. Assume valid row, role and click membership supplied
by annotation. A live detector could learn them later.

For a W starting at s require a C start 0.010–15 s before it (inclusive)
and no C within strictly 0.010 s either way. Decide the opening at d=s+1.
For May keep only the latest W so far, breaking ties by largest file row.
No two successive W are within 1 s on the original S19A views. Look for
C starts in [s+0.010,d]. Compare click prefixes through d with W. A copy
has at least two W clicks each matched within 2 ms, or equal visible
counts of at least three with each matching gap within 2 ms. Exclude
copy-only openings. Set J=1 for a non-copy, else 0. If joined, use the
first non-copy for readiness.

Issue at u = max(d, W click 3, joining C click 3 if any) + 0.2 s.
Skip if u reaches d+15 or any start occurred in (d,u], including a tie at
u. Require click 3 of the **latest** C by u, including plain openings.
C and W side features use their most recent records. Never wait through
a new start and substitute a later outcome. Earlier comparisons of
readiness alone use the mark roster before that latest-C requirement.

The answer is any listed W starting in (u,u+h], even if C also starts.
Complete follow-up means the last listed start on that REC is ≥u+h.
Apply this to training and scoring. This retrospective coverage proxy
can select outcomes. It cannot establish silence. Also score an upper
limit on the whole eligible list with fitted probabilities fixed. Keep
known W events and covered zeros. Beyond coverage with no known W, take
whichever binary outcome helps more, even separately by horizon.

## Forecasts and comparison

Use the same ordered rows in the five nested logistic fits.

| Model | Add to the preceding model |
| --- | --- |
| Self | W age since onset, interval between the two latest W starts and an indicator of missing history, number of W starts in [u−15,u], visible W click count, gap since last visible W click, first-to-third span and contrast |
| Activity | C count in [u−15,u], interval between the two latest C starts, missing-history indicator |
| Timing | C age since onset and J |
| Prefix | Visible C click count, gap since latest visible C click and first-to-third C span |
| Shape | C contrast, absolute difference from W contrast and C contrast times J |

Contrast = (second gap − first gap)/(sum of those gaps). Use clicks ≤u.
The older-C control replaces only the C contrast in the three new terms
with the preceding C's contrast if three clicks visible, else zero.
Previous start intervals use the whole REC prefix, zero if missing.
Transform seconds by log(1+seconds). Center by the training mean, divide
by training population standard deviation, set columns with deviation
≤1e−10 to zero, clip at ±4. Minimize summed negative log likelihood plus
5 times squared coefficient norm, no intercept penalty. Newton updates
from zero until the pre-update maximum absolute gradient is below 1e−10
(limit 100). Use (positives+0.5)/(rows+1) for a one-class training set.
The calendar defines probabilities rounded to 1e−8. Check 2 s also before
rounding. No C input to Self, but eligibility and issue time can themselves
reveal C. Activity already includes the latest C interval.

For each group use mean squared probability error, loss of baseline
minus loss of proposed model. Pool windows within a group. Groups are
2015, 2016, 20 May and 23 May, also check just the May pair. Enumerate
0, 2, 15 s and every first W wait and coverage end in range, including
training. Test each exact point and each open interval. Fit separately
at every distinct training state. Within a horizon allow any common
convex combination of the five issued probabilities. Across horizons
average **scores** with the same weights for every group. Maximize the
worst group. A feasible mixture gives the lower certificate. For the
upper certificate mix groups and check a supporting plane at every
horizon against all five vertices. Verify with integer arithmetic and
an independent fit. No monotonic survival curve is assumed.

## Attacks on the result

- With coefficients learned before May, drop each clip separately.
  Separately flip each original Focal value once between W and C.
  Rebuild openings, readiness, covariates, risk sets and outcomes.
  Check each for a common horizon or mixture reaching 0.005 in both
  May groups for Shape over Prefix. Check Activity over Self at 3 s.
  Flag new W starts within 1 s of or overlapping another W.
- Repeat the [#1647](../../theories/current/missing-codas.md) search
  with [#2015's recovery](../early-arrival/pool.py) and its checked
  inputs, trained weights and published second-judge order. Read its
  19 clips but use only the 17 above. Each of the nine `y` candidates
  is absent, W or C at recorded times. Next translate all its clicks
  together by exactly −20, 0 or +20 ms when present, as in the discrete
  check of [#3475](https://github.com/DenisSergeevitch/whales2human/pull/3475).
  Finally allow these same seven choices on all 16 candidates, including
  rejected or uncertain ones. No other jitter. Use nearest tick from 60 kHz
  samples and floor file length to ticks. Keep even conflicting choices
  in the outer class. Also count those without new W conflicts. Repeat
  with follow-up to file end. Do not combine insertions with role edits
  or clip deletions.
- For each repair family allow an arbitrary common fraction of the
  change from Prefix to Shape, even varying by horizon. Maximize
  ratios of sums over independent clip choices at each horizon. Use
  the two-date mean as an upper bound. Cross-check by conditioning on
  the attainable number of windows. Separately bound the 3 s activity
  comparison, with one assignment per recording.
- On each original waveform compare the maximum absolute first
  difference within ±2 ms of each listed click to both ±25 ms controls
  (full windows only). No amplitude-based reassignment. Flagging
  influential edits for blind review does not adjudicate them.

### Additional screens fixed for this public replay

These go beyond the earlier local scores. Before rerunning on the branch,
check the following [known faults](../../tools/known-faults.md).

* First remove disputed W rows **from the streams**, then rebuild
  training, windows and outcomes. In S19A union the W-on-both-tag pairs
  in [#3074](../../tools/coda-pairs.md) with [#1806's rule](../after-overlap/plan.md)
  for the same date. Match equal click counts with each gap within
  2 ms. For each tag pair use the most frequent onset offset rounded
  to whole seconds, ties by first occurrence. Flag W on both sides
  if within 1.5 s of the mode or fewer than five pairs support it.
  In May apply that rule per pair of clips on different tags of the
  same date, including the three screen-only sheets (Note 6).
* As a stronger check also remove both rows of every original W/C
  pair in one recording sharing any click within 2 ms, and the two
  reported echo pairs on sw061b (zero-based rows 899–902 in
  [#2524](../../theories/current/second-voice.md#what-is-wrong-in-the-table)).
  Report 2 and 3 s gains for the four groups after each screen.
  These checks use hindsight and restrict the estimand. Cross-tag
  conflicts, clipping, rough clocks, missed surface calls, pooled C
  labels and possible dependence of Focal on loudness all preclude
  interpreting an anonymous W forecast as evidence about a listener.
* At 3 s omit each scored S19A day in turn including from later
  training. At fixed issue times remove later clicks and check identical
  features. A new start at the issue time must cancel that forecast.
  The pressure, movement, other animals and common dive phase have not
  been held fixed.

## Replay contract

From the repository root the completed submission will expose
`python3 -IB experiments/return-horizon/replay.py --data "$DATA" --out "$OUT"`.
Use a fresh external output directory. Pin the source tables, recordings
and reused readers. Release only summary counts and numerical witnesses.
Compare eligibility independently with the published readers and check
the fitted forecasts in R. Keep private recordings, intermediate tables
and the listening key out of the submission. Record any further departures
from this plan with their reasons.

## Review follow-up, 27 December 2026

After the first public results, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3814#issuecomment-8123614007)
independently recovered 923 decisions and the eight three-second Self
and Activity losses. On a 0.1 s and quarter-weight search, removing
sw143a clip 7 raised the four-group Self gain to at least 0.0073.
Our original omission table covered only the May Shape comparison.
This is a post-score sensitivity check. Keep the full-sample decision.

Remove the clip **only from evaluation**. Leave all five earlier-only
fits, time boundaries, coverage rules and groups intact. Reoptimize
against Self and Activity on the exact states, then score each feasible
rule again after restoring the clip, without changing its weights.
Also repeat the Self comparison separately after removing each of the
ten scored S19A dates, each of the 13 May clips with eligible decisions
(including clip 7), and each of the 52 individual 2016 decisions in
calendar row order (one-based). The four May clips with no decisions
have no effect on this fixed table. An omitted early date still trains
later forecasts here, unlike the three-second refits above. If a
removal clears 0.005, check it on just the 151 deadlines 0, 0.1, …,
15 s, still allowing any probability blend and distribution over
deadlines. This isolates the time restriction. No change to the
earlier detection, training or stopping rules.
