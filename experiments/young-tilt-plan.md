# Do young whales tilt like an adult after a quick opening?

@Waland2 with OpenAI Codex · exploratory · [paired movement](../theories/current/convergence.md).
[Earlier depth work](https://github.com/DenisSergeevitch/whales2human/pull/238)
found both tags already rising on nine matches. This time require a named
adult caller A and predict just B's pitch, in degrees, four seconds from
the third click reaching B's recorder. Does a shorter first-to-third span
predict **more** alignment with A's earlier pitch, especially for young B?
Both may simply continue a common maneuver.

## Freeze before pitch scores

Use [S-T18 Table 1](../SOURCES.md#s-t18-tag-wearers) life stages, never
acoustic estimates of age. Develop on adult pairs 119a/b, 090a/b and
adult Fork to juvenile Tweak (078a/c). Separately replay once on 091a/b
(adults) and Jocasta to presumed first-year calf J (133a/b). Adult pairs
include both directions. One encounter per date, no microphone repeats.
The latter dates are [spent](README.md#which-recordings-count). No tuning
or claims of fresh replication. I saw prior reports including #49, #238
and #244, field assignments, file inventories and rough counts from the
two opening gaps (6 and 10 possible adult to young links). No pitch
outcomes inspected for this test.

- Use Assayag et al. S19A tag-local seconds. Match the first two gaps
  (each ≥15 ms, within 1 ms across tags) in the unique modal rounded
  onset-difference second with ≥5 links. Check displaced seconds. Exclude
  ambiguous links, shared marks within 2 ms through click three on either
  view, and conflicting wearer credits including other views. Require A
  role 1, focal, correct ID, B nonwearer label and ID zero with no positive
  flag (133b lacks flags). Check against Sharma et al. S01 by REC and
  prefix with allowance for the known 133a origin difference. These are
  retrospective labels. Each recorder's own mark anchors its local sensors.
- Use Jacobs et al. S06 v2 pitch and pressure. Trailing one-second medians
  through the last sample at or before each time. Require finite windows,
  190 s history and four seconds follow-up with W02 release buffers.
  Keep all qualifying openings, also thin to decisions ≥4 s apart on both
  tags. No inference from unmarked gaps.
- At B click three find the five nearest earlier states of the pair
  10, 15, …, 180 s back, using the same lags on A from A click one.
  Euclidean distance on each whale's depth / 10 m, pitch / 10°,
  preceding 4 s changes in depth / 4 m and pitch / 10°, plus local
  annotated starts in 10 s / 5. Tie to recent. H = B pitch now plus
  median subsequent four-second pitch change at those earlier states.
  P = A pitch at click one. Compare H, persistence, and fixed alignment
  H + .25(P − H) with pace H + w(P − H), w = .20/(.40 + s), s the
  span in seconds at B. This gives the same weight at two 200 ms gaps,
  more for faster calls. No fitted weights.
- Primary saving = fixed minus pace mean absolute error, average within
  date then equally across young dates. Also apply the same update on
  adult dates. A useful age-specific rule must save ≥0.5° on average
  for the young, beat H and persistence, improve both young dates and
  outperform the adult saving. At ≥4 scored young openings per date a
  nonpositive saving on either retires this rule here. Missing support
  or smaller or unstable advantages are inconclusive. Two young dates
  cannot identify an effect of age separately from pair and situation.
- Check date and 60 s block deletions, same-direction within-date cyclic
  span rotations (require upper tail ≤.05 for a candidate), and ±0.5 s
  sensor shifts. Was B already moving toward P in the four seconds
  before onset? Check those that were not. Report misses, exclusions,
  individual exceptions and the best constant weight in hindsight.
  Recount independently from the originals. No search for a better cutoff.

Planned replay from root with inputs outside the checkout and versions
in [SOURCES](../SOURCES.md), Python 3.14, NumPy 2.5.5 and SciPy 1.18.1.
Run `python3 -I experiments/young_tilt.py "$D"`, then repeat with
`--later` after the rule and checks are frozen. Print one line per
decision with source lines, forecast errors and direction of the miss.

## Assignment audit before any pitch scores

Four of the six apparent Fork openings also use marks credited to a
different role on her tag (S19A lines 1350, 1353, 1356, 1397). Removing
them leaves at most two. Keep the original floor and verdict. As a
separate sensitivity, hold recorded histories fixed and compute the
range of savings including **every subset** of the collisions on
each date. Also bound the largest possible saving from changing weights
by the average absolute change in forecast. This last bound holds for
any future pitch. Check the conflicting times, within-click pulse
spacings and extra rows in the other release. Do not relabel a whale
from its pulse spacing.

Implementation conventions fixed here. One second means (t−1, t].
Block by the left tag's third click in file minutes. Rotate separately
by caller including zero, and move either or both sensor clocks.
Compare B at onset and four seconds earlier with A's onset pitch.
Keep only positive gaps up to the first invalid one. Check S01 by
start, recording, role and opening gaps (1 µs gap tolerance). Reject
duplicate wearer credits anywhere that day using the project's full
gap rule. This last retrospective exclusion is separate from prediction.

## After development, before later pitch scores

At `3ab1ced`, fixed → pace MAE was 8.815 → 8.121° (119),
12.801 → 13.465° (078), 8.035 → 7.726° (090). Only two clean
juvenile forecasts. Keeping all six still lost 0.019°, but subsets
reverse the sign. On 090 history alone was better than both.

Can a different strength rescue the direction? For each date also
compute the **minimum in hindsight** over all weights between zero and
one that never increase with span. Compare to the best single weight
on the same cases. This diagnostic was suggested by the opposite
errors on the two clean juvenile cases. It uses outcomes and cannot
supply evidence for a new forecast. No change to predictions, support
or decision rules. Check all same-direction cyclic shifts across the
two young dates jointly with each date weighted equally. Separately
show the result of dropping each date, including the age contrast.

## After the separate replay

Frozen at `d5ae3c1`. Both later dates lost (091 by 1.092°, 133 by
1.069°). The checker needed the all-day duplicate rule on four
091 cases. The scorer already excluded them. No primary scores changed.
On 133, S19A 3689/3751, H and both blended predictions exceeded 90°.
Keep those errors. As diagnostics clip each delivered pitch to ±90°,
then separately clip H before blending or use B's latest pitch as
the anchor. Check the two calf stretches separately, check pulse
spacing agreement, and replace future samples to test leakage.
The young comparison remains under the planned support floor.

## Same adult, different recipient

Fork is the only adult linked as caller to both a young and an adult
recipient in these pairs. As a post hoc check before splitting scores
by caller, report the unchanged 078a → 078c and 090b → 090a forecasts,
span ranges and wins side by side. Hold caller identity constant while
showing the remaining date and activity differences. No new prediction
or change in the verdict.
