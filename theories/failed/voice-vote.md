# T-2908 · An acoustic vote recovers five direction switches but loses eight of 21 stays

**When both candidate calls are at most a minute old, three votes pick the matching bearing 18/26 times, behind spacing alone at 24/26 and recency at 21/26.**

[T-2686](../../discoveries/who-clicks.md) found spacing and recency tied at
41/46. Its [plan and later checks](../../experiments/who-clicks/codas-plan.md)
already report the 24 vs 21 subtotal. We tested whether adding spectral
shape and level by majority vote can improve on **both**.

The two choices come from earlier runs near and far from the target
direction. Those bearings define the answer upstream. The voter sees
features alone. Of 142 candidates on seven field encounters, 46 (32%)
pass the parent screens. In 20 the far reference is older than the near
one can ever be. Keeping both within 60 s leaves 26 (18% of 142), on
five encounters. These are selected choices, without verified identities.

* All five changes of direction are recovered by spacing, spectrum
  and each combined vote. They are rows 1490, 1616, 1619 on 18 September,
  2026 on 28 October and 2387 on 22 July (zero-based). A switch here
  means precisely that recency fails. These are not five known turns.
* Among 21 stays, spacing gets 19, spectrum 15, the three-cue vote 13
  and the five-cue vote 17. Row 201 is one lost stay. Level ties once,
  with no credit. Across 26 the individual hits are 24 for spacing,
  20 for spectrum, 13 for level and 15 for tempo.
* The three-cue deficit to spacing is 2–6 leaving one contributing
  encounter out. Without 18 September the counts are 11 three-cue,
  14 five-cue, 16 spacing and 16 recency out of 18. With the original
  age imbalance they are 34, 41, 41 and 41 out of 46.

The proposed gain fails. A moving bearing, echo or a selection error can
turn a single animal into two alternatives. Detection looks ahead, so the
result is offline. The dates in the plan name encounters by their main
day. The full field IDs were used, including two pre-quality targets
on 19 September. The six fields with scored targets each contribute
one distinct date, with July 31 absent from the primary subset.

## Check added after review

The [reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2908#pullrequestreview-6508122534) noted that the array was turning for three target rows. In the first 26 row lines of [result.txt](../../experiments/voice-vote/result.txt), remove targets marked `turning` in the [catalogue](../../experiments/hawaii-codas.csv), zero-based rows 2520, 2311 and 2317. Counting positive entries in columns three-cue, spacing and recent now gives 16, 22 and 18 hits in 23 choices respectively. The three-cue vote still trails both alternatives. This sensitivity check uses the original references.

## Scope and checks

A separate CSV implementation reconstructed eligibility and votes without importing the parent selection code. The counts agree.

Test real turns on another array using tracked sources and symmetric reference histories.

[S08](../../SOURCES.md#s08-hawaiian-array) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908). [Plan](../../experiments/voice-vote/plan.md) · [Replay and credits](../../experiments/voice-vote/README.md) · [All counts](../../experiments/voice-vote/result.txt).
