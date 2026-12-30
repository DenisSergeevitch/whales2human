# Do two gains on March 19 use the same pressure samples?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

[T-3127](../../theories/failed/paired-reversal-overlap.md) checked rotation
within a forecast. On the same 19 and 31 March and 1 April 2015 encounters,
I predict that removing just the March 19 [previous-ending](../../theories/current/paired-previous.md)
scores whose **future endpoint samples** enter the [four-second ascent](../../theories/failed/call-influence.md)
follow-up will erase the equal-date advantage over prior motion. A positive
remainder would distinguish a second source of gain on that day.

The [listener guide](../../theories/current/listener-summary.md) counts
shared dates. [T-3678](../call-influence/plan.md) expressly left shared
pressure outside its single-call deletions. The alternative here is
different marks on the same day measuring separate movements. Compare
dropping the very same anchors alone. This is a fixed-score diagnostic,
not a refit or a forecast using later annotations. A common portion of
pressure need not drive either score. Keep Brier and distance errors separate.

## Frozen inputs and split

Read the published verdicts, including March 19 line examples, before
planning. No new outcomes or reservations. Keep every view (including S01,
other tags and reannotations) together by date as in the original two-date
training, one-date test. All dates spent, whales may recur. No biological
effect size, independent replication or progress check can be resolved.
This audit resolves which physical measurements count more than once.
The [data thread](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs including #3918, #3937, #3975 and #4046 supply no separate
test of this cross-study removal. No use of their outcomes.

* DSWP recordings via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  aab40e2, link only, SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
* Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0,
  pressure **locators** only. Inherit the published zero additional
  pressure exclusions from [T-2941](../../theories/failed/paired-calibration.md),
  T-2954 and [T-3636](../../theories/failed/paired-rowreset.md).
  No MAT values read, no new movement labels. Verify the 68 current keys
  in [T-3678 deletions](../call-influence/results/deletions.csv),
  SHA256 b56b8a6d648ddd7079108c95c9027d68a4cd4be7d1f90a664c38a7fd8e5ce57c.
  Stop on mismatch with those keys, published counts or March 19 recent lines.

## Reconstruct the panels

Copy [T-2954](../paired-previous-plan.md) and [T-3636](../paired-rowreset-plan.md).
In date order use 078a/c, 090a/b, 091a/b. Native tag two minus one
offsets −2466.838, −1449.715, −2000.202 s. Use all records on each tag
(drop sw, header line 1), decimal TsTo through TsTo plus the first
nClicks−1 ICIs. Require equal counts 3–41 and positive gaps matching
within .002000000001 s each. Mark both opposing wearer matches disputed
even off clock. For all roles require both endpoint residuals within
.5 s, then degree one both ways. Each tag must have a wearer credit.
A is Focal 1.0 and Whale 1, B Focal 0.0 and nonblank Whale other than 1.
Keep A/B in either direction, neither disputed, five clicks.

Issue t=floor(10 × (B end+1 s)), 10 Hz zero-based. Wear intervals
in seconds [0,35538), [0,36143), [0,36851), [0,32423), [0,31504),
[5373,29500) respectively. Mask 078c tick 163460 and 091a tick 64320.
Check coverage in those bounds. Inherit faults/end repairs, including
the early depth faults and 078a at 3999.1 s. No angles. As in the
[skip correction](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off),
S19A and pressure share local time. No S429C shift. Flag any matched
cases after the 078c skip or before the 091a skip as uncertain for
between-tag alignment. A shared tag tick remains the same sample.
Focal labels may reflect loudness, overlapping annotations may share
clicks, and an echo can be misassigned. Local roles do not verify
individuals, direct paths, hearing, attachment, clock drift or filter
delay. No silence inferred. Linkage uses retrospective information.

* Reversal R, T-2941 and T-2954. Both tags agree on d>c for gaps a,b,c,d.
  Coverage B [t−199,t+50] inclusive. The event is opposite displacement
  signs in the preceding and following five seconds, each last minus
  first 10-tick median. Inherit nonzero displacements for the two prior
  blocks. Prior risk uses last magnitude <.5 m or change of sign.
  T-2954 corrects that risk only for a recent predecessor. Sort within B
  by B start then B line, no wrap. Both starts strictly advance by at
  most 10 s and both previous ends are at or before current starts.
* Ascent U, T-3636 rule 2729 as audited in T-3678. Both tags agree on
  all b>a, d>c, b+c>a+d, b+d>a+c. Require a previous such pair in
  the same direction with both ends 0–60 s before respective starts
  (latest B end then smallest B line, before thinning). Same B coverage
  plus A [s−99,s], s=floor(10 × (A start−1 s)). Within B take earliest t
  then at least 50 ticks after last kept, ties by smaller B line.
  Sum positive upward steps between consecutive 10-tick medians from
  [t−9,t] through [t+31,t+40]. Comparator extends B's prior speed.

## Comparisons

Exact target means same B tag, issue tick, outcome function and horizon.
Count unique targets across the two R studies and U. For each R versus
all U on its date report nested counts by day and recent status. Count
same B and t, any shared **future** value input (R offsets 1–10 or
41–50 versus U 1–40, inclusive), overlapping future spans (R 1–50),
and any shared same-B target inputs including the past (add R −49…−40
and −9…0, U −9…0). Report date-only remainder separately. Compare the
physical join with U moved ±600 ticks on its own tag preserving spacing.
These are artificial locators, no new scores. List March 19 witnesses.

Keep membership fixed. Repeat future-input overlap shifting the entire
U panel by each integer −5…+5 ticks relative to R (half-second timing
stress from T-2954, not a calibrated error). Report always and ever
covered, also allowing independent shifts of R and U by up to 5 ticks
each, i.e. relative −10…+10 per pair. Shared annotation errors cancel
for the same anchor. Also recheck links with .10 s endpoint tolerance
and report parent anchors lost, no rescoring. Wrong-clock control uses
both original offsets plus and minus 60 s applied separately per pair.

Use T-2954's published date Brier means (movement minus previous ending):
.190905−.175436, .080711−.081220, .000744−.001183. The three recent
March 19 scores (B lines 1482, 1334, 1335) had identical predictions
and no events. Others there tie. After deleting k of these three and
n total March 19 cases, multiply the first difference by
2(3−k)/(6−n), leave other days fixed and average equally. Empty day
is inconclusive. Propagate ±.000001 per printed difference.
Report also each single date omission from the original, dropping
only identical anchors and each common shift. No inference on the
other days' individual losses. Independently recount by explicit tick
sets and the published U keys, test touching boundaries and different
tags. Retain the parent verdicts even if the diagnostic changes sign.

Run from root with Python 3.11+ and the pinned CSV outside the tree:
`python3 -I experiments/shared-pressure/audit.py RETAG_CSV`.
