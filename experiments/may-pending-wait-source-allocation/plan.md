# Can the May waiting contrast survive alternative click assignments?

2026-12-29 · T02 · @SeiOkami with OpenAI Codex · exploratory source-assignment audit

[#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) reported +24.83 ms across 12 matched May sets. Two known cases, C70018 and C110062, carry much of that contrast. The parent compared waveform support for the listed assignments and their swap. [#4534](https://github.com/DenisSergeevitch/whales2human/pull/4534) rebuilt timing controls after changes to the marks. Here the timing sets stay fixed. We ask how much of their contrast can be credited to the original direction when both held-out pulses are allowed to belong to the same train.

## Inputs and comparison

Read the published derived `transfer_cases.tsv` and `sound_order.tsv` from `experiments/coda-in-progress/results/` at `17a427defdd6b1d084c02b253203027dbef7eb91`. Verify SHA-256 `ab93dc04d52bed63090f18b2d3776f7adb21125bbd3bac15362b12ee8881fa21` and `4a9fe7c8a34a1b9a450f8bdd0a2ef8b81a730bda5b36643196adc303adabc617`, respectively. Read Git blob bytes. Use only `panel=core_wearer` and time sets with nonempty controls. Cross-check that their `delta` values average to +24.83 ms at the displayed precision.

[S04](../../SOURCES.md#s04-may-recordings) is credited to Gubnitsky, Mevorach, Gero, Gruber and Diamant and the DSWP and CETI teams. Separate file terms are unclear. Use only project-derived results and publish summary counts and locators. The parent's 20 May 2018 sw140a/b and 23 May sw143a panels are reused and exploratory. There were no matched core sets on 23 May. Keep all views of a date together. Retain the parent's exclusions of duplicate views, unknown and disputed roles. Mono waveform comparisons inherit clipping and masking limitations. Do not use worksheet IPI or treat an unlisted mark as silence.

The cue is B's first marked arrival on C's recorder while C is still in a coda. The matched baseline is C's prior rhythm and elapsed wait in the same recording, without a marked entry. Use the parent's case-minus-control mean wait over 100–400 ms after that arrival, `delta` in ms. The audit uses later waveform references and C's subsequent mark retrospectively.

## Assignment bounds

For every eligible row join on `source=May`, matching C and B, with acoustic `k=transfer k+1`, `j=1`, `phone=0`. At guard 9 ms require both widths (30 and 75) to have `status=ok`. Independently for B1 and the next C mark, two strictly positive printed margins allow only its listed row. Two strictly negative margins allow only the competing row. Missing, non-OK, zero or mixed votes allow either row. Reject duplicate keys. Repeat at guard 12 ms.

Choose one allowed train per held-out mark. Require repeated (sheet, row, ordinal) targets to share the same assignment across sets. Intersect their allowed train IDs. If an intersection is empty, report the contradiction and no bound for that screen. The tables cannot unify pulses marked under different locators. Enumerate feasible assignments. Score each set's original delta if both marks keep their listed trains, otherwise credit zero. Divide by the original matched denominator. Zero credit leaves the wait unresolved. It does not impute a behavioral outcome.

Report the all-listed contrast, the exact minimum and maximum, the four pairwise allocation counts (original, swap, both B, both C), unresolved cases and bounds excluding each sheet in turn. Report the two known cases' allowed allocations explicitly. A positive lower bound retains the direction under this screen. A lower bound at or below zero makes the positive credit contingent on assignment. These are descriptive bounds on one encounter with shared controls, without a sampling claim or independent evidence of identity, exposure or causation.

Replay from the repository root with `python -I experiments/may-pending-wait-source-allocation/check.py`. Independently enumerate pair allocations and verify consistency by shared targets.
