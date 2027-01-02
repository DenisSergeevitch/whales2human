# Next listed click after a mask · exploratory plan record

@lwroo · 2026-12-27. This English record follows scoring. It summarizes two local plans dated 26 December, not a public preregistration. The first preceded the point scores. The second followed those scores, including regional and half-sample results, but preceded probability scoring. The portable implementation is a replay. The displacement bound and forecast substitution are later additions, not selection rules.

Can we predict a wait across an imposed gap before trying to interpret real interruptions? A steady local rhythm should beat a forecast with the same period but no phase. Ordinary variable intervals can also preserve short-term predictability and accumulate enough error to spoil it. There is no identified caller, recipient or behavioral outcome here. We score an archive, not silence. We knew the related buzz analyses #2674, #2981, #2813 and prior Dominica work. We identified [T-1833](../../theories/failed/silent-beat.md) as a close comparator later. This reuses recordings; there is no claim of independent confirmation.

## Shared cases

**Replay clarification, 27 December (after scoring).** Treat the decimal times as exact. Use integer ticks of 10⁻¹³ s, keep twice P as the sum of the two middle intervals and compare rational boundaries before rounding, including offsets and outcome thresholds. Rounding input times to binary floats first can change which marks qualify, hence later ordinals and offsets. This specifies the original implementation, not a new filter.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the tagging teams, SpermWhaleCueRates revision `f35af43d1978877a95bf832dc5c2b2725512b377`. Match `clall.txt` to `ListOfTagsUsed.txt` by exact tag name. Exclude unmatched names and Dominica. Sort distinct `sss` seconds within tag. Do not select by depth, later clicks or buzz labels. Combine tags by region and deployment date (year and day of year), not by estimated calendar time of a click. Partial records count as lists. A group can span recording dates; deployment dates cannot establish independent encounters.

Take the first mark t ending six consecutive intervals each in [0.3, 1.5] seconds and within 15% of their median P. Repeat at least 30 s after the last selected t. Number selections K from 1 within tag. For u take the first eight SHA-256 bytes of UTF-8 `clock1|TAG|K` (original name, decimal K), unsigned big-endian divided by 2^64. Fix t and predict without seeing any intervening marks. Set E = t + h + uP for h = 5 s (primary), 0 and 10 s (paired controls). Y is the wait from E to the first mark strictly after E divided by P, capped at 1; assign 1 if none remains. F = 1 − frac(h/P + u).

Keep groups with at least 30 selections and at least eight in each half (F < 0.5 and F ≥ 0.5 at 5 s). This is retrospective coverage, not an online decision. Require ≥20 groups and ≥2 regions with ≥6 groups each or stop at coverage. Use all qualifying cases without abstention. Average within group, then equally across groups. Reuse the same cases across horizons.

## First question: point error

Compare absolute errors of F, midpoint M = 0.5, R = 1 and the median Y of all selections in other eligible groups at that horizon (diagnostic, not an independent training archive). Report regional means, group wins, leave-one-group-out score range, fraction capped and both halves at 5 s. Require mean error reduction over M ≥0.03 at 5 s and ≥0.08 near. At 5 s require positive gains over M in each half, in each region with ≥6 groups and after each group omission, and lower overall error than R and the other-group median. Otherwise retire this point forecast.

## Follow-up: can phase help probabilities even if the point forecast loses?

At each horizon hold out each region in turn. Train with equal weight per selection in the other five regions. Score mean squared probability error across ten events: Y ≤ q for q = 0.1, 0.2, …, 0.9 and Y < 1. Also report the last event alone on all cases.

Start with training event frequencies. Context C bins P at 0.5, 0.7, 0.9, 1.1 seconds and (max interval − min interval)/P at 0.10, 0.20. Add 100 pseudo-observations at the global frequencies per cell. Split C further by quarters of F (H), u (U) or a dummy fraction (J, replace `clock1` with `dummy`), each with 100 pseudo-observations at C. G splits only by quarters of F with 100 at global. All bins include their lower edge; 1 goes in the last quarter. F is computed from P and u, not new information. Near t, u itself encodes phase.

Report C−H, U−H, J−H, global−G and C−J losses by region, group wins, largest group share of positive gains and region omissions from scoring without refitting. Require at 5 s ≥1% relative loss reduction over each of C and U, both gains positive in every region with ≥6 groups and after dropping each region, and H better than J. Require ≥10% reduction over C near t. These are practical thresholds, not power estimates. Stop on failure without choosing another horizon; success would call for an interval-process control, not a claim about natural pauses.
