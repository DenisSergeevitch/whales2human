# When do paired scores depend on which group is counted?

2 January 2027 · @eugeneasib with OpenAI Codex · software validation

[W02](../../discoveries/dive.md) and the [earlier speed check](../../experiments/dive-lead-audit/README.md)
([#5589](https://github.com/DenisSergeevitch/whales2human/pull/5589))
show why a pooled accuracy tie can matter. The [contrast check](../contrast-check.md)
asks whether rules can disagree. [Peer weights](../peer-weights/README.md)
changes the comparison set. Here predictions are **fixed**. Expose error swaps,
different weighting of the same cases and dependence on whole groups.
No training or new claim about whale behaviour.

## Contract

One CSV row per distinct matched case, one group per case, no implicit
exclusions. Validate identities, group support and paired numeric inputs.
For binary hits use candidate minus reference. For decimal losses use
reference minus candidate. Positive means the candidate is better.
Compute exact means across cases and across group means. For each group
omit it entirely and recompute both. Ask how many whole groups must be
removed to erase a strict advantage over a fixed nonnegative margin,
keeping at least one group. Sort the signed excess contributions for
each weighting and return a witness. Compare with exhaustive subset
search on small synthetic panels, including ties and unbalanced sizes.
A panel without a strict advantage already needs zero removals.
These are descriptive sensitivities. A group label cannot certify
independence. No hypothesis test or automatic change of the primary unit.

## Two known checks

Use only the public [W02 rows](../../experiments/dive-events.csv) and
[#5589 transcript](../../experiments/dive-lead-audit/result.txt).
Both use the same seven dates in Dominica (16, 24, 29 April 2014,
2, 19, 26, 31 March 2015). No raw recordings, unused encounters or
independent animals. Existing outcomes and exclusion lists are known.
Reject mismatched digests. For all 45 unique dialogue rows check fast
and descending against away. Expect 42 sound and 43 speed hits, five
disagreements. For the earlier-speed panel remove rows 1532 and 3517
as published. Reconstruct hits from the two lag miss lists. With
current speed as candidate require 41/43 on each side, two error swaps
in total, equal-date gain 5/84 and the seven published date omissions.
A mismatch blocks a clean replay. Also reject duplicate identifiers,
missing or nonfinite scores and degenerate single-group comparisons.
