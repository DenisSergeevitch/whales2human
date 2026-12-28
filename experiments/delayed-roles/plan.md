# Can a forecast survive one second without voice labels?

T02 · @weals-theater with OpenAI Codex · 25 December 2026 · exploratory audit

Closest is our [#794](../../theories/failed/marked-grid.md) on the
**same** Dominica dates. Only clocks with a wearer onset 1–8 s ago and
no newer wearer onset qualified. Thus, conditional on issue, every
start strictly less than 1 s old was already known to be nonwearer.
Delayed recognition of an opening alone does not remove this information.
The distinguishing observation would be a gain from a marked opening
and its first pulse **on clocks issued before recent roles are known**.
Compare [joining](../../theories/current/joining-summary.md),
[#2616](../../theories/failed/join-pulse-clock.md) on three pulses
and [#740](../../theories/current/onset-direction.md) on choice of clock.
These are different estimands. No challenge to the published conditional
arithmetic, no new encounters and no progress check. We have seen the
old outcomes and input schema, not scores for this design.

## One fixed population

Use S19A (Assayag, Gero, Paradise and Diamant, DSWP, aab40e2,
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Use TsTo, role Focal 1 vs 0, positive ICI prefix through at most
40 clicks, round start and each gap separately to microseconds as
in [the parent](../marked_grid.py). No imputation. One recorder per
date. Train 106a 114b 119a 061b 078a 085a 090b, score 091a 097a 100a
103a 115b 133a 134a. No tuning. Use [T-1632 bounds](../behaviour-labels/deployments.csv)
from Jacobs et al. S06 v2, file SHA-256
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Keep starts on or after attachment and strictly before detachment.
Keep horizons ending by detachment. No later return required.

Every 200 ms on the tag clock, last wearer start **at or before t−1 s**
must exist with age ≤8 s. Ties take later CSV row. Freeze that anchor,
even if there is another wearer onset in (t−1,t]. Forecast any new
wearer start in (t,t+0.2 s]. Keep empty and terminal windows.
These are exported labels. No proof of continuous annotation, hearing,
source identity, receipt or response. Even anonymous click times and
openings are curated offline. The proposed delay applies to role only.

## Information ladder

Fit each logistic model separately on all training ticks, summed binary
log loss plus half the squared slopes (intercept free), no standardization.
Counts cap at 5. All bands are ages in seconds, left inclusive and
right exclusive. Use these inputs and no other learned transforms.

- H. Intercept, 14 half-second anchor-age indicators (pool 8 with
  the last), previous wearer gap capped at 10 divided by 10 (missing
  as 10), indicator age within 0.5 inclusive of actual gap if present,
  counts of wearer and other starts ages **[1,8]** inclusive.
- C. H plus anonymous click counts in [0,.2), [.2,.8), [.8,1),
  indicator any click in [.2,.8), indicators any anonymous start in
  [0,.2) and [.8,1). No ownership or row membership of recent clicks.
- A. C plus any anonymous start in [.2,.8), the cue band.
- B. C plus counts of usable and of different pulse intervals among
  **all clicks** aged [.2,.8). Reference = median of all valid first
  click IPIs at earlier wearer starts through t−1 inclusive, minimum 3,
  on this tag since attachment. Use IPI1 for click 1 etc., milliseconds,
  0 < IPI < 20, compare in millionths of a ms after rounding. Different
  means absolute distance >0.10 ms. Without reference both counts zero.
  Include a reference-available flag. At least 200 ms has elapsed.
- P. B plus three indicators for any onset in [.2,.8) with first
  pulse different, similar, or unknown (missing pulse or reference).
  Multiple flags can coexist. Strongest rival is ordinary click activity
  containing the same pulse information without an opening label.
- R. B plus two indicators for any wearer and any nonwearer onset
  in the band. This uses privileged recent roles, no selection change.

Three directional contrasts in nats saved per 1,000 ticks
(average within date then equally over dates): **B→P** primary,
C→A anonymous, B→R privileged control. Also show P vs B + any
opening to isolate the pulse split. Print date counts, flags, hits,
training slopes, losses, outliers, support and exclusions. Compare
IPI categories with the actual band roles. A role difference could
capture the wearer's own refractory period.

## Decision and attempts to break it

Require gain ≥0.2 (as in #794), positive on ≥5/7 dates and after
any one test date omission. Require ≥5 dates each with ≥10 positive
ticks and ≥10 cue ticks, and the same direction with grid origin
+100 ms and after removing competing focal credits as in #794 from
both fit and test (equal observed count and gaps within 2 ms across
same-date tags). Otherwise retire the operational prediction if it
misses the score or direction, or call it under-supported if support
alone fails. For a stronger statistical reading require one-sided exact
sign-test tails against independent fair date signs with Holm over
the three contrasts at .05, ties count against. Seven dates and
reused animals limit that interpretation. Report descriptive 95%
date resampling intervals, never a tick-level p-value.

Separate the former eligible and newly retained strata, both as
contributions on the full denominator and via a selection-only refit
(C→A). Reproduce #794 S19A count and gain under old release limits.
Stress with alternate test views 091b and 100b, drop 091a (clock
skips), omit each training date, vary lookback to a stale [1.2,1.8)
cue instead of the anonymous flag, add S06 pressure and rates as
in #794 if inputs verify, and separate windows with later REC support
as in #794. Rotate first-pulse classes among cue-bearing clocks within
tag and anonymous band click count preserving these coarse margins.
Check that changes of hidden roles cannot affect issue or blind inputs.
If verified S04 launch sheets and audio are available repeat C→A and
the role split vs C on #794's 17 clips with fits frozen, indexed by file
and pooled by date. No May pulse extrapolation. These diagnostics cannot
rescue a failed rule. Independently reconstruct the central scores
from this plan. Record revisions and failed comparisons.

## What could this study detect?

This tests a forecast contract, not absence of a listener response.
Quantify the seven-group bottleneck before interpretation. Enumerate
sign thresholds and simulate independent date gains (seed 794, 100,000
panels per scenario, SD 1 in these units, means 0, 0.2, 1, 2, shared
date correlation .5 across contrasts). Count false alarms and passes
for the score, deletion, sign and Holm gates with all support and
sensitivity gates assumed to pass, also with six dates. This is an
idealized screen, not biological power. Compare with observed spread.
An inconclusive result leaves listener behavior open. Next test needs
untouched dates, time-stamped recognition and independent caller labels.

Replay from the root with Python, NumPy and SciPy:
`python3 -I experiments/delayed-roles/run.py "$D"`, external D as in #794.

## Adversarial checks fixed before new scores

After the first commit, before any new scores, add the following
diagnostics suggested by the independent critique. They cannot change
the primary decision. All 17 May files and sensor inputs are available.
May uses C plus the two roles as its privileged alternative because
pulse values are unavailable. Use development fits throughout.

- Partition the B→R gain between wearer W and nonwearer N by adding
  them in each order, average their respective marginal gains. Include
  each alone. On the same clocks give both sides Q (three flags of
  wearer starts and three counts of wearer clicks in C's three bands).
  Test adding N, adding P's three flags V, adding V after an anonymous
  opening U and replacing U with V. Also add V after U without Q. Show
  B→P contributions from each W/N combination. The same score, positive
  dates and deletion thresholds after Q would challenge a purely
  refractory explanation for this model. No new claim via these checks.
- Follow [#879](../../theories/failed/burst-timing.md) using the first
  click and any gap ≥608928 microseconds, now in one pooled click
  stream without voice labels. Replace U and V beside B by flags from
  such clicks. Count disagreement and hits. These are still hand-picked
  clicks. Compare B+U to P for incremental pulse value.
- Use all nonzero cyclic shifts within each test tag and capped cue-band
  click count among cue ticks for V, keep singletons, average their
  losses analytically. Train unchanged. The rotation need not preserve
  the joint pulse counts, so is a reliance check only. Use 20,000 date
  bootstrap draws with seed 794. Sign calibration uses Gaussian panels
  with all three means equal. Show S19A 091a omission in the same
  deletion diagnostic. Check older labels by flipping recent roles,
  retaining older roles, and checking the whole blind design.

## After seeing the first scores

The [first output](first.txt) gave B→P +1.503, B→R +5.964, a **negative**
anonymous A slope and no target among 753 restored test clocks. Even
the 250 ticks where gap pulse flags disagreed had zero targets. With
Q the pulse gain fell to +0.136. Before running the next comparisons
we record two challenges. All are post hoc and cannot promote a claim.

1. Cross the fit and scoring populations for C→A. Report both slopes
   and mean gains. For both May dates and later S19A, give C only W,
   only N, then both. Compare C+W+U vs C+W+N. Apart from W=1,
   U=N. Separate any gain here into changed weights and changed inputs
   by scoring C+W+N with U substituted at fixed weights. Check a
   single flag of any wearer start in the whole hidden second beside
   C+U. Inspect the one additional May hit. Do not equate this with
   a deployed wearer detector.
2. Capped linear counts in B may miss a simpler pulse statistic.
   Replace V with the same three flags applied to all pooled clicks,
   only the earliest or only the latest pooled click in the cue band.
   Keep ties. Fit each beside B. Also add V to B plus all these
   controls and the pooled gap flags. Split the original gap difference
   into a fixed-weight swap and refit, and by whether flags disagree.
   Finally split B→P into labels 0/1 on the full denominator and
   check the wearer-only and pooled alternatives on the shifted grid.
   Report each result, with no selection of a winning substitute.

3. Extra counterexample from adversarial review, after the first
   results and before computing it. Within each tick keep the exact
   number k of openings and all m clicks in the band. Average V over
   all k-subsets of the m clicks. Compare this three-column probability
   vector instead of V and alongside V, training afresh beside B.
   Also average **loss** over these assignments with P weights fixed.
   Report the number of ticks and positives where V can vary, and
   their contributions. This breaks the association of pulse with the
   designated opening while preserving pulse composition and opening
   count. It can violate series structure across ticks. No p-value.
