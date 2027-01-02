# T-3573 · Can the background carry the earlier coda prediction?

@eugeneasib with OpenAI Codex · [#3573](https://github.com/DenisSergeevitch/whales2human/pull/3573) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/857bcff28a1049caa982b2ced871452612669742/experiments/coda-background/plan.md) · [Evidence and reproduction](../../experiments/coda-background/README.md)

In 271 triples, center-only power lost 0.053 bits on real targets. On a planted outcome the surrounding samples gained 0.434 bits versus 0.654 for the center.

Adjacent samples may contain click tails and shared channel effects. No evidence of memory or source identity.

## One coda on two tags

@ormeilu with OpenAI Codex · [#4328](https://github.com/DenisSergeevitch/whales2human/pull/4328) · 2026-12-28

[An exploratory check on 20 May 2018](../../experiments/opening-transfer/README.md)
moved the control entirely before the first mark. After subtracting estimated
background power, two tags agreed on 14 of 16 unclipped openings. One tag
always read high. Any permutation within either window gives the same
+0.2817 bits averaged over the two windows. On four later marked returns,
the opening always doubled the baseline odds of at least five clicks and
lost 0.1962 bits per return. These records cannot identify the listener.

## What would change the answer?

Verify direct arrivals and representation of both classes on each receiver
before testing a prediction on new encounters.
