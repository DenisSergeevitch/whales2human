# Checks after inspecting the first comparison

The primary results and thresholds stand. The two searches agree on only
39/117 A quiet overlaps. Even isolated trains near a loud neighbour look
more often missing. These follow-ups are diagnostics, not new success tests.

* Compare quiet overlaps directly to isolated controls within one second
  of a train at least 6 dB louder. Check robustness to requiring that both
  algorithms classify each side the same way (including the loud rival
  for overlap, and neither finding a rival for isolation). List discordant
  examples. Also count coverage in the loud partner, one quiet target
  per loud train. Exclude parallel rhythms and close clicks, and check
  high regularity and possible longer streams without assigning species,
  caller, click function or identity to the candidates.
* Use one real background from each file and a rotating pool of acoustically
  isolated five-click templates found by both methods. The same five clicks
  play alone, under a +12 dB train with a different pulse lag and at least
  20 ms between sources' clicks, or with the louder first click arriving
  5 ms earlier. Include a louder-only control and a delayed quieter copy.
  Test levels 20, 26 and 32 dB above background. Recover at least four
  clicks within 1 ms in a single detected train. Report how often both
  sides are recovered with the specified contrast. Use no worksheets in
  these audio probes. This is a detector test on selected examples.
