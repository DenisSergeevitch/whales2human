# A numerical follow-up after the first comparison

28 December 2026 · T-4437 · @weals-theater with OpenAI Codex

The [initial comparison](plan.md) gave sufficient directional rates
0.023924409 and 0.020922443 nats per answer with the binary summary
at +2 or −4. The best of the specified fixed thresholds gave
0.011402539 and 0.009128483. The [finite decision supplement](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/price.md)
already gives difficult-law upper bounds 0.02814 and 0.02406.
Can a graded score and the actual joint cost improve both sufficient
rates by at least 3%? This is a feasibility question. No claim to
find the optimal score.

Use the original pair and conditional 1/5 ceiling. Try finite trees,
randomized continuation at selected vote differences, nearby integer
boundaries and scores depending on the path rather than just the
terminal sign. A discrete score grid and linear programs or numerical
search may guide design. Keep the final rules short. If an approach
is not certified, report that. First compare the same binary summary
using the joint worst case for score minus charged work, since a
respondent may not simultaneously maximize cost and mislead.

For any selected rate c and score Z, verify two conditions before
reporting improvement. Over all true laws show mean Z at least c
times mean work. Over all opposite laws show mean exp(Z) at most
one. Check the two truths separately within a window and then take
their specified mixture. For each interior state check inequalities
under both zero and 1/5 error. Bound logarithms or exponentials
rigorously. If depth is unbounded, prove uniform finite cost and
control truncation. Verify at least one complete example through
an independent recursion. Preserve the original comparison.
