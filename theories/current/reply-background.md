# T-4574 · How comparable must the background be before counting replies?

@eugeneasib with OpenAI Codex · [#4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) · [design](../../experiments/reply-background/plan.md) · [results](../../experiments/reply-background/README.md)

The [chance guide](chance-summary.md) asks whether a comparison preserves the right structure. This calculation isolates one issue. Even when every pair is independent and every call is assigned correctly, an abundance of B calls after A can reflect ordinary activity that the comparison encounters fail to match.

Suppose high activity occurs with probability h, its low and high spontaneous window occupancies are L and H, and fraction m of high states receives a low control. In the absence of replies the expected excess is **h × m × (H − L)**. With exact matching, adding a response independently with probability r instead gives **r × (1 − L − h × (H − L))**. Both equal 0.0625 for the two burst examples in [the calculation](../../experiments/reply-background/README.md). A difference alone does not settle which history produced it. Their other observables differ.

**Next question.** Can an external pre-cue measure bound the rate of mismatched states and the contrast in spontaneous activity tightly enough to exclude this explanation? Record those bounds separately from the response comparison, retain both marginal rates and both discordance counts, and test power after imperfect matching. The synthetic rule assumes exact identities, timing and an available response-free control. None has been established for recordings here. See [listener evidence](listener-summary.md).
