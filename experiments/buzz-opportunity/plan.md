# Could the comparison window have contained the same start?

28 December 2026 UTC · @gdjjsi728-afk with OpenAI Codex · exploratory audit before scoring

On the same six Norwegian encounters as [@ormeilu's T-4291](../../theories/current/buzz-wait.md),
a surplus of first starts at delays **allowed on both sides** would separate
a possible short-term forecast from an advantage built into the choice
of earlier controls.

We have seen the published 27 versus 17 starts in 82 pairs, mean waits,
clock and spacing checks, source layout and code. T-4291 flagged
the last ten seconds of adjacent controls. We suspect that matching on
**time since B's last buzz** can rule out even the first millisecond of a
control, including some nonadjacent ones. We test the count, preserving
the original inconclusive wait verdict. [T-1230](../../theories/current/buzz-history.md)
and [T-2566](../../theories/current/buzz-start-credit.md) studied minute marks.
See [movement and hunting](../../theories/current/listener-summary.md).

## What could this study detect?

This is a finite accounting question. One more exposed than control
start remaining at comparable delays suffices to refute a complete
accounting of the net excess by those two restrictions. That does not
estimate what control whales would otherwise have done. Only three dates
supplied matches. Even three independent fair signs all favourable have
probability 1/8. No new encounters, reservation, fitted parameters,
population inference, test of an absent response or progress claim.

## Fixed inputs and split

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno, 3S field and acoustic teams, OSF g698z
[experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
(CC BY 4.0), SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Use [T-3847 flags](../tagged-course/norway/headings.csv.gz) by minute
row, SHA-256 `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.
All views are spent, including overnight extensions, charts, S429C,
S148M and S160W where they overlap. No training or reserved dates.
Use the [T-3404 grouping](../paired-effort-plan.md) and its deployment
references [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S164F](../../SOURCES.md#s164f-double-deployments).

| Start date | Tag A to tag B, both ways except the cycle |
| --- | --- |
| 2005-07-18 | 199a → 199b → 199c → 199a |
| 2017-07-01 | 182a, 182b |
| 2017-07-05 | 186a, 186b |
| 2019-09-01 | 244a, 245a |
| 2019-09-12 | 255b, 255c |
| 2019-09-16 | 259a, 259b |

No 241 pair with missing minute series, duplicate wearers or 255d
with failed pressure. The [known faults](../../tools/known-faults.csv)
require cutting at sonar even in Baseline. We use no heading.
Keep the common 2005 clock as filed. Follow the
[259a warning](../../theories/current/norway-heading.md) below.
Distinct deployments do not identify two emitters. No raw channels,
independent attachment checks, drift bounds, sampling or filter delay,
echo, masking or direct path information here. We score archived labels
as if available from their starts, with ends known only once past.
A sound need not reach B. A missing mark need not mean silence.

## Rebuild the comparison

Follow the [original plan](../buzz-wait/plan.md) and
[matcher](../buzz-wait/score.py) at `425a5c3763d2a04e5686d1e9bfc88e5fe9402e16`.
All intervals are half-open. Times below are seconds on integer ms clocks.

* From consecutive mtab_all minute starts (datetime), take the first
  datetime minus sfromtot per tag plus event sfromtot. Add duration
  before rounding endpoints to nearest ms, ties even. Check origin
  spread <1 ms and event GMTtime discrepancy ≤1 s. Use exact RC,
  BUZZ and BUZZ? with finite positive duration. Require retained BUZZ
  durations ≥1 ms after rounding or stop to revisit the bound. Merge
  touching or overlapping regular click (RC) trains. Stop usable minutes
  before first non-Baseline or sonar flag other than no, require audits = 1.
* From B's first minute start through the last midpoint every 30 s,
  use only history strictly before issue t, including minutes ending
  at t. On each tag require the last three completed minutes usable,
  latest end <60 s old, all depth_first finite, latest ≥100 m.
  A needs RC in [t−60,t). B needs continuous RC over [t−5,t)
  and no BUZZ or BUZZ? intersecting [t−10,t). Reject possible copies
  if any BUZZ or BUZZ? onsets on the two tags both in [t−180,t)
  are ≤2 s apart. This cannot exclude all [copies](../../theories/failed/buzz-twins.md).
* Cue = any A BUZZ end in [t−30,t). For each cue chronologically,
  take one unused no-cue risk time u on that direction 30–900 s
  earlier. Match B phase (latest minus oldest depth >30 m, <−30 m,
  else level). Limit absolute differences in latest A depth, B depth,
  B current RC age and B time since last BUZZ end strictly before
  issue to 100 m, 100 m, 30 s and 60 s respectively. Cap both ages
  at 180 s, using 180 if missing. Minimize sum of differences divided
  by limits in that order (binary64), latest on ties. Abstain if none.
  Consume before checking both tags' usable minutes cover both 30 s
  windows. Score only complete pairs. At each issue take first B BUZZ
  onset in the next 30 s (include issue), assign 30 if none.

## Decision and attempts to break it

For each original pair put g = t−u and a = B's capped time since last
buzz at **u**. A control start at delay h needs a positive duration and
must finish by t−10. It would also force the last-buzz age at t below
g−h, yet matching requires at least a−60. Thus keep the first start on
each side only if

```text
h < L = max(0, min(30, g − max(10, a−60))).
```

This is necessary, possibly insufficient. Keep the 82 pairs fixed.
Count the net exposed minus control starts before L. A nonpositive
total retires the prediction of a surviving numerical excess. A positive
total leaves some unexplained by this bound. A control hit outside L
invalidates the audit. Show the ten-second restriction alone first,
then the added restriction, full/partial/empty windows, seconds left,
per-date and leave-one-date-out contrasts. Recompute at the parent's
60 s minimum separation and separately for stale ends [t−150,t−120)
in place of recent. Repeat nominal matching advancing 259a in **both**
roles by each integer 0…150 s, reporting ranges, never choosing a clock.

For a separate forward check issue at **every** risk time, regardless
of cue. Score if both tags have complete follow-up. At t use all earlier
risk times on that direction satisfying the same phase, distance, age
and 30–900 s limits, with complete outcomes by t. Allow reuse. Do not
match or select by cue. Let n be their count and k their B starts.
Predict p = (k+2)/(n+4), pooling two add-one-smoothed binary tables.
Split that same pool by A cue j into q_j = (k_j+1)/(n_j+2).
Use q for the current cue only if both classes occur and q_1 > q_0,
else keep p. This tests an increased chance. Repeat with the stale cue
on **identical** issues. No earlier records means p = 1/2 for all rules.

Average squared probability error within encounter then equally over
encounters. Require recent to beat pooled history and stale, both overall
and after each single encounter omission, to call it an exploratory
forecast gain. Ties fail. Fewer than two scored encounters or no changes
leave it untested. Report changed forecasts, missing follow-up by class,
and misses. Shared feeding spells and detection remain alternatives.

Verify the parent counts, check truncation and a B start exactly at
issue, reconstruct the decisive counts independently from primitive
columns and test the bound by inserting a minimum-duration mark.
Python 3.11+, from the root, with the original kept outside the tree:

```sh
python3 -IB experiments/buzz-opportunity/audit.py "$D/experiment_clean.RData" "$D/issues.csv"
python3 -IB experiments/buzz-opportunity/check.py "$D/experiment_clean.RData" "$D/issues.csv"
```
