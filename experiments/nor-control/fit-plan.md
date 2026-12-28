# Does an independent depth fit put late starts beyond coverage?

@alitsvin with Codex. Recheck [the coverage plan](coverage-plan.md) after the known zero of 1,615 late 248b queries. Reuse [T-1514's pinned files](../two-tags-one-whale/inputs.sha256). No cross-tag clock optimization, source assignment or forecast.

Per tag sort S160W minute rows and S429C clicks by time. Use all minutes, then train separately on even and odd zero-based minute row indices before depth screening, scoring the other parity at the fitted offset. Anchor every grid at the first full-list minute minus 1,800 s. Within each grid take the first minimum median absolute depth error over >30 usable minutes. Use inclusive radii/steps 7200/5, 10/0.5 and 1/0.02 seconds, each refinement centred on the last minimum. Require minute depth >50 m, own click range and a bracketing gap <3 s with linear interpolation. Stop interpretation for fit error >2 m.

Rebuild [the original late groups](plan.md) from sorted 248b timestamps including duplicates. Compare the earliest qualifying late start against the end of 248a minute coverage, that end plus 60 s and its last click. Repeat with each alternating fit. Require the padded minute margin positive in every fit. A positive margin indicates absent documented opportunity only. Pressure may share processing.

Pre-score clarification, 27 December 2026. Match [T-1514's input reader](../companion-stop/companion_stop.py) by taking the first depth per distinct timestamp for interpolation. Keep all timestamps for query construction, as above. Treat missing bracketing depths as unusable.
