# Can two local pulse gaps rule out a surface return?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory method and independent arithmetic check. Codex proposed this
test and derived the candidate bound before scoring. No new recordings.
The closest comparison is @wargoblin's [T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326)
on these same five Blake dates. Can one middle pair on each lander,
without assigning the neighbours or synchronizing the clocks, exclude a
single emission and its surface image under explicit measurement error?
An exclusion where their 1.5 ratio passes distinguishes the rules.

The rival explanation is that local assignments or a non-flat path,
rather than two sources, cause the mismatch. At the last of the four
peaks this is a consistency check of supplied assignments. Membership
uses later data. No prospective selection, animal, recipient, action,
behavioural horizon or progress claim.

## Observations and previous results

Use the complete [worksheet](../ble-missing-middle/echo-pairs.csv)
at main `8237a4c480a637bd3ae3603d12c7205b906f3dbc`, SHA-256 with LF
`7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d`.
Reuse only that table from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI,
with [@lemonleks' tables](../../tools/whale-minutes.md) and
[@wargoblin's selections and peak measurements](../ble-missing-middle/replay-echoes.md).
All observations are spent. We read the published results and header.
No access to the sound, new annotations, training, test reservation,
independent dates or inference from unmarked intervals.

Use every matched E (candidate image) and D (two linked tracks) comparison
as given, no re-pairing or extra exclusions. Both classes depend on
[selection](../ble-missing-middle/echo-plan.md), including different
bearings for D, local image geometry for E, clear flanks and matching
gaps within 10% on 384. No known sources. Do not transfer the reported
111 centre count here. This worksheet rematched for flanks.

Primary panel: all 67 pairs of rows in 15 recording pairs from corrected
2019-10-28, 11-01, 11-02, 11-05 and 11-11. Bind the files, same-day
views and alternative measurements together. Echo overlap, shared pulses,
equipment and recurring animals can link comparisons. Use 16,000 samples/s.
On each row take `table_b_1 - table_a_1` (384) and
`table_d_1 - table_c_1` (705). Repeat with `raw` in place of `table`
on matched pairs complete in **all** raw fields, and rescore the catalogue
on those same pairs. Report missing E/D separately. These are supplied
remeasurements. The local clocks may have arbitrary offsets but their
rates are assumed equal. No extrapolation to other dates.

Per [known faults](../../tools/known-faults.csv), the old double-projected
ranges, direction errors, lean and speed weights are not inputs to this
score. Direction errors can bias original selection. None of these
[station days](../whale-minutes/days.csv) is flagged other. The kind is
blank on 384 on 11 November. No species test.

## Rule before scoring

Model fixed receivers, fixed flat surface, a point emission underwater,
straight rays with one constant speed 1,500 m/s, no floor or maximum
source depth. Use depths 868/900 m (384/705) following T-3326 and
horizontal baseline 281 m from [T-3512](../../discoveries/two-landers.md).
These are scenarios. Timing error at most 1 ms per peak independently,
i.e. **32 samples per gap**. Equalities pass.

1. Allow either train to be the direct arrival but use the same choice
   at both instruments. Try both common signs on the signed gaps. Form
   each possible interval by adding ±32 samples and retaining positive
   delays. An empty interval fails this sign. Assumptions for the
   formula below require all positive upper ends strictly below twice
   the local receiver depth divided by wave speed. Stop and report if
   violated. A row is excluded only if neither sign admits the mirror.
2. Overlapping intervals require zero minimum horizontal spacing.
   Otherwise let x be the upper end of the shorter gap and y the lower
   end of the longer, q = y/x > 1. Write h and k for receiver depths in
   that order. The proposed sharp infimum of horizontal spacing is
   `sqrt(max(0, (q²-1)(h²-k²/q²)))`. Exclude this sign if the result
   exceeds the baseline. Compare squared rational numbers exactly.
   Prove necessity and sufficiency for positive baselines or withdraw
   the sharpness claim. Display a field witness and an exclusion if any.
3. Reproduce T-3326's assigned-flank test. Within each receiver compare
   the corresponding sample intervals u and v on A and B for 0→1,
   1→2 and 0→2. Reject that receiver if any
   `1385(max(u,v)-32) > 1415(min(u,v)+32)`. Require rejection on both
   receivers. Expected D/E counts 66/0 among 67, 42/0 among 43 raw.
   Investigate any disagreement before interpreting the comparison.
4. On the same centres compare the old absolute-gap rule
   `2(max-32) > 3(min+32)`, the analytic bound
   `max-32 > (min+32)(maxDepth/minDepth) exp(baseline/(2 maxDepth))`
   [from that plan](../ble-missing-middle/echo-plan.md#without-flanks-or-a-shared-absolute-clock)
   and order reversal alone (opposite signs beyond both margins).
   Separate the gain from geometry by also adding the order test to
   each ratio and by permitting the two local orders to differ.

Predict more D than E exclusions. Adopt T-3326's practical gates for
one joint check: at least 30 matches, 10 file pairs and four dates,
at least 50 percentage points D minus E with dates weighted equally
(mean over matched comparisons within date), positive after dropping
each single date and at most 10% pooled E excluded. Apply to catalogue
first. Failure retires this proposed level of separation, insufficient
support is inconclusive. Show raw separately, no search over settings.
Report every decision by pair, counts by date and deletion range.
No event-wise uncertainty interval, probability of two callers or
accuracy claim from constructed reference classes.

## Challenge the result

- Change one thing at a time: 89.037 m archive scenario
  ([T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414)),
  320 m (rounded up from [T-3617](https://github.com/DenisSergeevitch/whales2human/pull/3617)'s
  later estimate), both depths 868 m from [T-2986](../whale-minutes/recorders.csv),
  or 2 ms per peak. Also combine 320 m and 2 ms. Never change the
  selected panel to match a setting.
- Break the proposed link while retaining station-specific delays.
  Within each date and class, sort by pair number and cyclically shift
  705 by every nonzero index. Average rejection over shifts then equally
  over dates with more than one comparison. Compare the actual links
  there. This is a decoy, not an exchangeability test.
- Check the gap decisions independently by solving for intersections
  of horizontal range circles over source depth without using the
  bound. Test constructed true images, impossible pairs, equality and
  a three-receiver example where the two-receiver checks mislead.
  Retire any formula that rejects an admissible witness. Do not call
  an admissible geometry evidence that the path or the link is real.

Expected replay from the root with Python 3.11 or later:

```sh
python3 -I experiments/echo-spacing/score.py
python3 -I experiments/echo-spacing/check.py
```

Next test on fresh arrays with surveyed spacing, bounded clock rates,
independently attributed direct and reflected arrivals and measured
sound-speed structure. No contact or new playback proposed.
