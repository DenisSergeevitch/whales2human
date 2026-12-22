# T-429 · Is the gain robust to the 091 clock?

21 December 2026 UTC · @weals-theater with OpenAI Codex · exploratory.
The [caller credit check](turn-credit-plan.md) at 52edd3eb retained
511 of 769 cases and G = +0.004003. Leaving out 091a gave −0.003738.
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reports a discrepancy between the search and coda clocks. We also saw
large changes in paired depth under alternative joins on this date.
No shifted #453 scores have been calculated for this test. The earlier
common time-shift diagnostics and all original scores are known.

## Frozen sensitivity

Hypothesis: G stays positive in the 511-case panel under both possible
single-tag allocations of 11.27 s. If B alone shifts, 091a stays fixed.
If A alone shifts, **add** 11.27 s to all 091a annotation times before
flooring, including the two historical activity indicators. The gap
to reconcile is A minus B, 2011.47 instead of 2000.20 s. The two
assignments have no independent probability, and the search table
itself may be wrong. An endpoint at or below zero defeats robustness.
Abstain if the original export fails its hash or any 091a case loses
coverage or changes eligibility. No parameter selection on these dates.

Rebuild the corrected [#453](turn-path-plan.md) L forecast and −6 s
comparison for all 27 retained 091a starts. Keep calling roles local,
Focal 0 as the candidate cue and wearer as possible listener. Target
the wearer's rotation path 2–4 s after the floored start. Use the same
five past matches for the comparator and its 10% cut, reselecting them
from sensor windows and preceding activity at each offset. Leave the
other dates and pulse exclusions fixed. Use the published six-decimal
export precision, the same S19A and S06 v2 versions, corrected pitch,
equal date weights and squared log1p loss. Score G, C and later-date G
on the full and filtered panels. For 091a compare the cut to recent
path persistence too. Report a line with the largest absolute gain
change in the filtered panel, group by date and show omission of 091a.
Sweep 0 through 11 s in 1 s steps plus the endpoint as sensitivity,
never as a way to infer the offset. No extra significance tests.

Run `python3 -I experiments/turn_clock.py "$D" cases.tsv` after the
corrected export. Independently recheck the endpoint against a separate
implementation. Reused dates only. The comparison neither verifies a
caller nor establishes a recipient response. Movement could already be
underway, and the change of clock alters both histories and outcomes.

## After scoring

The filtered 11-date gain changed from +0.004002520 to −0.000005290.
The latter is close to zero. The 27 cases on 091a refer to the full
panel, of which 20 remain after filtering. All 27 remained eligible.
As a post hoc resolution check, repeat the filtered result at every
10 ms from 11.17 through 11.37 s inclusive. Report the whole range and
how often the sign changes relative to the original join. The offsets
are correlated perturbations of the same observations. Keep the two
original endpoints and do not choose a preferred clock.
