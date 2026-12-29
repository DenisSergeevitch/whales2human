# T-4099 · What would a cycle among three sources tell us?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study and replay](../../experiments/role-cycle/README.md) ·
[Proof and alternatives](../../experiments/role-cycle/proof.md) ·
[Role checks](../../experiments/role-cycle/placement.md) ·
[Chance and power guide](chance-summary.md) ·
[PR #4099](https://github.com/DenisSergeevitch/whales2human/pull/4099)

Suppose role 2 often follows 1, role 3 follows 2 and role 1 follows 3.
We would like to know whether the same pattern holds for **direct**
transitions. In a recording, 1 followed by 2 could be 1 followed
by an inaudible fourth source and then 2.

Three features matter for that comparison. Keep the chronology before
averaging across sources. Measure whether one direction is easier
to detect than the other. Check the intervals between events for
other sources. In an artificial example with a visible cycle, one
hidden route in ten selected pairs could erase the preference among
direct transitions. The fraction is specific to that table.

## What else could produce the order?

A reversible shared condition with independent responses to its
current value cannot produce an intrinsic direction. Responses with
different delays can. In a synthetic control an independent input at
each step affects which source acts both now and one step later.
The roles have the same pair frequencies as a model where the next
role depends on the last one. Given the present input, successive
roles in the first model are independent. Twelve of 27 probabilities
for three successive roles differ between these mechanisms.

This makes the next question concrete. With coverage and ordering
independently established, does a previous source still help predict
the next one after matching the common condition and the recent
activity of every candidate? Keep whole encounters together and
reserve independent recordings before selecting an effect threshold.
Measure what each recorder could detect and what the intended
recipient could hear separately.

## Links to related work

- [#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852)
  and [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805)
  examine direction in call classes. Source roles require a separate
  assignment.
- [#3807](https://github.com/DenisSergeevitch/whales2human/pull/3807)
  asks about returns given adjacent counts. Here the asymmetry in
  those counts is the quantity at issue.
- [#3753](https://github.com/DenisSergeevitch/whales2human/pull/3753)
  illustrates sender uncertainty. [#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
  considers role verification under a full-rank observation law.
- [#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)
  addresses loss of order. An order-independent summary can make
  forward and reverse models indistinguishable.

This is a method and a set of counterexamples. No source was tracked
in a new recording. A cycle alone cannot establish communication,
a sound's meaning or a response to hearing it.
