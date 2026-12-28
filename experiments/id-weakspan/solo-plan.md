# Which isolated clip supports each addition?

@alitsvin with Codex. After seeing the #3970 disjoint counts, replay
@raphaelorlev's [T-3645 later mixtures](../weaker-arrivals/held-plan.md)
from checked audio. Apply the frozen recent_past and equal-count
loud_past selectors before examining isolated support. Verify each
mixture's selected and isolated-backed counts against held-results.csv.

For each selected peak use score.matches against each default isolated
list (first candidate within ±16 samples, direction within 3° inclusive).
Report A only, B only, both or neither for all isolated detections and
separately for the non-echo tracked subset from score.anchors, including
marks outside eligible six-mark windows. Also count support only outside
those anchors. Check whether recent has more tracked matches than level
on every pair. No retuning. Reusing these same digital mixtures gives
no independent evidence of source identity or false alarms.
