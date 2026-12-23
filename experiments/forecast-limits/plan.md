# Could a better pairing rescue the third-click forecast?

@astandrik with OpenAI Codex. Exploratory feasibility audit of
[the third-click study](../../theories/failed/third-click.md) and
[its original plan](../third-click-plan.md). Keep the earlier verdicts and thresholds.

## What was known

Before this commit we had already seen the outcomes, selected the comparisons,
and calculated the bounds for [#88](https://github.com/DenisSergeevitch/whales2human/pull/88).
On its 509 development cases even the best common weight and arbitrary
within-block reassignments saved less than 1 ms. On the original four-date
table of 750 the same bound exceeded 9 ms. We knew the result without the
644 birth rows, the published scores of [#308](https://github.com/DenisSergeevitch/whales2human/pull/308),
and the findings of [#159](https://github.com/DenisSergeevitch/whales2human/pull/159).
We also knew the diagnostic results for #2, W03, #1, #18 and #37.
This is a replay plan with two further checks. No fresh encounters are reserved.

## Fix the rows and the question

- At B's second click predict its next interval, 15–600 ms. Use the same
  [S01](../../SOURCES.md#s01-dominica-dialogues) triples, exclusions, roles,
  15 neighbours from other dates and unadjusted predictions as #88.
  A precedes B. B has already started. Local role labels and lead times
  do not establish two identified animals, direct paths or hearing.
- Compare mean absolute error in ms, averaging within date and then across
  dates equally. Ask whether any rearrangement could save **2 ms**.
  Hold each recording and ordered local role pair together. Use a cue
  exactly once in its block. Include singleton blocks and keep the
  original, one-step and outcome-informed comparisons distinct.
- For #88 compare observed order, best cyclic alignment and best bijection.
  Start at weight 1/4. Allow one common weight in [0,1], then any signed
  weight for the bijection. No clipping. Replay [the transfer](../third-click-transfer-plan.md)
  with development neighbours fixed. Show results with and without the
  birth encounter. Treat all 750 as an annotation stress test. The 106
  remaining cases cover only three dates, below the four-date minimum.
- Common pace, timing-only labels and repeated history are rivals. Even a
  large hindsight gain cannot show that A affected B. A ceiling below the
  target rules out recovery by that class of fixes on these rows alone.

## Additional checks fixed here

1. Match all #308 triples and reimplement its nearest-gap choice, keeping
   the current opening on a tie. Compare the published rowwise best with
   the best **one-to-one assignment of actual A gaps** and the best cyclic
   shift, neither scored for this audit yet. Compare with repeating B's
   opening, B's prior gap and the #88 context prediction. Report the
   minimum gain across comparators, date omissions and the clear subset.
   Reproduce the authors' nonzero-shift control separately. If even the
   best assignment misses 2 ms against a comparator it cannot rescue the
   mean criterion. Otherwise only that obstruction is removed.
2. Check #159's timing reconstruction independently against every S05
   number. Compare inclusive and strict endpoints. Use a decision-time
   version to check whether hindsight changes a role. Do not promote S05
   to independent recipient evidence in either case.

Report the largest date's influence and keep failures. Check the numbers by
a second calculation with independent row construction, a separate assignment
solver and small exhaustive cases. For #88 check the sorted bound and its
attainment with Lean if possible. Include a small design check using the
[one-minute test](https://github.com/DenisSergeevitch/whales2human/pull/2)
to separate what can be ruled out before and after seeing outcomes.

## After the first #308 assignment calculation

The unrestricted choice between two B gaps missed by 11.774 ms. Requiring
each recorded A gap exactly once raised that error to 21.002 ms. This left
only 0.051 ms between the best possible saving against context and the
2 ms target. The optimum beat context on four dates. The 426 clear targets
scored better when all donors remained available.

Check that narrow margin without changing the main comparison. Freeze all
earlier features, training medians, groups and eligibility. Perturb only
the evaluated B2-to-B3 intervals. Bound the largest possible improvement
for **any** assignment when each target changes by at most 0.5 ms.
This is a stress level, not a measured timestamp uncertainty. Check the
five-date requirement separately from the pooled margin. Also remove
non-clear donors together with their targets and recompute. A change in
eligibility or a different selector is outside this bound.

## After the endpoint stress check

With fixed inputs, no assignment won against context on more than four
of seven dates. The 0.5 ms stress could change the mean decision but
still allowed only four wins. Removing unclear targets and donors
allowed the mean to clear 2 ms.

The distance between #308's rowwise minimum and the one-to-one result
was 9.23 ms. Separate two constraints in a descriptive check. First
allow any available A gap in the block, reusing a donor if necessary.
Then require one use per donor. Count rows for which no available cue can
select the better B gap, and count groups where enforcing one use costs
more. Keep the same 509 targets, weights and thresholds. Also omit
each date from the #88 bound, holding its reference forecasts fixed.
