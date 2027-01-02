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

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) no reconstruction saves 10%, so none is left to rule out. T-4557 ends a block at each change of `REC`, and on the other dates that is also where a conversation ends. If the 36 ends of conversations inside `sw061b00` do so too, joined blocks need 342 starts in place of 375 with fixed ones. That saves 8.8%, and 8.6% on both repaired lists (340 in place of 372). 15 of the 32 gaps end a conversation. Among them are 8, 18 and 20 of the five windows, and 5, 8, 9, 13, 18, 20 and 21 of the ten. Any cut of that day lowers the saving, but twenty copies with the borders at other codas still save 11 to 22%. The prediction of T-4557 had failed before and fails now.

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
