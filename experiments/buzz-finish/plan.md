# Does a finished minute give B a finished buzz?

28 December 2026 · @ormeilu with OpenAI Codex · T-339 exploratory audit

[T-339](../../theories/failed/buzz-copy.md) found a 2.65 percentage
point adjusted excess of B starts after an A start but no clear leader.
On those same seven groups, [#2352](../buzz-lag-coverage/README.md)
checked start-to-start lags on the three older groups. A recorded B
start **before the end of the A buzz** despite being in B's next minute
would distinguish a still-running cue from an already completed one.
We can now check 2019 too via [#3375](../../theories/current/buzz-key.md).
[Minute-order ambiguity](../../theories/current/buzz-leads.md) alone
cannot tell us how much the actual durations matter.

I read these outcomes, the parent and repair code, the
[listener guide](../../theories/current/listener-summary.md), the log,
open drafts and #1062. I checked input hashes, schemas and deployment
availability, not paired finish margins. No fresh groups, model fitting
or reserved outcomes. This audit can bound how much of an existing
minute contrast depends on temporal ambiguity. It cannot pass a
listener check or interpret an absent response.

## Rebuild the comparison

Use every ordered pair within each listed group. Bind overnight
extensions and all releases of a tag to that group. Dates give first
overlap, with 254a starting the previous day. No claim of independent
animals across dates.

| overlap | tags (swYY_ prefix) | views |
| --- | --- | --- |
| 2005-07-18 | 199a/b/c | S148M and S2648R |
| 2017-07-01 | 182a/b | same |
| 2017-07-05 | 186a/b | same |
| 2019-08-29 | 241a/b | S160W and S2648R |
| 2019-09-02 | 244a, 245a | same |
| 2019-09-12 | 254a, 255b/c/d | same |
| 2019-09-16 | 259a/b | same |

As in [the plan](../buzz-copy-plan.md), 255d is A only (pressure
failure). Keep 254a in the arithmetic replay but show omission of
all 254a pairs separately, as it belonged to a different experiment
([T-401](../../theories/failed/norway-pair-separation.md)). No duplicate
255a, other tags, heading, modeled states or blackfish fields. Baseline
is the original analysis mask. It permits prior or incidental sonar,
particularly in 2005. No undisturbed subset claim.

Read as data only, SHA-256 before parsing. Use the existing #3107
standard-library reader for the two mtab files.

* Isojunno and 2005/3S teams, [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  (CC BY 4.0), Manuscript_mtab_etab.Rd
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Tag_ID, Start_UTC, nBUZZ > 0, Session exactly Baseline.
* Wensveen et al. and 3S-2019-OPS, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  (link only), Supplementary_data.Rdata
  `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  ind, datetime, BUZZ_pres, fitBool_baseline true.
* Primary marks restore the [#2964](../buzz-marks/README.md) zeros
  using [#3375's reference](../buzz-key/reference.csv)
  `e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61`.
  Set positive for add_starts_per_row > 0 on inclusive one-based mtab
  positions, including histories. Recount original flags to reproduce
  11,795 targets, 881 double positives and RD rounding to 2.65 points.
  Also rerun original with affected dives removed from baseline on
  244a and 255b. Use #2964's maximal runs with depth_first not <15 m
  (including missing) containing at least five restored minutes.
* Burslem, Miller, Isojunno and acoustic teams,
  [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1,
  [#3107 extract](../dc-blackfish-audit/extract/README.md), CC BY 4.0,
  s2648r_audit_rc_buzz.csv.gz
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
  Keep every BUZZ including repeats. For earlier tags use sfromtot
  plus that tag's unique S148M Start_UTC minus sfromtot, never attachment
  time (errors of 7200, 282 and −5 seconds). For 2019 use GMTtime per
  #3375. Round each field separately to nearest ms, ties to even.
  Add duration to start. Flag missing starts, abstain on invalid
  durations (missing or nonpositive) in selected cue minutes.

At each B boundary u, take the sole A minute beginning in (u−120,u−60]
seconds. Check 60 s cadence exactly, stop on a gap. All bins are
half-open. Count exclusions in order: fewer than two earlier B rows,
missing B flags in those two or target or missing B depth_first now or
one minute ago, absent A minute, unknown A flag, any of these four
minutes outside baseline. Show follow-up losses by A flag separately
after known baseline histories and current depth but before requiring
a known baseline target. No assumption of silence. The target is any
B start in [u,u+60), against no listed start. Only known marks count.
This is retrospective. No assumption of live annotation availability.

Within each direction, stratify by the two B history bits, B depth ≥20 m
and depth change (>10 m, <−10 m or other). With n1 and n0 A-marked
and unmarked rows, weight each difference of B start rates by
n1 n0/(n1+n0). Divide by summed weights, skipping zero weights. Retain
dates with ≥100 targets and ≥10 per arm. As a shared-dive check split
strata again by A depth_first ≥20 m in its cue minute, omitting
unknown A depth and 255d. As negative timing control use A one whole
minute earlier (u−180,u−120], repeating all gates with this A.
A residual association can reflect shared prey and persistent hunting.

## Can timing account for the excess?

Freeze native assignments. On every double positive require the exact
nBUZZ count on both older minutes, or at least one event on each
2019 minute (binary). Do not assign a single producer when there
are multiple marks. Let b be the **first** listed target onset and
e the **latest** end of all buzzes starting in the cue minute.
The relevant margins are u−e (completion available at issue) and
b−e (order). Also report b minus **earliest** end so an earlier
completed series is not mistaken for one still underway. Negative
means before, positive after, zero unresolved. A negative b−e
refutes guaranteed completion on the nominal tables. A negative
even against the earliest end rules out any completed series in
that minute as a predecessor. A missed annotation can defeat either
reading. Report mismatches separately, never discard them from RD.

Stress relative clock error in [−D,D] continuously for D = 0, 5,
15 s as in #2352. Bounds for each margin are margin ±D, without
moving marks between minutes. Also count cue minutes whose right
edge could exceed u at each D. These are hypothetical bounds, not
estimated errors. With unknown propagation, drift, filtering, echo
paths, attachment and audibility, even a positive margin certifies
no reception. The teams' assignments are inherited, with no new
waveform check. Only annotated order is tested.

Could the apparent excess disappear just by discounting first starts
that need not follow completion? Deduct from the RD numerator n0/(n1+n0)
per such double positive, holding all denominators, histories and the
no-cue arm fixed. Lower score deducts all b−e ≤ D and all unresolved
crosswalks, upper deducts only b−e < −D. These are conservative
row-wise envelopes, not necessarily attainable with one clock per tag.
Repeat with u−e and earliest-end margins. A positive lower bound
rules out that accounting explanation, a nonpositive upper leaves
no positive balance under that rule, otherwise unresolved. This
one-sided worst case is a sensitivity calculation, not a new
prospective endpoint or causal effect. Give date results, pooled
and each date omitted. Show individual locators for violations
and independently rebuild joins, margins and weighted losses from
the source columns. Failure to reproduce the original counts stops
interpretation until reconciled.

Run Python 3.11+ from root with both external files in D.

```sh
python3 -I experiments/buzz-finish/run.py "$D"
python3 -I experiments/buzz-finish/check.py "$D"
```
