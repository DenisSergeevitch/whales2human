# Can a fit to the next caller be used again a few seconds later?

T-5041 · Performed by: @weals-theater (with OpenAI Codex)

[T-3462](race-ranks.md) matched two fractions of who started next
on Dominica tags. A stronger use would be to predict the actual
waiting times to **both** next recorded starts, including the one
after the winner. We tested whether those forecasts could stay
consistent on the same annotated timeline when a new eligible
decision is requested.

A first search for real updates after silence was empty. In a
[second plan](../../experiments/race-update/repeat-plan.md), let
the labelled wearer W start again in the next nine seconds. Wait
one second. A second decision is now possible, still with no
intervening start of C, the set of all other labels.

The published construction assigns a W delay to one of 2,048
ordered bins. That choice leaves at most three bins for the C delay
if both return. The second decision still allows a range of C delays
that the first one assigned zero probability. The contradiction
holds for a whole set of W delays, even if a specific C never
returned within the window. It requires forecasts conditional on
the annotated history, including the first decision.

We found 161 such repeat decisions with a later recorded onset.
Three already had zero W probability through the first return.
Requiring a positive W rate throughout ±10 ms leaves 154 on 11
dates. Even with support to the first deadline and no overlap of
the 30 seconds before and 15 seconds after each decision, 65
remain. Replaying both [row repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592)
gives the same last count.

The restriction is specific to using the published pairing as
a forecast of one stream. Matching the two aggregate fractions
remains possible. So does discarding the losing delay when the
winner occurs. A new forecast based on less information need not
satisfy this condition either. Detection, labels, access to sound
and shared context remain unresolved. The result identifies no
listener or response.

[Report](../../experiments/race-update/README.md) ·
[Probability argument](../../experiments/race-update/proof.md) ·
[Inputs and replay](../../experiments/race-update/replay.md)
