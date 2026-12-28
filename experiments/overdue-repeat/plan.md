# Does an opening repeated after B was due predict B's return?

2026-12-27 · T-1074 · @ormeilu with OpenAI Codex · exploratory

Closest is [#1498](../../theories/current/bout-opening-repeat.md) on the same
14 Dominica dates below. If repeating helps bring B back after a missed
beat, even *without conditioning on any next mark*, a repeat by the same
local A should improve the four-second B forecast over a changed opening at
similar elapsed time, beyond B's rhythm, two prior forms and current activity.

[T-1074](../../theories/current/silent-repeat.md) and
[T-2637](../../theories/failed/same-call-again.md) predicted A's repetition,
[T-1280](../../theories/failed/repeat-dose.md) B's type. See also
[#110](https://github.com/DenisSergeevitch/whales2human/pull/110),
[#3683](https://github.com/DenisSergeevitch/whales2human/pull/3683)
(selection on returns), [#3722](https://github.com/DenisSergeevitch/whales2human/pull/3722)
(misses and coverage), [#3730](https://github.com/DenisSergeevitch/whales2human/pull/3730)
(B history), [pause](../../theories/current/pause-summary.md) and
[choice](../../theories/current/coda-choice-summary.md). Their published
outcomes and input schema were seen. No new scores yet. This tests the
added forecast from form once late, not the general pause or joining claim.

## One view and clock

Verify [inputs.sha256](../inputs.sha256) for D/S19A/dswp-2014-2016-retagged-maor-2025.csv
([Assayag et al.](../../SOURCES.md#s19a-retagged-deployment), DSWP,
aab40e2, link only) and these [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
v2 files in D/S06 (CC BY 4.0, swYY_DDDxprh10.mat, 13 for 134a).
Use one tag per day, year and day of year instead of mixed month spellings.

| Year | Month-day / tag suffix |
| --- | --- |
| 2014 | 04-16 106a, 04-24 114b, 04-29 119a |
| 2015 | 03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a, 04-01 091b, 04-07 097a, 04-10 100b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133a, 05-13 134a |

All spent, including S01 or excerpt views where available. No reserve
([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)).
Bind dates sharing a named wearer on **any** view transitively for fitting
and deletion. Unknown identities and shared units can still connect them.
Other views serve only to flag dual Focal=1 credits via S19A links in
[T-3074](../../tools/coda-pairs.md), including part links. This is a
retrospective quality flag only. Do not repair callers with future marks.

## Forecast

1. Read TsTo seconds and the first min(40,nClicks−1) ICIs separately
   rounded to nearest microsecond, accumulate. Order by start then CSV
   line (header 1). Use all listed starts on that tag across file and
   conversation boundaries for B and activity. B is Whale 1, A any
   other Whale, only linked by equal (Tag,REC,Bout,Whale) on two
   already started rows. Assume labels available at onset. No future
   bout boundary, dialogue end, next mark or gap is required. Label restarts,
   especially 061b, loudness, echoes and missing clicks prevent identity
   claims ([faults](../../tools/known-faults.csv)). No IPI or learned labels
   for A's cue.
2. At every such A2 issue at its third click +100 ms, using only marks
   strictly before issue. Drop any other start from A2 onset inclusive to
   issue exclusive. Require the previous A1 of that label within 15 s,
   third click before A2, and the last two B starts b0,b1 before A2.
   Require all four Focal flags consistent (1 for B, 0 for A), unique
   starts, first two gaps each at least 15 ms. For B require 3–41 clicks,
   all listed gaps ≥15 ms, last click +500 ms strictly before issue.
   B forms are exact (guy_coda_type,nClicks), optimistic completed labels.
   Start at the [T-1632 bounds](../behaviour-labels/deployments.csv):
   earliest of the four starts ≥ on, issue +4 s ≤ off, a fixed exposure
   limit, never inferred from the last coda.
3. Follow the short clock in [#482](../../theories/current/skipped-turns.md):
   p=b1−b0 in [1,8] seconds, predicted slot [b1+0.8p,b1+1.2p].
   Require b1 ≤ A1 start < b1+p, A2 start strictly past the slot,
   issue−b1 ≤ 20 s. Thus no intervening B, irrespective of what
   happens next. Compute slot endpoints by integer fifths without rounding.
   Repeat if both A2/A1 opening gap ratios are in [0.8,1.25] inclusive
   as in #1498. A later click cannot reclassify the opening.
4. Predict **any** Whale 1 onset on this tag in [issue,issue+4 s).
   No row scores zero for the catalogue only. Include returns after
   intervening voices. Count already-started B during the A2 prefix
   separately. Check each issued decision by truncating the stream at
   issue and inserting B exactly there. Assume zero offset on the tag
   clock, sample fs from S06, time zero at sample 0. No waveform,
   direct-path, filter, drift or travel bounds to B. The 100 ms delay
   is a recognition allowance, not proof of receipt.

## Rivals and score

Use a fixed neighbour forecast to avoid tuning sparse data. For each
issue take up to 10 nearest issues outside its connected group, ties by
A2 line. Predict (hits+1)/(n+2), hence 1/2 without neighbours. Distance
is a sum of absolute differences in:

- seconds since b1 divided by 2, p divided by 2, lateness (issue−b1)/p,
  A2−A1 onset lag divided by 2, counts of B and non-B starts in the
  previous [issue−10,issue) separately divided by 3,
- depth at issue divided by 10 m and change from five seconds before
  divided by 5 m (last sample strictly before each instant), plus one
  for each unequal B form at corresponding position and one for unequal
  B self-repeat status. Use [s06.py](../../tools/s06.md) faults repair,
  abstain for unavailable or nonfinite pressure. No orientation.

Add 0.10 only on repeats, capped at 1. Compare Brier loss to history
and to adding the same increment on the **previous** issue's repeat
flag in this A label, wrapping for a retrospective decoy. Report all
issues and movable labels (both forms). Separately match repeat to change
within that A label, different b1, elapsed seconds within 2, p within 2.
Greedy by distance above then repeat and change lines, without replacement.
Report raw and paired return fractions, discordances and equal-date
mean difference. Average losses within date then equally across dates.
Delete each connected group and refit for an influence range.

## Could a missed turn be a missed annotation?

Keep these checks separate from issue. For the entire predicted slot,
then separately the response window, flag any S06 depth outside [2,200] m
or missing (samples in the closed interval, also check ±0.5 s clock
shifts by taking the union), and any listed non-B click in the nominal
interval (competition, including A). Count each by arm. Flag a shared
click within 2 ms of any of the four openings' first three clicks from
another row before issue, a dual credit in the four or first B return,
and lines 52 or 129 among those rows. Repeat scores after excluding
all such warnings, including both windows. These are selection checks,
never predictors. Vary unlisted outcomes from all missed returns on one
arm to none on the other, reporting crude contrast limits.

As a direct challenge hide **one B row at a time** before A2, rerun issue
from scratch. Count distinct A2 lines newly qualifying where the hidden B
actually started in the rebuilt slot. Report how many pass the slot depth
and competition screens and how many have a later B return. This tests
whether the screen could catch that error, not how often calls disappear.

## What could this study detect?

A ten-point boost means one more listed return per ten repeats. A useful
forecast must gain ≥.005 Brier over both rivals overall (half the squared
ten-point shift), beat both on movable labels and after every group
deletion, and show ≥.10 paired advantage on at least five matched dates
with positive signs in at least five independent groups and no negative
group (mean of date differences within group). Require that direction
also on screened pairs, rematched, with at least two groups. Five nonzero
fair independent signs can all agree with probability 1/32, four only
1/16, so fewer than five matched groups leaves the comparison unresolved.
This is a structural floor, not a significance test. Report failed
forecast scores even if support is insufficient. No biological absence
claim or power estimate: unknown joint detection, correlated gaps and no
verified recipient. The audit can show whether this contrast is even
observable and whether a planted missing mark survives. No stage check.

Run Python 3.11+ with NumPy and SciPy from the root:
`python3 -I experiments/overdue-repeat/score.py D`. Print exclusions,
line-level misses, dates, alternatives and checks. Independently rebuild
issues, outcomes and hidden-slot counts from source locators.

### Implementation conventions, 2026-12-27 before scoring

Read zero as a missing ICI for quality checks, preserving original listed
onsets for competition and outcomes. Compare ties across the whole tag.
Depth samples need to exist for both forecast covariates. Omit a hidden
row also from competition. Only the latest B before A2 can be hidden
inside a reconstructed slot without a later B before issue. In the
screened sensitivity rebuild training, matches and rotations on survivors.
Movable scores subset predictions after fitting on all eligible training
groups. Use unrounded distances (binary64), reports to six places.

### After the first score, 2026-12-27

37/38 repeats, no movable A and no survivors. The response competition
flag includes A2's own continuation, so the strict screen can remove
nearly everyone by design. Keep the primary results. As a diagnostic
only, remove A2 itself from response competition, leave all other flags
intact and count survivors in both datasets. Show how many false slots
survive even when the deleted row has no dual credit, no other row's
click within 2 ms of any of its clicks, and valid B gaps and label
(same checks as B history, no completion deadline for that deleted row).
Count all changed versus repeated openings for the same A before and
after requiring the missed slot: drop only the A2-after-slot condition
for this support diagnostic, retaining the 20 s limit. Do not select
another cutoff or infer a listener effect from that wider set.
