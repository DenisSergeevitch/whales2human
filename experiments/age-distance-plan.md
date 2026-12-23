# Does a shorter opening predict younger whales drawing in?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory

One birth, 8 July 2023. [#237](https://github.com/DenisSergeevitch/whales2human/pull/237)
tested total contact counts. [#64](https://github.com/DenisSergeevitch/whales2human/pull/64)
proposes turning. Test **relative distance to the newborn at the same
instant**, holding the shared situation fixed across ages. A tighter
group could bring everyone closer. If a quick coda especially predicts
young animals closing in, it should also improve this contrast.

## Freeze before joining

- I have seen the papers, plots, ages, file spans and earlier PRs, including
  the negative group result. No linked age scores yet. No model fitting,
  no independent split or replication within this encounter.
- [Aluma et al., S05](../SOURCES.md#s05-birth-encounter), Haifa CSV
  `a5be2fc8…` and family history. Young = Aurora (2016), Accra (2017),
  Ariel (2018), Young of Year. Older = Atwood, Lady Oracle, Fruit Salad,
  Rounder, Soursop and Snow (pre-2005 or older generations). Omit Allan
  (15, subadult male), and examine dropping the mother. No inferred ages
  from sound. [Maalouf, DelPreto et al.](https://nul.repository.guildhe.ac.uk/id/eprint/2887/)
  accepted PDF `8362ef3a…` Fig. 4E gives projected mask separations in
  newborn lengths. The newborn can move too.
- Every 10 s since birth completion within the plotted post-birth and
  end panels, use the nearest actual marker within 1 s at −13 and −3 s.
  Predict +10 s with the same tolerance. Do not bridge panels or impute.
  Require two visible members of each class with history and follow-up,
  allowing any one source to be removed. Count missing history and
  follow-up separately. Score all simultaneous young/older pairs,
  averaging **within time first**, then equally across times.
- [#237 clock readings](https://github.com/vezmenov/whales2human/blob/0073e3416b4288eb7e5377bdd0182b56bc423b35/experiments/newborn-contact-plan.md)
  in seconds from birth for CETI23-282, 283, 292 = 1185, 1618, 9800.
  Take the last fifth click in (−75, −65] s within one file's marked
  span (first through last start), four positive gaps, later CSV row on
  ties. This leaves at least five seconds under a ±60 s origin error.
  No qualifying row means abstain, never silence. Screen other annotated
  clicks within 2 ms of any of the five as a sensitivity. A single
  hydrophone cannot verify path, exclude echoes, establish reception or
  link the source to a filmed whale. Do not use role numbers as names.

## Decision

For each animal project half its last ten-second change forward
from the latest gap, floored at zero. Forecast young minus older
distance at +10 s. From the projected young distance alone subtract
`0.25 × clip((1 − opening_seconds) / 0.5, 0, 1)`, still floored at
zero. Thus [W02](../discoveries/dive.md)-speed calls get the full
quarter-length, spans ≥1 s get none. Compare mean absolute contrast
error against unchanged projections, holding the latest gaps, a
constant quarter off the young and applying the cue to both ages.
Report every time and miss. Also test already closing vs other pairs
and a nominal short lead (−15, −5] conditional on exact origins.

Retire this **forecast** if it saves ≤0 over projection at ≥12 times
with ≥5 changed times. Candidate only at ≥.02 lengths saved, beating
all alternatives, positive after deleting each occupied minute and
each individual and under every possible caller exclusion. Compare
with all cyclic rotations of the opening weights within each file
(preserve order among eligible times, require ≤5% as good including
identity). Else inconclusive. Bound the saving per time by skipping
none or any one whale as the possible emitter, then average extrema.
These are sensitivity bounds, not source assignments. No general age
effect can be identified here. Recount independently from PDF and
acoustic locators, inspect exceptions and log changes before rescoring.

Planned replay from the root with external inputs:
`python3 -I experiments/age_distance.py "$D/birth.pdf" "$D/Haifa.csv" --details`.

## Before scoring · reading the time axis

Figure 4E prints rounded minute labels. Its ticks are not exact
whole minutes (23, 25, 27, 28 at nearly equal spacing). Anchor the
first visible point of each stretch to the first corresponding
visible marker on Figure S8D's linear clock as read in
[T-237](newborn-contact-plan.md). Use the common scale from the
first stretch and check all other times. Use the closed span of
plotted points in each stretch for the grid. Closest mark per whale,
earlier on ties. Ignore missing rows. Define "already closing"
as a reduction in young minus older distance over the history.
Report the count with both whales observed at exactly the same
sample indices. Omit each individual from the existing comparisons
without replacing it or reapplying the two-per-class floor.

Also report the primary rule with each acoustic origin shifted
together by every integer second from −60 to +60. These reissue
the rule under other clocks, whereas the primary keeps its specific
cues even if their true lead varies. Inspect the short lead the same
way. Shifts and shorter leads test sensitivity, never select a clock.
Recheck removing the pilot-whale encounter minute (24:32 after
delivery, Aluma et al.) and test timing shifts of the video grid.
No contact values used, no joined score seen.

## After first scores · sensitivity only

At `5fa9497` the 38 times cost 0.963124 lengths with projection
and 0.967379 after the cue, against 0.943106 holding. Short lead
0.951106 → 0.948982 on 37, reversed on removing competing marks.
Caller exclusion can change the overall sign. Retire the primary rule.

Could a different strength or the zero floor explain this? On these
same times, bound the best hindsight fit of **any** non-increasing
reduction with increasing span (zero to a quarter, no requirement
of zero above one second). Also let every time choose its own
reduction with knowledge of outcomes. Compare with holding and
check applying the original cue directly to holding. Check the
subset with both projections ≥.25 so the floor cannot distinguish
the two ages by itself. At 1570 s inspect every changed pair, same
frames and possible source exclusions. Verify the video calibration
and the score separately. These are diagnostics of the original
result, with no new test set or change in verdict.

## After recount · time checks

Using the S8D dots themselves for time rather than the fitted 4E
axis changed the nearer frame around 1957 s (also 1687 s for short
lead). The primary loss persisted, 0.952566 → 0.956525. With the
original axis the separate calculation matched all 410 primary and
409 short-lead contrasts. Monotone hindsight 0.955798 and unconstrained
by tempo 0.925082 on the original 38. Preserve both clock readings.

The −13 to −3 history is usually **after** the call. To check for
closure before it, look back a further 140 s in the primary pairs
(−153 and −143 s, same tolerance, check against the first click
even at the earliest assumed offset). Report unavailable pairs
and re-score by earlier direction. Check how often a positive
adjustment is available at 1570 s across the existing clock shifts.
These are retrospective descriptions only.

## After the integer shifts · fractional seconds

The guarded rule saved at most .01131 lengths at integer shifts,
the short lead .02314. [T-322](https://github.com/DenisSergeevitch/whales2human/pull/322)
found that integer shifts missed changes in the group-contact score.
Check both of our windows at **every** common shift in [−60, +60] s
by scoring each file and fifth-click boundary and one point between
successive boundaries. Report coverage, the range of savings and
duration reaching .02 against projection, also requiring a win
against holding. Recheck eligibility and nonzero reductions at
1570 s for the guarded rule. Keep the original verdict and clock.
This is a sensitivity check using outcomes already seen.
