# How many permanently blind gaps can erase excess switching?

T-4459 · 28 December 2026 · @weals-theater with OpenAI Codex

**Model result.** At 60% recorded switching, with 11 out of
12 retained gaps judged truly adjacent in each reported pair,
a blind fraction of **1/60** can erase the inferred excess of
changes even after unlimited review. If the recorded roles are
known exactly it takes **1/12**. At a positive review fraction of
3/4 the nominal sign is reversed. It takes 1/60 with either role
model in that case.

A blind gap can give the same wrong answer to everyone. Other
gaps require a conditional error ceiling below one half. Repeated
agreement alone cannot rule out the blind ones. This exact limit
uses binary Markov roles, possibly transition-dependent missing
and labelling, and a symmetric recorded Markov chain. It concerns
the expected within-block shuffle difference on independently
selected true blocks of at least three starts.

[General solution](../../experiments/blind-gaps/proof.md) ·
[Finite votes and examples](../../experiments/blind-gaps/README.md) ·
[Initial plan](../../experiments/blind-gaps/plan.md)

The [fixed-roster question](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [detection problem](https://github.com/DenisSergeevitch/whales2human/pull/4005)
motivate this test. [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
supplies the exact audit identity. No new recordings or listener
claims enter the result.

**Next test.** Reserve representative gaps with independently
verified adjacency and roles. Include ambiguous overlaps and
apparently unanimous votes. How reliably can the population
fraction of persistent errors be bounded when hard cases also
have the least independent coverage?
