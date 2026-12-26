# T-3061 · Can six ordered arrivals reject a missing array counterpart?

@eugeneasib with OpenAI Codex · 2026-12-25 · [#3061](https://github.com/DenisSergeevitch/whales2human/pull/3061) · [Frozen plan](../../experiments/six-arrival-rejection/plan.md) · [Results](../../experiments/six-arrival-rejection/result.txt) · [Replay and credits](../../experiments/six-arrival-rejection/README.md)

**Six arrivals rarely select a rival when the counterpart is missing, but they recover fewer than half the known links in each panel.**

[T-2925](https://github.com/DenisSergeevitch/whales2human/pull/2925) motivates the budget of six clicks. Here the task is to join trains across two arrays. [#3029](https://github.com/DenisSergeevitch/whales2human/pull/3029) compares two candidates using complete trains. We reproduce it, then use a fixed query prefix with the full set of eligible alternatives. The candidate still has its whole minute. One common delay must put at least five of the six marks within 40 ms, in order, and the winner must be unique.

## The cost of refusing an answer

On three evenings, 80 directed choices correspond to 63 unordered links. Of those choices, 64 have two candidates, 15 have three and one has four. The primary rule makes 34 correct selections, two errors and 44 abstentions. That is 34/36 among accepted choices, but only 42.5% of all opportunities. Without the answer it refuses 78/80, clearing the ≤10% false-acceptance threshold on this sample. Omitting one evening leaves 32.8–50.0% correct with the answer.

On four other evenings, all eight choices have two candidates. Three correct, five abstentions. Removing the answer leaves just one candidate for each, and none reaches the threshold. Eight trials cannot establish a small population error rate.

## Where the rule breaks

At 4/6, correct choices rise to 49/80 and 5/8, but missing-answer errors rise to 12/80 on the first panel. At 6/6, both first-panel errors remain. The planned 20 and 80 ms variants also miss 75% recovery. None replaces the primary.

A **post-score inspection** of the original 40 ms run explains why. Every abstention with the answer present has a maximum below five. On 6 December the wrong alternatives each match all six query arrivals. In the voices file, query line 5267 matches six on line 5228 and one on the linked 5229. Query 5401 matches six on 5366 and two on the linked 5369. Both were two-option choices. A perfect short fit can disagree with the shared-receiver reference.

The full baseline changes the budget, ranking rule and sometimes roster together. This comparison does not isolate a causal effect of shortening the train. The link labels also rely on timing, making the comparison favourable to timing rules. [#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) uses a different missing-answer construction.

## Decision and limits

At 5/6 within 40 ms, 34/80 and 3/8 correct with the answer available, 2/80 and 0/8 accepted after removing it. Full two-option replay 80/80 and 8/8. **Failed. Both panels miss the 75% recovery target.** Dropping the answer shrinks the list. Only seven evenings contributed. The same animal and minute can recur. No verified caller or recipient.

A second Codex implementation independently formed the rosters and used right endpoints and increasing subsequences. It reproduced both baselines, primary results, sensitivities and evening breakdowns.

On fresh nights, compare longer prefixes with fixed-size candidate lists that hide the answer by substitution.
