# Does selecting CETI tags with motion data also select for click rate?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The transfer in #682 lacks a depth endpoint on three whole units, not a
random scatter of missing measurements. The release inventory saw 105
events on three units with no motion and 231 on ten units with it. Test
whether the included units have higher typical median rates. A recording
or inclusion difference could limit transport even for acoustic outcomes.
This audit cannot attribute selection to a tag fault, animal, or algorithm.

Use the same pinned Zaffina et al. CETI 2024 features as #682. Compare
unit medians of median_click_rate_hz across all buzzes. Equal unit weight.
At the unit level measure the fraction of available vs missing pairs
correctly ordered, splitting ties. Null 0.5. Enumerate every assignment
of three missing labels among 13 units and take the inclusive upper tail.
Show every one-unit deletion, the median across within-dive medians, and
a common first-buzz-per-dive sample. Check a rank-sum implementation.
Require score >0.5, exact one-sided tail below .05, both sensitivities
and all omissions above .5 for support. Reject the direction at or below
.5, otherwise unresolved. No random assignment is implied by this
reference. This is an acoustic coverage audit with no temporal forecast.
