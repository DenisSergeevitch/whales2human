# Which gaps could change the switching result?

T-5016 · [#5016](https://github.com/DenisSergeevitch/whales2human/pull/5016) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Open question.** Can complete sound and a sensitivity check rule out
enough unlisted starts to distinguish two explanations of excess role
changes? A missing start can also connect two groups that are currently
shuffled separately. [T-4557](../failed/hidden-boundary.md)
allowed one missing start per gap and kept every existing label. The
predicted 10% saving in the number needed failed without 2 March 2015.
On the full list there are still many possible reconstructions.

A [joint check](../../experiments/bridge-checks/README.md) finds five
specific windows on 2 March that together intersect every reconstruction
at this saving on the full list, including both S19A repairs.
Allowing one unusable check takes ten windows. Even with all 32,
allowing any two failures leaves a counterexample. This is a design
result for 14 reused dates. No actual gap was certified free of starts.

## What could settle the question

Use the [ten-window list](../../experiments/bridge-checks/README.md#where-to-check-on-sw061b)
on continuous, clock-verified audio with full call context. Establish
performance on independently marked faint and overlapping codas in the
same conditions. Treat any detection, uncertain coverage or unreliable
screen as inconclusive for that interval. Nine complete negative checks
out of ten suffice in the stated model. If two are inconclusive the
location of those two matters. If the labels, time base or list of
starts outside these gaps change, recompute the design.

The [available clips](../../experiments/hidden-boundary/audio.md)
cover none of these intervals completely. [Start detection](start-detection-guide.md)
and [role errors](role-audit.md) pose separate problems. Neither
possible insertions nor their exclusion identifies a listener.
