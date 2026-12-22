# Does pooling the previous coda’s delays capture the entire next train?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#660](https://github.com/DenisSergeevitch/whales2human/pull/660) used
two earlier starts for a calibrated next-onset window. #513 checked
arrival five, #616 depth samples. We know previous onset results.
Here a single earlier train supplies **one** shift for the next complete
train. Is the shift minimizing worst error on the earlier train better
than holding its last lag? Erratic edge marks could make pooling worse.

1. Use the retrospective [S19A](../SOURCES.md#s19a-retagged-deployment)
   linked catalog (≥4 clicks, complete positive gaps within 2 ms each,
   same date and count, reciprocal uniqueness by tag pair). No training,
   names or behavior prediction. At the next marked onset on A (first
   tag alphabetically), take the most recent linked start ≤30 s earlier
   whose last A click is at least 0.5 s behind. Abstain on ties. Freeze
   before any target interval, target delay or credit. Check completion
   on B after scoring. Report missing links, no absence inference.
2. Apply each frozen B−A shift to every A click as it appears. One hit
   requires **every** B mark within ±1 ms. Compare midrange of previous
   shifts (halfway between minimum and maximum) against last click, first
   click, median and a move equally far from last in the reverse direction.
   Separate failures unavoidable even with a freely chosen target shift.
   Quantify the upper bound if allowed to pick any delay inside the previous
   range with hindsight.
3. Score proportion by date and average dates equally. Retain midrange
   for a gain ≥5 percentage points over last and above each rival, positive
   versus last after each date omission. Require ≥50 targets over ≥3 dates
   else inconclusive. Retire a miss at sufficient support. Show failures,
   individual locators, dominance and grouped dependence. Independently
   recompute.
4. Challenge with 0.5/2 ms radii, ≥6 previous clicks, same single credited
   wearer on both links, disjoint earliest pairs and a catalog with a 4 ms
   per-gap criterion. Selection on gap similarity, timing errors, changing
   paths and noisy local labels limit interpretation. Conditional on
   supplied correspondences, no test of real-time detection.
