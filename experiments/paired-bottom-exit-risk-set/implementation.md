# Implementation notes fixed before scoring

2026-12-29 · PR [#4945](https://github.com/DenisSergeevitch/whales2human/pull/4945) · No score has been run.

Use exact centiseconds for the published clocks. A local one-second label is invalid if its interval overlaps a fault with the planned one-second margins. An observed entry needs valid labels immediately on each side of the boundary. At the end of follow-up, a boundary exactly 180 s after index counts if there is valid coverage through that boundary. A clock sensitivity needs the same support as the primary comparison and a positive lower bound. For Apr 1 apply the 091a skip in each sensitivity. The code pins the three public Git blobs by ID at the plan’s base and prints each matched index and outcome.
