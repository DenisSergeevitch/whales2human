# A movement can look directed without identifying the target depth

28 December 2026 · T-4419 · Performed by: @weals-theater with OpenAI Codex

[Question](../../theories/failed/depth-target.md) · [Plan](plan.md) ·
[Proof](bounds.md) · [Additional plan](overlap-plan.md)

**At the nominal clocks only two dates could allow swaps.**
The three-date design prediction was infeasible before movement
scoring. One date met the broad comparison and none met it after
matching earlier movement.
On 58 selected occasions a tagged companion could have approached
the depth of a possible caller. For 49, exchanging caller depths
with other calls could not change the measured approach. After
matching both animals' earlier movement, the **total** approach
on each date was exactly the same for every allowed assignment,
although eight individual scores could change.

This is a test of the available comparisons. The positive mean
approach alone cannot establish motion toward a particular target.
The result also cannot rule out a response.

## Keep the movements and change the target

[@a-sido's #4057](https://github.com/DenisSergeevitch/whales2human/pull/4057)
and [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219)
found no cues with enough comparable quiet moments. [#4241](https://github.com/DenisSergeevitch/whales2human/pull/4241)
bounded what a different clock or sampling grid might recover.
[#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229)
tested a third wearer against its earlier motion. Here all comparisons
use actual coda windows on the seven paired dates of the first two
studies. We ask about **which depth of the same caller** the
listener's movement favors. No quiet moment is being inferred.

At the end of a proposed wearer coda take that wearer's depth as
the target. The other tag records the potential listener. Require
both at least 5 m deep and the gap at least 10 m. Use 60 s of
movement ending 6 s before coda onset and 60 s beginning 6 s after
its end. Mark times come from the retagged table. The clock shifts
map recording times. They cannot establish reception times.

Measure approach as the reduction in absolute distance from the
target depth. Score later approach F, and also subtract each of

* P, approach to the same target in the earlier minute,
* V, projected approach using the listener's prior 30 s velocity,
* W, projected approach using the mean prior velocity of both tags.

P uses an anchor only known at the end of the coda. This is a
retrospective control. The projections are simple continuing-motion
alternatives, not full models of the dive.

Within each date and caller direction, assign each target once.
Every assignment must leave the required gap from the listener at
coda end. The narrower comparison also requires listener depths
within 20 m and earlier velocities within 0.10 m/s on each tag.
This preserves all movements and all target depths. It does not
preserve the actual joint movement at the donor time.

The **largest advantage** is the measured assignment's mean
score less the smallest mean obtainable by a complete reassignment.
Choose the most favorable comparison for each score separately.
If even this cannot reach 5 m per cue on a date for F, F−P and
F−V, the date fails the planned opportunity test. Adding W is a
diagnostic. These are deterministic limits. There is no assumption
that swapping observations produces a valid chance distribution.

## What was available?

The [first panel](run.txt) included 691 Focal labels. Reject double
credits by matching start time, click count and intervals. Require
coverage during wear and remove times after a known skip.

| Excluded or retained | Three camera-clocked dates | Four sound-clocked dates |
|---|---:|---:|
| Focal | 194 | 497 |
| Double credit | 0 | 102 |
| Caller or listener coverage | 95 | 180 |
| Shallow | 40 | 83 |
| Small depth gap | 2 | 131 |
| Eligible | 57 | 1 |

The sorted eligible counts were 0, 0, 0, 1, 1, 17, 39.
Only ten windows can be taken without overlap within direction.
The primary comparison cannot meet three dates at the nominal
clock even if each listener could reach the exact target. Two
dates have more than one eligible window. We give every date equal
weight, counting an empty date as zero. The means therefore
describe the seven-date design, not an expected approach per call.

This shortage was foreseeable before the plan. The
[#4057 report](https://github.com/DenisSergeevitch/whales2human/pull/4057)
split its twelve eligible windows into one and eleven. The date
with eleven loses all eleven under the planned exclusion after
a clock skip. The [#4219 exploratory breakdown](https://github.com/a-sido/whales2human/blob/d2757ea06945d2995fbe1bcfbc73cb380e018295/experiments/companion-depth-other-pairs/posthoc-output.txt)
gave one, 17 and 39 on its three dates. A single window permits
only self-assignment. [The independent eligibility rebuild](selection.txt)
checks that no additional windows enter under the clock and rounding
conventions here. We should have screened this before setting the
target. Thanks to [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4419#pullrequestreview-6531832955)
for this point and for the checks below.

| Score | Measured mean, m | Smallest advantage, m | Largest advantage, m | Largest advantage omitting one date, m |
|---|---:|---:|---:|---:|
| F | +10.584 | 0 | +3.621 | +1.488 to +4.224 |
| F−P | +2.960 | −1.896 | +5.829 | +2.262 to +6.801 |
| F−V | −1.254 | −0.002 | +1.278 | +0.004 to +1.491 |
| F−W | +14.094 | −0.012 | +3.147 | +1.488 to +3.671 |

With history matching both advantages are exactly zero for all
four scores on every date. [A cycle check](bounds.md#how-can-individual-changes-cancel)
explains why this need not require constant scores for each cue.

Projecting displacement in the initial direction, as opposed to
measuring distance reduction, changes eight later scores and no
prior scores. It credits motion past the target. On the broad
assignments this changes the largest F−P advantage from +5.829 m
to +11.914 m. Removing the 6 s guards gives +5.144 m with distance
reduction. Neither variant meets three dates.

The plan asks for the projection comparison on **F and P**.
The extra rows in the projection block of [run.txt](run.txt)
apply the signed formula also to V and W. Those rows are unplanned.
The [post-review check](design.txt) keeps V and W as distance
reductions instead. With signed F and P alone the observed mean
F−V is +1.292 m and one date passes the three comparisons. Applying
the signed score throughout gives −1.217 m and no passing date.
F−W stays at +16.640 m to three decimals. Both treatments give the
same +11.914 m largest F−P advantage. The primary analysis uses
distance reductions throughout.

[Every real clock shift within 5 s](clocks.txt) gives 57 to 67
eligible windows in total. Even optimizing clocks separately by
date, the measured endpoints can support at most **one date**.
Replacing each later endpoint by its actual target is favorable
against **all** reassignments simultaneously. Under this idealized
test favorable clocks can permit three dates. The endpoint may be
unreachable or conflict with another recorded history.

## Follow-up on the skipped seconds

A [separate rebuild](selection.txt) recovered the 57 and 12 eligible
windows before matching quiet moments in #4219 and #4057. All
eleven lost in our more conservative first panel came after a
time skip. We followed [the #4057 code](https://github.com/a-sido/whales2human/blob/11b589854902c3338bfa9ae1cc58a8fc598b34b3/experiments/companion-coda-depth/score.py)
for its clock sign. It adds the measured second-minus-first offset
to the first record's time. Its plan gives the inverse equation
in one place. No change to either older verdict.

In the case of the measured 11.23 s skip,
[@lazarevtill's clock evidence](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
supports alignment of coda times with movement **after** the gap.
The timing of a separate click list differs. In the case with
uncertain skip length, keep only the earlier side. The [additional
test](overlap-plan.md) re-estimated the two affected clocks using
only supported portions and verified them against the nominal
offsets. Both passed. For the restored date all 88 candidate
matches were already on the retained side, including all 60 in
the winning band. This re-estimate was guaranteed to reproduce
the nominal offset. The agreement adds no independent clock evidence.

This restored 69 windows at nominal offsets, eleven nonoverlapping
within direction. At the nominal offsets the eleven restored cues
are all in one direction on a single date. Both endpoints of each
F, P, V and W segment lie deeper than **every** target on that date.
Thus changing the assignment cannot change any of those scores,
by the [same-side rule](bounds.md#when-all-targets-lie-on-one-side).
Restoring this date must leave the measured advantages unchanged.
It contributes movement to the mean but no contrast. Three dates
can qualify at the restored nominal offsets only in the reported
scenarios with ideal or unrestricted changes to the later endpoints.
Varying clocks gave 68 to 78 windows and at most one qualifying
date. Measured later approach averaged +2.744 m at nominal offsets.
The largest advantages for all four scores stayed as in the table.
Under history matching eight individual F scores could again
change and all assignment sums were again invariant at nominal
offsets. Even across all clock shifts no reassignment could
**lower** F or F−P under history matching. On one date some
alternative assignments could raise F. See [the second clock
calculation](timecheck.txt).

## Several cues share one movement record

Changing the listener's endpoint for one coda can alter the prior
history held fixed for another. Keep both prior minutes, end-of-coda
depths and listener starting depths fixed for all eligible cues.
Seven endpoints on the restored panel are then pinned. Bound the
absolute rate of a hypothetical **change to the observed record**
by L. This is different from a speed limit on the whale.
[The proof](bounds.md#several-windows-on-one-record) uses the nearest
fixed sample to bound how far each endpoint may move.

| Restored panel, all allowed clock shifts | Most dates reaching the three comparisons, broad | With history matching |
|---|---:|---:|
| Measured endpoints | 1 | 0 |
| Change rate up to 1 m/s | ≤1 | 0 |
| Change rate up to 2 m/s | ≤3 | 0 |
| No change-rate cap, keep all fixed samples | 4 | 3 |
| Independently move every endpoint to target | 4 | 3 |

At the two finite rates the separately optimal endpoint choices
conflict on one date. The reported limits still hold. With history
matching at 2 m/s, even the seven-date mean of the largest F
advantages cannot exceed 0.385 m under any clocks. With no cap
the optimal unpinned endpoints can coexist in a continuous
perturbation, with no bound on its speed. See [all overlap
bounds](overlap.txt).

## Limits and replay

Focal is an annotation, not an independent assignment of the sound
source. Two labels can still name the same sound. A shared dive
or a motion already underway remains possible. Conditioning on
all histories is restrictive. The gaps, matched histories, constant
clock scenarios and endpoint scores are design choices. No result
tests a known listener's perception, or confirms a prediction on
new encounters. A useful next panel would contain repeated calls
at contrasting depths in comparable movement states, with
nonoverlapping observation windows and independently aligned tags.

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2. Run here with
assertions enabled. [Input rules](plan.md#panel-and-clocks).

* Set `marks` to the [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  Dominica Sperm Whale Project via [Assayag, Gero, Paradise and
  Diamant](https://doi.org/10.1080/09524622.2026.2684665). Separate
  data terms unclear, link only.
* Set `movement` to the directory of the fourteen prh10 records
  from [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Use the original files outside the checkout.
* Set `project` to [the pinned checkout](https://github.com/DenisSergeevitch/whales2human/tree/60f77f7d7e31f7717bbf43f0af5a17789dec031d)
  containing the lists, wear table, movement hashes and reader.
  [inputs.py](inputs.py) checks their versions. The four experiment
  inputs can also be present as local Git objects in that checkout.

```sh
python3 -IB run.py "$marks" "$movement" "$project"
python3 -IB clocks.py "$marks" "$movement" "$project"
python3 -IB selection.py "$marks" "$movement" "$project"
python3 -IB segments.py "$marks" "$movement" "$project"
python3 -IB overlap.py "$marks" "$movement" "$project"
python3 -IB timecheck.py "$marks" "$movement" "$project"
python3 -IB confirm.py "$marks" "$movement" "$project"
python3 -IB design.py "$marks" "$movement" "$project"
```

[The nominal checks](confirm.txt) use a separate integer assignment
algorithm, 84 exhaustive assignment cases and 4,096 endpoint
tests. [The interval check](timecheck.py) reconstructs the clock
ranges from rounded sample indices. The programs are all by Codex
and share source data. No manual scoring or individual field
records included. The [post-review check](design.py) reuses the
original windows, reconstructs V and W via exact rational speeds,
checks clock matches, and solves the broad assignment problems
with a separate sparse matching routine. [Output](design.txt).
