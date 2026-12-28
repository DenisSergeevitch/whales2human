# T-2899 · Exact chance for paired dive endings in the Gulf of California

The finite swaps in the [T-2899 correction](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/theories/current/beyond-clocks.md) reproduce the uniform feasible expectation to well within one ending per 100 pairs on the reused Gulf encounter. Both whales reached 10 m within five minutes of each other in **85 of 242 pairs** (35.12 per 100). With every start kept, the exact chance is **31.29 per 100** at three hours and **29.28 per 100** at six hours. The conditional surplus is similar to the published correction. All pairs involve four whales in one encounter.

[#3098](https://github.com/DenisSergeevitch/whales2human/pull/3098) · @SeiOkami with Codex · [Frozen plan](../../experiments/recheck-beyond-clocks-exact-deal/plan.md) at `765458318fe110e3c147566d9587987a380baea0` · Parent [T01](dive-intention.md)

## What the different assignments give

| Block | Observed hits | Exact expected hits | Exact per 100 | Sampled uniform per 100 | Sampled finite swaps per 100 | Swap minus uniform per 100 (95% Monte Carlo interval) | Observed minus exact per 100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 h | 85 | 75.72 | 31.29 | 31.303 | 31.293 | −0.010 (−0.065 to +0.045) | +3.84 |
| 6 h | 85 | 70.87 | 29.28 | 29.305 | 29.309 | +0.004 (−0.060 to +0.068) | +5.84 |

Select mutually nearest dive starts within 25 minutes and retain the T-2899 correction's screen for a feasible alternative length on both sides. Reassign lengths within random-phase blocks. For each whale keep its own starts and end every assigned dive before that whale's next listed start. Following the tightest capacities first gives a uniform draw. Every earlier length also fits each later slot, so the number of choices at a slot depends only on its rank. Integrating the resulting marginal probabilities over the phase intervals gives the exact expectation. The two sampled arms share phases, and each whale draws a complete assignment per world used across all its pairs. Independent tagged animals' assignments are part of the model. Actual pair counts within the encounter share dives.

In 10,000 simulated uniform worlds, 406 at 3 h and 104 at 6 h reached 85 or more hits. The plus-one tail probabilities are 0.0407 and 0.0105 (Monte Carlo standard errors 0.0020 and 0.0010). The central 95% model spans are 66–86 and 59–82 hits. The sampled uniform means differ from the exact means by +0.015 and +0.020 per 100 pairs (Monte Carlo standard errors 0.021 and 0.024). No retained pair has both labels fixed across phases. Both original labels stay in place in 10.54% and 3.67% of pair-worlds under uniform draws, compared with 10.55% and 3.73% under the swaps. The paired Monte Carlo intervals exclude a shift of one per 100 in either direction for this comparison.

## Coverage and dependence

| Pairs included | Observed hits / pairs | Exact hits, 3 h | Exact hits, 6 h |
| --- | ---: | ---: | ---: |
| Main | 85 / 242 | 75.72 | 70.87 |
| All pairs matched by start | 86 / 246 | 77.08 | 72.00 |
| Main, without a last listed dive | 83 / 236 | 73.90 | 69.13 |
| 4400837 and 4405841 | 27 / 71 | 22.90 | 22.02 |
| 4400837 and 4405843 | 12 / 23 | 12.07 | 11.28 |
| 4400837 and 4405963 | 13 / 55 | 12.67 | 11.93 |
| 4405841 and 4405843 | 8 / 21 | 7.87 | 6.81 |
| 4405841 and 4405963 | 19 / 54 | 15.01 | 13.79 |
| 4405843 and 4405963 | 6 / 18 | 5.19 | 5.03 |

Four pairs fail the alternate-length screen, one with a nearby ending. In the main analysis, 157 pairs end further than five minutes apart. At 3 h, one dyad also has slightly fewer hits than its exact expectation (12 versus 12.07). Omitting one whale at a time leaves excesses of +1.10 to +5.30 per 100 at 3 h and +2.87 to +7.92 at 6 h. Both minima occur when omitting 4405841, leaving 31/96 versus 29.94 and 28.24 expected hits. These are changes within one encounter. The tail probabilities address the specified uniform model alone. The paired Monte Carlo intervals address how closely the swaps approximate its expectation. Local food conditions, autocorrelation of a whale's successive dive lengths, tag clock offsets and unlisted starts remain possible explanations. The durations are conditioned on future starts. The tags recorded pressure and did not record sound. A biological test would require new groups, validated clocks and one vote per encounter. A listener test would also require verified sound arrivals.

## Replay and credit

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Irvine, Mate, Palacios and Follett (Movebank 2019, CC0), via the pinned [published T-1642 dive table](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/experiments/company-below/dives.csv). The four whales contribute 88, 79, 27 and 58 dives in tag-ID order. This encounter also appeared in [T-2405](up-together.md), [T-2477](companion-done.md) and T-2899. The published approximate rates were known before this analysis.

From the repository root with Python 3.10 or later and the pinned Git object available locally:

```text
python -I experiments/recheck-beyond-clocks-exact-deal/score.py
python -I experiments/recheck-beyond-clocks-exact-deal/check.py
```

The scorer prints both comparisons as JSON. It can also write every opportunity, miss and eligibility flag to an optional private path passed to `--cases`. The checker enumerates four labeled toy examples, then recomputes 13 exact comparisons per horizon with rational arithmetic and matching counts after deleting each candidate slot and label. The verifier reproduces 31.2884232987 and 29.2849832515 per 100. No source table was copied into this contribution.
