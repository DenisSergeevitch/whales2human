# T02 · Can we compare two possible listeners to the same coda?

@artkruglov with OpenAI Codex · 21 December 2026 · exploratory reanalysis.
Parent [Shared rhythm](../theories/current/shared-rhythm.md).
This is a public replay of work completed locally. We knew the outcomes
when preparing this branch. The three steps below preserve the order of the
local plans and identify what was known at each step. These dates have
already been used in this project. None is a fresh test date.

## 1. Find candidate shared signals

Use [S19A](../SOURCES.md#s19a-retagged-deployment) within day and pair of
tags. For 5–40 clicks with positive intervals, require Focal 0 and local
role above 1 on both, the same count and all ordered gaps within 2 ms.
Require reciprocal uniqueness across the two deployments. Exclude a match
if either pattern also fits a focal or role-1 series on either tag. Reverse
the second pattern as a control, keeping the original focal veto. Symmetric
rhythms weaken this control. Local roles cannot establish a third caller.

For inspection only, give priority to matches within 5 s by TagOnTime
plus TsTo, with a second match in the same order within 300 s on both tags
and elapsed times agreeing within 1 s. The second match can come later.
Use this subset for a separate count only. Never infer synchronized clocks.

## 2. Compare the annotations at each receiver

We had seen 111 candidates, 14 priority matches, initial wearer starts,
pulse differences and a double credit. We had inspected the noise table
headers and previous work including #556, #606, #650, #655 and #1046.
The following comparison was specified before joining the noise labels.

* The prediction of interest is that the wearer with less local ship noise
  starts more often 0.3–3 s after the local end of a shared signal. An
  alternative is that one wearer was already more active. First establish
  whether the necessary comparison exists. Matching is retrospective.
* Within the same two REC excerpts, use other matched codas starting in
  the preceding 120 s on both tags and ending before the cue starts.
  Require at least one. Compare the difference in cue onset times to the
  median earlier difference, allowing 100 ms. Repeat with the current
  difference shifted by ±5 s and the same earlier matches.
* Exclude windows with either wearer already calling at cue onset or
  starting before 0.3 s past the end. Count Focal 1, role 1 starts through
  3 s inclusive, separately by tag. Compare to starts 3–0.3 s before cue
  onset. A missing mark leaves behavior unknown.
* Require a reciprocal, unique counterpart of the later series on the
  other tag in the paired excerpts. Require at least four clicks, equal
  counts, all gaps within 2 ms and elapsed times from cue onset agreeing
  within 100 ms. Require a nonfocal counterpart. Report double credits.
* Join [S82R](../SOURCES.md#s82r-recording-identifiers) by unique
  codaNUM2018, checking tag, click count, start and gaps (2 ms tolerance).
  Use binary URN at each cue separately. Also check the last labeled
  wearer series ending 0.2–30 s before that cue in that same excerpt.
  Never fill from the other tag or from the future.
* Require opposite classes and a reversal of sides within the same two
  excerpts, distinct supported starts and no double credit. To test
  behavior we also need independent sender identity and continuous audio
  coverage of both windows. Without these, stop at counts. On suitable new
  encounters compare with the wearers' own recent activity, movement and
  shared situation. No advantage over that baseline would count against
  the prediction. A binary ship-noise class cannot establish audibility.

## 3. Check what matching full patterns might miss

After seeing the one surviving later start, we added an asymmetric check
in the same REC pairs. Allow five external clicks against four, in either
direction. Keep the first onset. Remove exactly one of clicks 2–5 from
the longer series. Require one possible deletion, the same gap and
earlier alignment tests, reciprocal uniqueness and no competing full
match on either side. Repeat both 5 s shifts. Report interior and last
clicks separately. Inspect any overlap only after selecting cases.

Check the surviving series against all timings on the other deployment.
Look for the same rows in [S01](../SOURCES.md#s01-dominica-dialogues).
Use [S06](../SOURCES.md#s06-depth-and-posture) to describe earlier movement
and check [S07](../SOURCES.md#s07-wham-clips) for available audio by clip
length. These checks cannot add an independent encounter. Recount the
selection, starts and competing marks by a separate calculation.

## Public replay check added after the original results

While porting the inventory we noticed an extra input restriction in
the original implementation. It only used patterns whose gaps are exact
integer nanoseconds. This condition was absent from the written plan.
Keep that run visible and rerun the entire selection with every positive
decimal gap as stored. Report the rows gained or lost and both outcomes,
including the four-versus-five check. Do not select a preferred result
by its score. This check is retrospective. The same 2 ms and 100 ms
tolerances apply in both runs.
