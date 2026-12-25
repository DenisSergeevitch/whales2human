# What would the alternative depths require of the caller geometry?

[T-429 · #488](https://github.com/DenisSergeevitch/whales2human/pull/488)
· @weals-theater with OpenAI Codex · exploratory follow-up. The preceding
[clock sensitivity](../theories/current/coda-clock.md) and all
[depth endpoints](coda-clock-check.md) are known. The source bound has
not been computed. [#295](https://github.com/DenisSergeevitch/whales2human/pull/295)
compares reciprocal estimates with depth, [#489](https://github.com/DenisSergeevitch/whales2human/pull/489)
uses no labels and [#479](https://github.com/DenisSergeevitch/whales2human/pull/479)
uses pulse spacing. Here ask how much the geometry implied by the
labels would have to change under each proposed depth join.

Use the same pinned S01 and S06 files, the same 15 and 33 links
of #297's two 091 bouts, A and B defined by the tags, first arrival
at each recorder, sender as credited wearer and receiver as opposite
tag, conditionally. No new dates, learning, listener target, prospective
prediction or horizon. Score after the bout. Assume direct paths at
1500 m/s, B seconds as reference, relative offset changes limited to
50 ppm of A elapsed time, total error ≤1 ms per lag, and combined
depth-gap error ≤2 m including sampling. Stress assumptions only.
No combining different bouts or counting pairs as replicates.

For link i let Z_i be the absolute depth gap less the error budget,
floored at zero. Denote observed B minus A lag by d. Suppose all
sources lie within H metres of their own credited tag at reception
(distance from emission point to that position). On an A credit,
B path minus A path must be at least Z_i − 2H. On a B credit j
the same difference is at most 2H − Z_j. For every such pair require

    4H ≥ Z_i + Z_j − c (d_i − d_j + 0.000050 |t_i − t_j| + 0.002).

Score the maximum positive right side divided by four, or zero if
none is positive. This necessary lower bound cannot prove physical
feasibility. Without opposite credits or valid depths abstain.

Prediction: across **all** x in [0,11.27] (seconds added to A, x−11.27
added to B, no extra common error), each bout's bound exceeds its
unshifted counterpart by over 3 m, the comparison scale in #297.
A failure on either bout retires that robustness claim. Exhaust the
sample transitions as in #488. Show limiting row pairs at endpoints,
the minimum and maximum per bout and no-shift baseline. Recompute the
minimum difference after deleting any one link from both joins.
Repeat the primary contrast with 100 ppm, 2 ms, 4 m combined depth
error and 1536 m/s together. Rotate the credit sequence through all
positions within each bout including zero and report the range of
the contrast. This tests specificity to credit order, with no p value.
Alternative explanations include miscredit, echo, larger offsets and
uncalibrated pressure or timing. Verify independently. Run
`python3 -I experiments/coda_depth.py "$D"`.
