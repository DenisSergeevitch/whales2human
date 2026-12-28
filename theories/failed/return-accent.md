# Does an earlier reply shape return with a local voice?

**The most recent eligible reply was closer in 27 of 42 cases.**
Going back to the reply after the same label won 15 times, with no
ties. Retire this forecast in the selected material. Whether an
individual accommodates a particular partner remains open.

[First-gap forecasts](../current/partner-switch.md) lost to recency
and [spectral switches](voice-context.md) had little support. Here
we predicted the relative spacing of the first four clicks after
X returned following Y. Scaling the three gaps by their sum removes
overall speed. X and Y are only preceding role numbers. A local
number can pool animals and multiple numbers may fit a single caller.

## What changes with the comparison?

Positive gain means lower summed absolute error using the earlier
reply after X. The other forecasts copy either the last eligible
reply (after Y) or the latest completed four-click prefix from B.

| Date in 2015 | Wins / cases | Gain vs Y | Gain vs latest prefix |
| --- | ---: | ---: | ---: |
| March 2 | 14/39 | −0.05666 | −0.06459 |
| March 19 | 1/3 | +0.04253 | +0.04253 |
| Equal dates | | −0.00706 | −0.01103 |

Dropping either date leaves the other row, so even the sign is
unstable. At CSV line 1388 the old context beats the recent one
0.1143 to 0.3282. This one win outweighs both losses on March 19.
Pooled across cases, old error is 0.17113 vs 0.12156 after Y.
The gain of −0.04957 is worse than −0.01672 for circularly shifted
contexts (2,890 scored positions including zero shifts). The shifts
preserve local label runs apart from the wrap, but vary target and
reference ages. Drift in B alone could favor the recent reply.

Of 2,453 rows, 780 follow qualifying prompts, 768 reach a usable
fourth click. Of 120 switches, 86 have prior same-context history
and 42 pass age and completion checks. Four excerpts contribute
3, 18, 18 and 3 cases in CSV order. Histories overlap. Eligibility
is retrospective, conditional on four clicks. This cannot tell
whether a reply will occur. Single-click prompts were excluded as
having no measured spacing. Allowing them after scoring gives
784 prompts, 772 prefixes and 122 switches, still the same 42
cases and scores (shift gain −0.01685 over 2,878 positions).
Try matched reference ages with independently identified callers.

## Replay and limits

@dKosarevsky with Codex · [#3662](https://github.com/DenisSergeevitch/whales2human/pull/3662) · exploratory. [Plan](../../experiments/return-accent/plan.md)
at `5a6f5c96b`. Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
collected and annotated by Gero and the Dominica Sperm Whale Project.
The plan lists the seven reused dates. Only one tag per day enters,
with no alternate views or S19A reannotations counted separately.
Local roles may pool animals. No direct-path, echo, identity or
hearing verification. Incomplete notes cannot establish silence.

Run `python3 -I experiments/return-accent/run.py ../dialog.csv` with the pinned
dialogue CSV outside the checkout. No manual scoring. A second implementation with integer time units and cross-products recovered 15/42 wins and shift gain −0.01672.
