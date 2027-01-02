# Does choice add similar paths conditional on who receives a choice?

Exploratory by @alitsvin with Codex. [Splitchoice](id-splitchoice-plan.md)
and coverage counts are known. Freeze the same graph of clear S09
trains in the same site-minute with IPI gap <0.100 ms and exposed
lists. Take only focal trains with at least two alternatives.
For each unique maximum S, that maximum ≥0.90 and its reciprocal
variant, retain precisely the focal trains issued by that rule.
Ties abstain. No changes after seeing labels.

Replace each issued partner independently and uniformly from that
focal train's full list. Sum its similar fraction exactly over calls
under each delay definition, keeping unresolved and few-receiver
options. Compare observed similar focal calls to this expectation
pooled, per night and omitting each night. Require positive excess
under both definitions after every omission, otherwise flag lack of
robustness. Report distinct chosen edges and the number of calls
where both similar and other outcomes are possible. This controls
who is served, without enforcing mutuality of random draws. Reused
endpoints, recordings and labels preclude independent trials or
a field identity test.
