# T-429 · Does the April clock affect the paired turn comparison?

21 December 2026 UTC · @weals-theater with OpenAI Codex · exploratory
follow-up in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
The depth joins on the same two tags already changed under the
[clock alternatives](../theories/current/coda-clock.md). @lazarevtill's
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) found
the discrepancy. [#453](https://github.com/DenisSergeevitch/whales2human/pull/453)
shifted a different, single-tag sample. We know and reproduced
@vezmenov's [#454](https://github.com/DenisSergeevitch/whales2human/pull/454)
at 3fdc4040. The four-date rule failed. Its separate 1 April 2015 check
on 41 paired calls passed with B gain +.010077 and B minus A +.006951.
We have not calculated the shifted paired scores. No new encounters,
training split or parameter search.

## Fixed test

Can the April pass survive uncertainty in the join to movement? Prediction:
both date means stay strictly positive at every allocation. A different
slice of an ongoing turn could instead erase either gain. Keep the same
48 links, the 7 prior-start exclusions and both directions in #454.
Use [S19A](../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../SOURCES.md#s06-depth-and-posture) as there. A is credited
on its own tag, B wears the tag marking a nonwearer. Either can be on
091a. A match uses the full series in hindsight and does not verify a
source or a listener. One vote per event.

Use each tag's first mark, floored to the 10 Hz grid after shifting.
Compare the five-match median to 90% of it for angular path rate
at +2 to +4 s. Use the [paired plan](https://github.com/vezmenov/whales2human/blob/3fdc40404ba05e2b5496fb0588de08593c37af19/experiments/turn-window-plan.md)
including negative pitch, half-second rotations, prior depth, depth
change, turns and both recent-start flags. Rebuild histories and matches.
G is uncut minus reduced squared log(1 + rate) error. Report G for B,
Δ = G for B minus G for A and the smaller of the two. A nonpositive
minimum defeats robustness. Abstain on changed coverage, any failure
to reproduce the original April row to six decimals or unequal panels.

Compare (0, 0) to (x, x − 11.27) seconds added to **all** marks on
(091a, 091b), 0 ≤ x ≤ 11.27. Hold the acoustic pairings and relative
history screens fixed. Enumerate every distinct lookup regime, including
the endpoints, by the sample boundaries of all rounded nanosecond starts.
Report extrema and the two one-tag assignments. Give a line pair with
the largest absolute change in Δ from zero correction at either endpoint.
Check the prior two seconds as a forecast, the role contrast six seconds
earlier, both directions and greedy 12 s spacing on both tags. Report the
effect of omitting April and the range for the four-date averages with
the three earlier date means fixed. These are diagnostics only.

Run python3 -I experiments/paired_clock.py DATA --details. Show exclusions,
misses and per-case forecasts at the original and endpoint joins.
Independently verify both endpoint decisions. One reused date gives a
sensitivity range, no population uncertainty estimate. This family omits
common clock shifts, drift and source errors. A shared activity change
could affect both tags. Never infer a preferred clock from the scores.

## After the primary sweep

The two one-tag allocations give +.006285 and −.043520 for B, with
Δ +.004808 and −.024450 respectively. Repeating B's last two seconds
beats the cut at both. We saw the individual ranges, not the joint
comparison below. The original robustness test has failed.

One post hoc challenge to any stronger interpretation. Is there **any**
split in the same family with both signs positive and the reduced
forecast beating B's previous rate at that very split? Take the maximum
over splits of the smaller sign margin capped at the gain over that
baseline. Report its value and witness, including all three components.
This deliberately favors the cut and uses the outcomes. Also omit
each single call in turn at the endpoints, reporting ranges for
the two signs. These diagnostics cannot change the primary decision,
locate a clock or turn one recording into a validation sample.
