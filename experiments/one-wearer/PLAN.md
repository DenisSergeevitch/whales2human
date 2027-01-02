# Would the apparent partner survive on a single wearer?

T01 · @maximlafe with Codex · 2 January 2027 · exploratory control

In [#5733](https://github.com/DenisSergeevitch/whales2human/pull/5733)
a restart changed a forecast only if its opening lacked an exact
matching pattern and survived a small shift. How often would the same
opening test let through an apparent partner on a single whale? Would
comparing pressure histories before the possible cue do better? The
assignment of devices to bodies is independent of the click lists.
The acoustic source is unknown even on a single wearer. This checks
whether two views of one body can pass the screen. It cannot say all
sounds came from that body.

Prior work including [#1628](../../theories/current/one-body.md)
already compared pressure at different rhythms. It used depths at
listed clicks. A restart can follow a gap in both lists. Here we
use regular pressure samples, including during gaps, and test the
actual decisions, retaining the baseline on rejected cases. See
the [listener guide](../../theories/current/listener-summary.md),
[listener map](../../theories/current/listener-map.md),
[alignment checks](../../theories/current/rise-alignment.md) and
[paired movement plan](../paired-dive-plan.md).
All dates are reused. The two-wearer scores without the added screen
are known. We inspected previous timing and instrument coverage,
including row counts and exposure cutoffs. No new scores yet.

## Recordings and clocks

Use [pinned files](input.sha256) at c1a59853a5101b200c4d31c379c2aae9d1479f3c,
[external hashes](../listener-map/inputs.sha256) for S429C and S06 and
the [#5652 reader](../norway-clock-decomp/analyze.py) for S160W, S2648R
and calibration depths. Use the same chronological detector and movement
fit as the primary [activity plan](https://github.com/maximlafe/whales2human/blob/41376716dbc5c89eb875bfa2c766bf5aadb17e32/experiments/regular-activity/PLAN.md).
Do not apply the later short-mark sensitivity. No new fitted weights.

* Norway 248a/b, **one wearer**, 5 September 2019, offsets
  16434 and 23020 s from UTC midnight. 241a/b, **two wearers**,
  29 August 2019, 30765.4 and 34995.4 s. Include continuations with
  their dates. [S164F field assignments](../../SOURCES.md#s164f-double-deployments)
  and [the duplicate-device warning](../../theories/failed/two-tags.md).
  Exclude 250 (no b list) and the 243a copy. The 248 recording was
  in the detector evaluation, never its training. Use 248a as a
  control only. Its short list and excluded analysis mask preclude
  interpreting this as an ordinary behavioral sample.
* Both directions. Use depth_first at S160W native datetime for
  both, converting seconds to ms nearest ties even. Known exposure
  requires finite SEL_max_incr, NS, TS, UPAS_2h. Stop 20 s before
  the first positive field on either tag. Repeat 248 including all
  sessions with censor removed for a measurement stress only.
  [#3758](../nor-control/coverage.md) found the late part of b
  has no counterpart. For both dates additionally restrict t to
  [later first click + 180 s, earlier last click] inclusive.
  For both require t within common pressure coverage and at least
  180 s after the later first pressure. The common list extent
  is retrospective, used to delimit evaluation. It does not imply
  complete observation within. No samples beyond t for predictions.
* Preserve the nominal 6586 s offset. [#4395](../one-whale-clock/README.md)
  and [#4634](../same-whale-path-bound/README.md) show that the
  within-record lag moves. [Pressure alignment](../../theories/current/pressure-clock.md)
  also has limits. Repeat with b list alone moved ±3 s, then both
  b list and b pressure timestamps (including censor) moved ±3 s.
  Rebuild selection, support and guard each time. The stress displaces
  the suffix b even when it supplies the cue. No clock fitting.
* External comparison as in [#1667](../listener-map/data.py). All
  ordered pairs separately within four Dominica dates. S06 10 Hz p,
  sample 0,60,… local seconds. Offset in s / end exclusive or earlier
  file end for pressure and clicks, 119a 0/33440, 119b 1870.17/31580
  in 2014, 061b 0/26800, 061c 3833.84/21860, 078a 0/35570, 078b
  1224.22/file end, 078c 2466.84/16346, 090a 0/36851 and 090b
  1449.72/32480 in 2015. Apply [fault masks](../../tools/s06.py)
  including both endpoints. No sonar censor known. Reproduce the
  original panel with common pressure support, no extra list trim.
  Repeat with the Norway list restriction, and without 119b and 078c
  on the original panel. No grid selection. No other dates.

## Same acoustic rule

S429C nonnegative sss to nearest integer ms ties even by tag,
sort unique. S2648R RC endpoints from sfromtot and sfromtot+duration
with same rounding. Omit negative-duration tag sw10_147a and sw19_243a.
Merge touching or overlapping marks, including points. Fit on 18
intersecting Norwegian tags through 2016, sorted tag then time, all
even nonnegative whole local seconds in common RC and click limits
trimmed 120 s at either end. Label inside [start,end). Assert 410085
seconds and 209348 positives. At whole second s count clicks in five
successive half-open windows defined by s plus −30,−10,−3,0,3,10 s,
each split by gap from previous click into [0,200), [200,500),
[500,1000), [1000,2001) and remaining ms including first. Add time
since strictly earlier and until same or next click, capped at 10000 ms
also if missing. Histogram gradient boosting log loss from scikit-learn
1.8.0, single thread, rate .1, 80 iterations, 15 leaves, minimum 40
samples per leaf, L2 1, no early stopping, random state 0, defaults
otherwise. Probability ≥.5 on whole seconds from zero. Fill internal
holes ≤2 seconds then remove runs <4 seconds once. Span to first
negative second exclusive. Recheck each issue on click prefixes ending
at t. Compare a rigid detector using maximal runs of ≥4 consecutive
200–2000 ms gaps inclusive, endpoints first and last click.

**Opening control.** For each detector count every start on A after a
20–120 s break in its spans, on each Norwegian pair and direction.
No movement conditioning. Require start ≥180 s after both first clicks
and pressure starts and ≥20 s before end of shared list and pressure
support (including the censor limit). At start+20 s the opening is
shared if any consecutive A quintet begins within 2 s inclusive, has
all gaps 200–2000 ms and a consecutive B quintet with those bounds,
each gap differing by <2 ms and first click within 3 s inclusive.
Both end by issue. Count also absence of any qualifying A quintet,
and presence of a B restart within 3 s inclusive, same detector
and pause rule without further eligibility on B. The last is a
diagnostic of timing agreement. Check shifted panels separately.

## Prediction and new pressure check

Apply [#5368](../recheck-paired-search-restart/plan.md) via #5652 with
the preceding coverage restrictions. At native B minute t predict
depth(t+60)>depth(t). Require three consecutive deep (≥100 m)
measurements ending at t on B and at A's latest available reading by
q=t−80 s, less than a minute old. Use 180 s common pressure guard,
1 ms tolerance on minute spacing and complete history coverage. Last A
span starting before q must end in [q−60 s,q]. First new start in
[q,t−20 s) must follow a 20–120 s break. A later or absent start is
continued pause. Exclude other returns. Require next B minute and
known coverage through outcome to score. Report unmeasured outcomes.

Train on the original 36 annotated decisions on 182, 186, 259 only.
C uses B activity at q and age since last start capped at 120 s,
each tag's depth, two steps and deep age capped at ten, pause age
and depth difference. H uses B only. Standardize, ridge slopes penalty
10, free intercept, probabilities clipped .05 to .95. F multiplies
odds by 2, 1 or 1/2 by A's positive, zero or negative last step only
on restarts. U does so every time, mirror reverses F's step, persistence
uses .75/.5/.25 by sign of B's step. G uses F only for nonshared
openings when shifting the A span list alone ±1 s keeps the identical
prior and restart selections, otherwise C. G never removes rows.

**P** uses G only with evidence for distinct wearers. At t−300, t−240
and t−180 s take B's measured pressure and A's pressure interpolated
linearly between the surrounding native readings, or exact on a match.
Use only finite known samples within the pair's pressure coverage,
bracketing gap at most 60001 ms, right sample available by q. Require
all three comparisons. Require absolute depth difference ≥20 m on at
least two of three. Missing or failure means use C. This adapts the
20 m screen of #1628 to sparse minutes and places even interpolation
support before q. It can miss true wearers swimming at similar depths.
Reported counts of updates are selected restarts even if A's step is
zero. Report actual probability and binary changes separately (≥.5).
Check both guards for all issued, plus scores on measured outcomes.

**Decision.** A guard is insufficient to identify separate wearers
if it accepts even one eligible 248 restart. For a useful P screen
require ≥5 G-accepted 248 restarts to challenge it, zero P acceptances
there including clock stresses and all-session check, retention of
≥75% of ≥5 G restarts on 241 and ≥75% of ≥10 G restarts on Dominica
at primary settings. Insufficient counts leave that part unresolved.
Also report retention for all openings using the same pressure rule
at start+20 s, evaluating at each B time by linear interpolation on
both streams with the same constraints. This larger panel checks
the pressure rule even if forecast opportunities are scarce. Require
zero retained G-independent unshared 248 openings with pressure support
and ≥75% retention on 241 among unshared with full pressure support,
≥20 unshared with support per pair. Report missing support separately.

For prediction require P to improve equal-direction, then equal-date
Brier over C by ≥.005 on the four-date panel, beat H, U, persistence
and mirror, do no worse than G or F, change ≥5 binary decisions, keep
positive gain deleting each date and under both subset checks, and
improve on 241. No pooling with 248. Report any gain there as a
false-partner control only. A useful screen alone cannot identify
the caller. No empirical promotion on reused dates.

### Clock audit before scoring

The two S160W readers agree. The parent #5652 also takes the earliest
non-baseline heading-table minute on 241a. This moves the 241 censor
5 s earlier than the first S160W positive field. Keep the four-field
definition above on both dates. Repeat 241 once with that earlier
parent censor at nominal offsets. All 248a/b and 241a/b pressure
records have finite exposure fields. Missing outcomes at the censor
still count as issued. Only the list extent check limits t alone.
The pressure and exposure limits must also cover the outcome to score.
