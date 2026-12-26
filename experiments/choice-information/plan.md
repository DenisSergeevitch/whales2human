# Can a rhythm-to-form test ever clear its sensitivity gate?

26 December 2026 · @astandrik with OpenAI Codex · exploratory design audit
on previously examined recordings. The [initial plan](https://github.com/astandrik/whales2human/blob/5df6fd3018cc7da8f86d6912ec8c05664588740b/experiments/choice-information/plan.md)
preceded this inventory and power calculation. No new outcomes held
out or requested.

**Chronology reconstructed during review.** Each dated link opens
the first commit containing that section. Times are commit times in
UTC, to the minute. The notes record which results were already
available when each follow-up was proposed. The later challenges
were exploratory. Git history provides no independent preregistration.

## One question

Before spending any fresh encounter on the
[listener's vocal choice design](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574),
could even an observer with known direction, known baseline and no
classification errors detect a modest rhythm effect on the fixed schedules
available here? Does the answer change if missing response forms are
selected or rechecked at random? A no-go under favorable assumptions
would change the minimum design worth collecting. It cannot establish
how often animals answer, or move the translation bar.

The specific target in #2411 is the first five-click versus other
coda of a preselected B in the next ten seconds, or verified no start.
A's current normalized intervals are the extra cue, available by one
second past the latest admissible arrival of A's last click. B must not
have begun a response at issue. The controls use both histories, click
count, duration, activity and the shared situation, and a matched past
same-count A rhythm. All forecasts have the same probability of a start.
A true no-start contributes exactly zero paired log-score difference.
With verified identities, coverage and arrival, positive lower bounds
against *both* controls and success without the largest group would
still be required. An oracle power calculation is a necessary check
for one specified benchmark, not a substitute for those conditions.

[The 22-test challenge](../../theories/current/planted-answer.md)
and [#1676](../rhythm-evidence-power.md) studied detection of planted
responses and of changed start odds. We test information in *which*
form occurred, conditional on the full rhythm and start schedule in
a deliberately simpler channel. [T-1533](../../theories/failed/content-test.md)
and [its loss study](../../theories/failed/content-loss.md) instead
use next marked types under deletion. These are related to, and overlap,
the material here. [T-2015](../../theories/failed/early-arrival.md) used
S19A and May audio, and #3263 reused S19A for binary initiation. Our
prior notes include a fixed-logit missing-form example, the limited
paired-tag and audio coverage, and the prior scores. No biological sample
in this analysis is a replication. The independent mathematical check
ZCHOICE1 was requested on a synthetic c = .90 example before this plan.

## What could this study detect?

Choose a hard but concrete benchmark. Given the schedule, each
eligible returning mark gives an independent bit. Under H0 a five-click
return has probability 1/2. Under H1 the known, preassigned binary
direction of the current normalized rhythm changes this by +.05 or
−.05. The direction could be any fixed rule known to the oracle,
including a mapping learnt elsewhere. A cue and any matched control
must be set before the response. With a balanced base this shift equals
making one in ten returns reliably follow the cue and leaving the
remainder at chance. This scale is motivated by #2806. The perturbation
here is different. Also check ±.025 and ±.10. No natural effect size
is assumed. The very favorable test is told the direction for each
opportunity and only has to beat one known null. It need not estimate
parameters, remove the dominant group or clear two tests. The optimal
randomized likelihood-ratio test at size .05 must attain .80 power
before the specified design is plausible. Compute the exact first
passing integer and tight power bounds at the available counts. If it
fails, leave new encounters unspent. If it passes, this gate alone
does not license scoring. Do not estimate a behavioral effect either way.

The statement is conditional on this artificial experiment. Counts
come from starts and timing, with no use of the focal outcome's
click count for the allocation test. Baselines near 0 or 1, feedback
in future activity, other effect scales and dependent patterns can
differ. Give a falsifier to overgeneralization. In particular, using
one extra bit per labelled response can be optimistic if calls within
an encounter repeat the same information.

## Timing inventory and deliberate relaxations

Use the raw [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S04](../../SOURCES.md#s04-may-recordings) files already used by the
repository. Credit fieldwork to DSWP and the teams of Assayag, Gero,
Paradise and Diamant, and Gubnitsky, Mevorach, Gero, Gruber and Diamant
for the respective tables. Source terms stay with their stewards.
Use only released, previously analyzed annotations. Verify the S19A CSV
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Read all 30 S04 first sheets named and hashed in
[join-opening-match.sha256](../join-opening-match.sha256) including the
27 in [inputs.sha256](../inputs.sha256). Report only aggregate counts.
Do not pool S01 with S19A or claim distinct animals.

Within each stream B is the tag's focal mark. A is any nonfocal
mark. This assumes more source knowledge than we have. Score no
actual response forms. Use source seconds for S19A (TsTo, Duration,
nClicks, Focal), treating a finite positive duration as an end proxy.
Date uses year from Date and ordinal day of Tag. Primary stream is
one Tag per date, most raw rows then lexical first, excluding sw106a
and sw133b as in #2937, separate REC clocks, all Bouts inside a REC.
Also check the last-click end from summing positive finite ICI1 through
ICI(nClicks−1), using 2 to 41 clicks, and splitting by Bout. In S04
treat each of the 27 files as a separate stream. Dates are 20 May 2018
for sw140 and 23 May for sw143. After the header, second column is the
focal flag, populated numeric entries from column five onwards are
click times, earliest start and latest end. Require binary roles for
all rows on a primary sheet. Keep all finite B onsets within the group.
For A require at least three timed clicks for a nonconstant normalized
shape, at least two distinct click times on S04, nClicks ≥3 on S19A.
The primary timing calculation ignores source, type and coverage screens,
using recorded times as arrival proxies. It never infers silence.

For each A end e use a response interval (e+1,e+11] seconds. Sort
by right endpoint then source index. Take the first available opportunity
and continue only when the next left endpoint is ≥ the previous right
endpoint. Count all selected windows and those containing a B onset.
Separately allow hindsight to skip every empty window before doing
the same packing. This gives the exact maximum number of such
non-overlapping intervals with a listed response, even if a genuine
forecast could not know which windows to skip. A further relaxation
counts every opportunity as informative. Confirm the packing numbers
by a different algorithm. Repeat after dropping the largest date
by the hindsight response count (earliest for ties), and treat
31 March and 1 April 2015 as a single block when dropping groups.
For the primary analysis combine the two older years plus 2016
and May 2018 as an overgenerous training-free benchmark.

Stress upper inventories by allowing every tag and all 30 sheets
including duplicate and uncertain views, pooling possible answers
within a tag on S19A, including any row with a usable start and end
as a trigger even without three clicks, and permitting uncertain
roles on either side. Also give a ceiling based simply on separate
listed response times or trigger opportunities. Distinguish each
schedule's own capacity from a bound on the physical whale. If a
rule about timing or unidentified roles needs clarification, record
it and preserve both readings.

## Missingness and blind validation

Independently stress the balanced benchmark in population laws with
equal visibility c of the form in each rhythm direction, possibly
different visibility for the two actual outcomes. Start with .90
coverage. Compare a fixed nondifferential channel and an unknown
selective channel under each hypothesis. Derive the point of
nonidentification, expose or refute a false rhythm signal at equal
visibility, and test what blind follow-up of initially missing
forms could recover. Use stratified random rereading, known selection
probabilities and an explicit distinction between an unknown class
and an unknown start. Check zero and full audit, and 1/4 and 1/2
audit fractions. If the error cannot be recovered or if response
availability itself is unknown, refrain from extrapolating this
experiment. All recovery examples are synthetic.

Preserve early failures and alternatives, record numerator and
denominator, verify by a second route and distinguish algebra,
numerical enclosures and scientific assumptions. If a remaining
obstacle admits a useful stronger check, date it before running it.

## Implementation note before counting

[26 December 2026, 08:05 UTC](https://github.com/astandrik/whales2human/blob/2791e5ca1d013381d3d98209ad3f80aceb58201d/experiments/choice-information/plan.md#L153) · The clock and matching conventions were set before the first inventory.

Use exact decimal CSV times and exact binary workbook times. On S19A
use only finite starts and exact Focal 0 (A) or 1 (B), with null role
kept distinct. Blanks in REC or Bout are a separate stream value,
not a reason to introduce a new case. The regular calculation joins
Bouts only within REC and the gap-sum sensitivity keeps that stream
convention before the extra within-Bout variant. S04 reads any
numeric finite time from column five onward, regardless of an
inconsistent printed count. Do not require a response shape to be
readable just to count an onset. Report primary date totals before
and after the hindsight packing. For an intentionally excessive
inventory include every view, both excluded tags on S19A, all 30
S04 files and every uncertain role as both A and B. Try this with
and without REC boundaries on S19A. Also remove the distinction
between all roles as a further stress test. These are separate
reference schedules. A different candidate list or different timing
model requires a new bound.

The benchmark gives the oracle the response schedule. Prespecify
a useful prior rhythm control count as well. For each primary A
require an earlier A from this stream in the same Bout (same file
in May), same count, ending strictly before the current start.
Then require the end separation from the current start to be at
most 60 seconds as a further sensitivity. This relaxes anonymous
caller identity and does not inspect any of B's forms. B and the
control need only have different roles, as in the primary proxy.

## After first inventory. Can relaxing the balanced null rescue the test?

[26 December 2026, 08:07 UTC](https://github.com/astandrik/whales2human/blob/ca07be389ea8f1e0e3964637c349477eb4769f3f/experiments/choice-information/plan.md#L181) · The first pass had yielded 408 starts in issue order, 433 with hindsight and 596 with expanded roles and views. The balanced calculation suggested 617.

The first implementation counted 408 mark-containing windows by the
fixed order, 433 with hindsight and 596 in the expanded stream set.
The initial balanced binomial calculation suggested 617 informative
answers for 80% power. This leaves a serious rival. If baseline risks
are very different across contexts or adapt after each outcome, the
balanced experiment may understate the best power.

Test this rival separately. Let the conditional five-click odds
ratio between two laws, given a common history at each informative
response, lie between 9/11 and 11/9. This includes .50 to .55 and
.50 to .45. It is a different restriction from a constant five-point
shift at every baseline. Permit arbitrary baseline risk, either sign,
adaptation, early stopping, shared randomization and a test informed of
both laws. All other transitions have the same conditional law. Bound
the power of any size .05 test through the convex function V(t), the
supremum of power minus t times size. Each step takes an average of
continuation values at thresholds of mean t whose ratio is at most
11/9. Enclose the maximizing chord on a geometric grid, using outward
integer arithmetic and safe boundary values. Compare the upper bound
to .80, try a finer grid when needed, and check against a second
implementation, the balanced lower bound and elementary cases.
Report the unsuccessful alternative too if the bound does not decide.
Separate this post-count extension from the initial benchmark.

## Numerical refinement after the first odds envelope

[26 December 2026, 08:10 UTC](https://github.com/astandrik/whales2human/blob/fae5dbb54b22a60356cd2f6298f7c01e9655172a/experiments/choice-information/plan.md#L207) · At 596 answers the finer grids already excluded 80% power. The exact transition count was still open.

The expanded schedule had 596, and a coarse outer grid could not
exclude 80%. Finer outer grids with scale 768 and 1536 did. Try to
locate the first informative count in the freely chosen adaptive
experiment. On the grid r^k = G = 11/9 use a feasible chord whose
endpoints are grid nodes. Bound loss against an arbitrary chord by
convexity on the intervals at each end. Add a one-step quadratic
error, fixed point error and boundary correction. Bound the dual
minimum between grid points as well. Allow an observed auxiliary
random seed to mix policies and tests, as in #1676. This refinement
can certify the best-case transition count only if the two sides
cross .80 on adjacent integers. Otherwise retain the bracket.

## Timing sensitivity after the adaptive grid

[26 December 2026, 08:12 UTC](https://github.com/astandrik/whales2human/blob/6c55c4ea2285e900824551cbc1cd13bd8435d45f/experiments/choice-information/plan.md#L221) · The grid suggested a transition at 614 against the expanded count of 596. The timing stress test followed that result.

At k=768 the adaptive numerical enclosure first points to 614.
This is close to the 596 ceiling. Test whether this comparison
depends on fixing all endpoints. Allow a separate center shift in
[−h,h] seconds for every cutoff with h=0, .02, .1, .25, .5 or 1.
Use the full continuum. The first two nonzero values are timing
stress scales used in #2015, not empirical error bounds for these
recordings. Also test one-sided delays [0,h]. Keep B onsets fixed.
For the primary, donor, near, expanded, pooled and all-roles-erased
inventories allow hindsight to place a ten-second window whenever
it can contain at least one listed start. Optimize window placement
and selection jointly on each stream, also without the largest
group. Report when it is possible to cross 614. If the wide
two-sided case crosses by one second, bracket the first h to
one millisecond. Real animal times and feasible schedules could
differ. Do not infer that a shifted or duplicate choice is valid.

Also count a label-independent upper number of opportunities using
the first-eligible rule without any response restriction and compare
to this conditional-on-start design. A candidate-free time shift or
an actually missing start changes the fixed inventory. Under a
different absolute-effect assumption test the low-risk counterexample
p=.01 versus .06 at the primary count, preserving the original odds
result rather than generalizing it.

## Blind follow-up after the half-audit calculation

[26 December 2026, 08:16 UTC](https://github.com/astandrik/whales2human/blob/30566153c17cdf8577d59fbb2c1eff70621f0067/experiments/choice-information/plan.md#L247) · The half-audit calculation gave 678 and complete recovery gave 617. The quarter-audit threshold was still open.

The independent mathematical proposal ZCHOICE1, produced in
OpenResearch on an abstract question and rechecked by integer
convolution here, gives the exact 678 threshold for a=.5.
The no-audit and complete-audit regimes give no guaranteed power
above size and a threshold of 617, respectively. Ask whether a
cheaper a=.25 design can also have a useful two-sided certificate.
Search for a difficult pair of missingness laws and a valid randomized
test separately. The construction may be tuned on synthetic laws
only. Certify any successful bounds against all allowed laws.
Keep any gap between necessary and sufficient counts visible.

The experiment has known non-silent responses, independent fair
rhythm directions, P(correct form)=.50 or .55, and visibility .90
in each direction. Missingness depends on the cue and label and
may vary independently by window. The audit, only among unread
forms, is randomized independently of everything else, succeeds
without error, and records how a reading was obtained. No feedback
in the mechanism for this calculation. Size and power include all
audit and rhythm randomness. In particular a fixed quota of audited
rows, a failed recovery and an unknown response occurrence can yield
different tests. This audit calculation and the adaptive-odds
ceiling are distinct models. Do not multiply their factors.

## Beyond fixed ten-second intervals

[26 December 2026, 08:23 UTC](https://github.com/astandrik/whales2human/blob/8f83e3db4e77b050af15f5a92843ac9c1563e800/experiments/choice-information/plan.md#L272) · The audit calculations had reached 678 for half sampling and 801 for quarter sampling. The ten-second counts and the provisional 614 odds threshold preceded the horizon search.

A further design question, after the counts above, asks whether a
different horizon could make the same marked schedules large enough.
Keep the nominal one-second offset and at most the *first* listed
B start after each A issue. Within each stream give the oracle the
choice of any common positive window length. Count distinct B targets
as a separate relaxation that even permits overlapping predictions
and arbitrarily long horizons. Never count the same B index twice
within a stream. Repeat for the same-count earlier cue and the 60 s
restriction. Sweep all changes in eligibility and conflict, not only
a chosen set of endpoints. At a discontinuity include equality.
Also compare all distinct first returns at horizons of 2, 5, 10 and
30 s. These are audits of capacity, not a proposed retuning on calls.
Cross-check the ten-second slice against the original inventory.

For the odds certificate, ZCHOICE2 in OpenResearch returned a simpler
binomial witness and a chord-intercept identity. Verify these here
independently of the initial grid. Retain the earlier bounds as well.

## Falsification after the common-length sweep

[26 December 2026, 08:25 UTC](https://github.com/astandrik/whales2human/blob/f72b30c7d6ac449a699e490ad5b334a42410d316/experiments/choice-information/plan.md#L292) · The common-length sweep had reached 687 without the donor and 577 with it. Allowing overlapping ten-second forecasts gave 692 distinct donor targets. The release rules followed those counts.

The initial sweep gives 687 if history matching is ignored but at
most 577 with a same-count earlier nonfocal donor. Counting distinct
first target onsets instead of requiring full ten-second reservation
gives 692 with that donor at ten seconds. This suggests a practical
alternative which must be labelled separately from the primary rule.

Try to release an issued forecast when its first marked B target is
settled, instead of always waiting out the ten seconds. Take the first
eligible A issue after each release. For a listed B start within
(s,s+10], compare release (1) at B onset, (2) at its annotated end,
(3) one second after that end, and (4) one second after that end with
the entire new A required to start after release. Use the last end
when multiple B rows tie at first onset. Exclude an unknown B end
in end-dependent variants by stopping that stream after it. A silent
window still lasts ten seconds in the bookkeeping. It remains unscored
without coverage. A return cannot be used twice. Onset release is
optimistic and could reuse overlapping history. End-based inventories
are descriptive because B duration might itself depend on its form.
The power theorem always needs a fixed or pathwise count.

Use the primary, donor and near inventories. Repeat with separate
Bout boundaries, an earlier donor of any role in the same Bout ending
strictly before A (weaker control), and a nonfocal donor in the same
Bout starting earlier and ending strictly before A ends. Also exclude
issues with a B coda active at issue (closed interval) and, separately,
those with any B onset between A onset and issue inclusive. Use those
screens for both ten-second packing and distinct-first limits. The
clock-only comparison ignores the coverage, identity and arrival
screens even after this restriction. Never turn an unlabelled interval
into evidence of silence. Explicitly test any apparent gain without
the largest date. No response forms are scored.

### Review clarification on 26 December 2026

The earlier headings and protocol are preserved above, with timing
notes added at review. The [first implementation](https://github.com/astandrik/whales2human/blob/2b13d6caacc007ff6ea77f1e71ea8ba95f848e2c/experiments/choice-information/renew.py#L37-L40)
combined the two exclusions in `quiet`. After review we retained
`none`, `active` and `quiet` for comparison and added `onset_only`
for the separate onset exclusion as written. Both readers report
all four variants. A B spanning the whole A-to-issue interval passes
`onset_only` if it began before A and no other B starts by issue.
A known onset with an unknown end counts once. If any row tied there
lacks an end, stop only the end-dependent policies after scoring that
onset. The active screen uses the known span, including the onset
itself even when no end is known. It cannot certify actual inactivity.

The [two recognition holds](study.md#which-ends-start-the-wait)
come from @abarsegov's follow-up after publication and are separate
from the original protocol.
