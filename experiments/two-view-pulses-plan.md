# Can pulse spacing support the two directions in the range fit?

@weals-theater with OpenAI Codex · 2026-12-21 · retrospective source audit

[Pair distance](../theories/current/pair-range.md) asks for a check of
the 152 directed links independent of the delay fit. If two wearers of
different acoustic sizes take turns, their within-click pulse spacing
may rank the two directions consistently on both recorders. One source,
similar sizes, echoes, or different peak picking can defeat this test.
The observable is the pulse spacing of the completed call. This is an
audit of who could be the recipient, before interpreting movement.
No response forecast or physical identity is inferred.

We have seen the counts, fitted path differences and timing anomaly in
[#297](https://github.com/DenisSergeevitch/whales2human/pull/297),
the deployment signatures in [#71](../theories/current/voice-marker.md),
the [two-view disagreement](../discoveries/pulse-views.md) and the
[alternating-call test](../theories/current/alternating-voices.md).
We have not scored these directions with this rule. No settings are
chosen on the six spent dates. Report the full historical audit, with
development and spent dates distinguished, no new holdout.

## Freeze before scoring

1. Reproduce the S01 sample using pair_range.py at 9fd51e07. Keep
   all 152 links for coverage, each once. Freeze the original bouts,
   gaps at most 120 s, before joining any pulses. Primary units are
   the three bouts that supported a two-way fit, all on two dates.
   A and B refer to alphabetically ordered tags. The target is which
   side has the sole local role 1. No claim of direct propagation.
2. Match each side to S19A by unique REC and exact decimal TsTo,
   then require equal click count and every interval. Ignore its role,
   derived history, individual and timing offsets in classification.
   Use the T-176 median of at least three finite positive IPI fields
   excluding 65535, in ms. Also repeat with its clean first three
   rule (all in [1,7], span at most .30 ms). A missing side abstains.
3. Ask an optimistic question first. Allow a separate threshold per
   recorder in each bout and either common ordering of the two roles.
   A link is recovered only if **both** readings give the credited
   side. Ties in pulse spacing stay together on each receiver. Count
   missing, split and wrong links as misses. Search every cut, including
   constants, maximizing the smaller of the two direction recalls.
   This fits the answers and gives an upper bound for this rule family.
   Can even this oracle recover at least 80% of each direction in
   **every** two-way bout? One failure retires this coverage claim.
   Show separate receiver ceilings, the result allowing opposite
   orderings and the complete-case ceiling. Give concrete obstructions.
4. For context use every circular shift of the credit sequence inside
   each bout against the fixed paired measurements. Refit at each shift.
   Count ties, include identity, average bout scores within date then
   dates equally. Enumerate the product over bouts. Show both dates
   separately and leave-one-date results. This preserves runs on a
   circle, not stationarity or independence. A ceiling that passes
   still only motivates further study if the upper tail is at most .05.
   Otherwise report inconclusive.
5. As a separate, stricter check, leave out each linked call from both
   views. On each tag compare its pulse median to the two direction
   medians from the remaining complete pairs in this bout. Require both
   classes, their medians more than .10 ms apart on each receiver
   (T-176 scale), common ordering and the same unique nearest class.
   List support, contradictions and abstentions. This uses neighboring
   labels and cannot validate a caller independently. Refit the original
   joint path model only on supported links, within each original bout
   with at least five such calls and two per direction, full rank.
   Compare the original and supported fits, no replacement bouts.
6. Report what remains after dropping each single call and after
   removing links touching the T-71 warnings at S01 lines 2100 or 2152.
   Check the decisive counts using separate code. A stronger follow-up
   needs direct source assignments or independent sensors, not more
   threshold tuning on these encounters.

Replay from the root with Python 3.11+ and the pinned S01 dialogue
CSV and S19A retagged table outside the repository using
`python3 -I experiments/two_view_pulses.py "$D" --details`.
