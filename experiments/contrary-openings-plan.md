# When two roles change in opposite directions, which one returns?

@weals-theater with OpenAI Codex · before scoring · exploratory

[Shared rhythm](../theories/current/shared-rhythm.md). At A's second click
suppose B has widened its opening interval since its previous coda and C
has narrowed its own. Does a narrower opening by A favor C even when B
called more recently? Match the **direction of change within each of three
roles**. This can favor a very different absolute rhythm. Earlier work
tested two close starts (#51), resemblance (#111, #486), movement toward
the latest opening (#230), similar-cue followers (#278) or continued
rhythm convergence (#310). The recordings are familiar.

## Eligible choices

Use [S19A](../SOURCES.md#s19a-retagged-deployment) local Whale numbers.
Development tags sw106a, 114b, 119a, 061b, 078a, 085a, 090a. Freeze the
code before replay on 091a, 097a, 100b, 103a, 115b, 133a and 134a.
One view per date, one REC at a time. Never infer individual identity.
Within 30 s before each A onset take the previous A and the two most
recent distinct other roles B (latest) and C (older). Each candidate
needs two marks in this history. Use their latest two. Require untied
onsets in that window including A, complete positive gaps on the five
history marks and no earlier coda still active at A onset. A needs a
positive first interval. Stop scoring onsets 30 s before known releases
as in dive.py. Require nonzero opening changes, B and C opposite.

Score only if the very next marked onset is unique, B or C, at least
100 ms after A's second click and at most 8 s from A onset. Never skip
an early start, repeat or outsider. Missing marks do not imply silence.
Offline roles, missed overlaps, echo paths and hearing remain uncertain.

## Test and rivals

Give C probability (1 + votes)/6 from four votes. Vote for B by recency,
the more frequent candidate, the one whose next onset extrapolated from
its last two starts falls closer to the decision, and the latest role
immediately following an earlier A among completed transitions to B or C
inside the history. Split missing or tied votes. Double matching odds.
Compare with history and with doubling odds for the candidate whose
latest opening is closer to A's in absolute time (tie unchanged).
Calculate expected loss if the sign of A's change were replaced by
one drawn from its other eligible forecasts in this REC, preserving
candidate changes, outcomes and clocks. Keep singletons unchanged.

Use squared probability error, average within date then equally over
dates. Require 24 choices on three development dates, else inconclusive.
Require 0.005 saved over history, positive with each date removed, and
improvement over resemblance and replacement. Retire on any miss with
support. Report disagreement with recency, prior follower hits, all
misses, and leave-one-date-out gains. Also find the best common additive
probability shift toward matching on [0, 1/6] in hindsight.

Separately remove reused rows (earliest A per REC first), require
both candidates' latest onsets after previous A, and require any two
successive openings of the same role in these six marks to change by
at least 2 ms. Audit credibility by requiring both candidates' latest
median positive IPI estimates >0.10 ms apart and the next mark closer
to its credited candidate in IPI, then check how often the two
candidates are separable by Focal alone. Remove disputed credits in a
separate check (any of seven marks with equal count and every gap within
2 ms of another tag that day). Keep offline audits separate from the
forecast. Require a positive later gain for any lead. Independently
rebuild every scored choice and the main comparisons.
