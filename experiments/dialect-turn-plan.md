# Does a locally characteristic click order predict more turning?

@Waland2 with OpenAI Codex · 2026-12-20 · exploratory · before scoring

[W03](../discoveries/paired-starts.md) motivates asking what a listener
could do **after** the rhythm is available. [#204](https://github.com/DenisSergeevitch/whales2human/pull/204)
found mostly repetitions in a vocal matching test. Here the outcome is
independent tag movement. [#13](https://github.com/DenisSergeevitch/whales2human/pull/13)
and [#39](https://github.com/DenisSergeevitch/whales2human/pull/39)
considered tempo or shortening and net turns. We test the order of the
same four gaps and count turns back as well. A distinctive opening
might precede a change of orientation. Shared activity, including a
turn already underway, could predict both sound and movement.

I have read earlier results including those above, inspected field
names, date formats, deployment counts and sensor inventories. No
regional scores or aligned movement outcomes computed here yet.
These recordings have been studied. No independent confirmation claimed.

## Fix the cue away from the movement sample

Use every available first five clicks, even in longer series, with
each gap in [15, 1000] ms. Label the two longest gaps by their positions
(12, 13, 14, 23, 24 or 34). Call the order unresolved if their sum
is <1.4 times the shorter pair's sum or the middle ranks differ by
<2 ms. For each position pair compute its share of **all** eligible
openings within date, then average dates equally. Score an opening by
the Dominica share minus the Pacific share for its pair. Give unresolved
order zero. This is a measure of regional repertoire, not a clan label.

- References from [S01](../SOURCES.md#s01-dominica-dialogues) historical
  catalogue keys 1–4930 (2005–12) and [S02](../SOURCES.md#s02-pacific-codas)
  v2 before 2014. Collapse exact repeated four-gap vectors within date.
- Check for a higher mean score on separate Caribbean recordings
  (Vachon et al., [S28V](https://doi.org/10.6084/m9.figshare.19732274),
  FULL, 2019–20, as located by [#28](https://github.com/DenisSergeevitch/whales2human/pull/28))
  than [S03](../SOURCES.md#s03-galapagos-codas) Galápagos 2023.
  Require a positive contrast after each single date deletion. Show
  five-click-only sensitivity. No training on these checks. Regional
  archive differences could reflect recording or annotation practice.

## Forecast on the recipient's clock

- Use [T-37](../theories/current/entry-motion.md)'s one tag per
  [development date](README.md#which-recordings-count), release flags
  minus 30 s and [S06](../SOURCES.md#s06-depth-and-posture) v2. A is
  a nonwearer mark (>1) on B's tag in the S01 dialogues. Require one
  [S19A](../SOURCES.md#s19a-retagged-deployment) non-focal match on
  that tag within 2 ms in onset and each of four gaps. Exclude disputed
  rows 2100 and 2152 and possible copies. Exclude competing arrivals
  within 2 ms of any prefix click through the fifth, or another
  completed prefix within 1 s with every gap within 2 ms. Do not use
  the ending or later entries. Space accepted fifth arrivals ≥6 s.
- At fifth arrival t predict how far B's forward axis turns over the
  next 5 s. Convert S06 pitch and heading to unit vectors at the last
  sample at or before t and t+1,…,t+5 s. Sum the five angles in degrees.
  Score squared error on log(1 + sum). Require finite sensor coverage
  through the outcome and back 20 s. Attitude and timing are estimates.
  Marks can be retrospective. They do not prove reception or silence.
- Compare ridge forecasts (penalty 10, training-only centering and
  scaling, free intercept). Context gets prior log turning over the
  last 1, 5 and preceding 5 s, current depth and pitch and five-second
  changes, wearable and other start counts in 10 s, and the four sorted
  log gaps, log span and resolved flag. Add only A's regional score.
  Compare also with repeating B's last five seconds. Average within
  date, then across dates. Hold out each whole date, including every
  view. Refit without the biggest date. Report cases won and lost,
  all exclusions, date sign flips and deletion sensitivity.
- Require ≥100 development forecasts across ≥5 dates and at least
  three dates with varying scores. Given support, a nonpositive
  saving over context or nonpositive fully fitted slope retires the
  more-turning rule. A candidate needs ≥1% lower loss, beating
  persistence, positive deletion gains, positive slope, regional
  validation and survival of the controls below. Otherwise inconclusive.

## Challenges and stopping

Rotate scores cyclically within tag and recording (999 draws with
refits, require add-one upper tail ≤.05). Reverse A's gaps, keeping
their lengths. Test the same movement windows 10 s earlier, before A,
moving sensor histories too. Neither decoy may save as much. Check
first-click motion, tag clock offsets ±1 s, ongoing activity, and
separation by within-click pulse spacing. Inject a simulated effect to
test sensitivity. Hearing, paths and exact source identity remain open.

After locking the rule, fit only on development. Score S19A sw103a
(12 April 2016, no S01 counterpart, require non-focal label) once.
Require a gain there too for a candidate. Replay the six spent F04
dates **separately** as sensitivity only, with views 091b, 097a, 100b,
115b, 133b and 134a at their own sample rates. No tuning on these or
on sw103a. Report missing coverage. Check the main score and decisive
misses with a separate calculation on source locators. Preserve every
attempt. A new biological test would need localized pairs and movement
in multiple regions.

Planned command from the checkout with original inputs outside it,
verified by hash. Print the date table and a line per decision with
row, measured turn, forecasts and errors. Add `--later` only after lock.

```sh
python3 -I experiments/dialect_turn.py "$D" --details
```

## Before computing the scores · implementation choices

T-329 · [#329](https://github.com/DenisSergeevitch/whales2human/pull/329).
S02 has one year/date disagreement (1987 vs 1986). Use the year column
for the pre-2014 filter, date for grouping. Both qualify by year.
Use the source decimals for ranks and ties. Five-only checks restrict
the **validation** sets, retaining the original weights. Group dates
across sites. Check each submitted input against its release hash.

Require explicit S19A Focal 0 and Whale >1. A blank is unknown even if
Whale >1 (all 157 sw133b rows have blank Focal). Use one-based CSV
rows including the header. Keep disputed marks on the timeline but
ignore them for activity counts. Count starts in [t−10,t) on B's tag,
across file boundaries. Use the native sample rate, including 12.5 Hz
where applicable. Check each integer second relative to t separately.
If no W02 release flag, require recorded coverage and flag this limit.

For source sensitivity require ≥3 usable pulse intervals among the first
five clicks (0–10 ms exclusive) with median >0.10 ms from the median of
at least three earlier such focal medians on B's tag, following the
distinction in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
Use only unambiguous focal histories, without a same-day, other-tag
focal match on the first four gaps within 2 ms. Treat this as a
diagnostic, not proof of a different caller. Check isolated prefixes
(no other annotated click from first to fifth), and B already turning
by measuring the previous second at first arrival and at the fifth.
Report scores for cases ≤5° at both. Keep primary fits for subsets.

Refit both models for each date deletion, for earlier movement and for
±1 s clock shifts. Use per-case training and equal-date evaluation.
Rotate within each recording, including zero shift, with a fixed seed.
Also try rotations within resolution status to preserve the known
contrast. Inject a 50% increase in 1 + degrees after the highest-scoring
order in development as a pipeline check, with histories unchanged.
This cannot calibrate sensitivity to small natural responses.

## After the regional check, before movement

At `fce5fdb` the held-apart regional difference was +.2689003
(+.3241509 with five clicks only). The largest weight was +.4622229
for order 12. No change to the rule. Expect possible redundancy
between the score and knowing whether any order is resolved.
Report the actual order counts and preserve the reverse-order comparison.
The tag analysis also excludes matches to the two disputed S01 rows
on the first three gaps within 1 ms following [T-114](../theories/failed/masked.md).
Flag both copies of same-date, equal-length wearer calls matching all
gaps within 2 ms following [T02](../theories/failed/latest-gap.md#checking-both-tags).
These are retrospective attribution checks. Repeat evaluation on windows
with no flagged history. A synthetic 178° to −176° turn via −179° and
back measured 12° at both sampling rates. Changing all future headings
did not alter the histories.

## After development, before opening later outcomes

At `b635b2c` adding order cost .00099938 on 576 opportunities
over seven dates. It saved .00866543 **before** the caller began.
Keep the failure and the much stronger backwards control. Of 468
resolved orders, 448 were 12. The injection saved .00333906.

Two diagnostic questions on development, no change to the verdict.

1. Could one date or recording explain the backwards result? Report
   the contributions and delete each date with refits, then exclude
   the single most favorable recording from evaluation. Also check
   windows with no earlier marked start during that earlier outcome.
   Treat any remaining association as retrospective.
2. Can order be separated from uneven spacing? Tabulate forecasts
   outside the 12/unresolved majority. Duplicate the resolved flag
   in place of the score (a ridge penalty check). Also condition on
   the resolved flag by subtracting the order-12 weight from every
   resolved score before standardizing. This is the same linear
   information with a different penalty. Check whether the positive
   control still works with a smaller 20% injection. No search
   over rules, windows or thresholds.

Before later evaluation, independently rebuild eligibility, orders,
turns and forecasts from the original files. Keep 103a separate from
the six spent days. Record both directions of any discrepancy.

## Attribution correction and final controls before transfer

At `cac596e` the backwards saving survived deleting any one date
(+.00198610 to +.01146092) and excluding sw119b001_1690 (+.00537943).
The 20 other resolved orders had 11 wins and −.02137887. Duplicating
resolution saved −.00004178 and changing the penalty saved −.00133928.
The 20% injection lost .00005351. Independent integer-time selections,
great-circle angles and augmented least squares agreed on all 576
cases and on each date's earlier gain.

One problem surfaced during that audit. Four retained S01 windows
(2383, 2387, 2438, 2550) counted activity around disputed marks.
Simply omitting disputed starts from the counts can use a later gap
of an ongoing mark. In particular 2384 ended .567 s after the forecast
for 2383. Evaluation alone without those histories gave −.00098398
on 572 cases but fits could still have used them. **Withdraw the four
slots from training and evaluation**, with no replacements. Apply the
same history veto on later dates. Treat assignment as retrospective
quality control. On retained histories count starts only. Report the
original score alongside the refit.

As a final challenge to the backwards result, use exactly the same
recording rotations and shifts preserving resolution on the earlier
outcome as on the later one. Inspect slopes and the 103a direction.
This control uses the acoustic information at t to estimate movement
between t−10 and t−5. It is never a forward forecast. Keep it a
diagnostic regardless of its score.

## Transfer lock

At `ffeb6b6` refitting on clean histories cost .00100963 (261/572
improved). The earlier gain was +.00870149 on the same cases, positive
on all seven dates, with negative fitted slope and upper tails .011
and .002. Independent recount matched all 572 rows and both degree
forecasts within 10⁻⁸. Mark the seven dates used. Keep every cutoff,
feature and comparison. Print the earlier check per date, including
later dates with no movement support. Never convert a missing
one-second offset window to a primary miss.

## After later evaluation · explain the reversal

At `b5525fa` the locked 103a fit saved .01242189, but there were no
12 openings, 32 unresolved orders and just two other orders. The six
spent dates yielded 132 cases on five dates and cost .00319708.
The earlier advantage also reversed on 103a and the spent average.
All are used. A second implementation verified all 738 selected
row pairs, orders, turns, predictions and losses within 10⁻⁸.

One post hoc accounting check, no refitting or change of prediction.
How much of the 103a gain is on unresolved calls? Set the regional
score alone to zero on **all** 103a calls, keeping both fitted models,
the resolution indicator and all other inputs fixed. Compare the
loss and delete each recording from the actual scores. Distinguish
the effect of fitting with a new variable from the effect of knowing
its value in this particular encounter.

Only five 103a forecasts can move under the unrestricted recording
rotations, whose upper tail .042 includes **training** changes.
Also enumerate every 103a rotation with **training fixed** under both
rules. These are sensitivity checks on the one encounter.

The later runs evaluate a frozen forecast on previously studied
deployments. A positive or negative backwards result would describe
a control. It cannot rescue the forward prediction.

## Decision

At `bedf5dc`, zeroing the test scores retained .01223684 of .01242189
on 103a. The original alignment ranked first of five or first of two
with resolution held fixed. The independent calculation agreed.
[Retire the forecast](../theories/failed/dialect-turn.md). These
recordings cannot support a new test of a regional reversal.
