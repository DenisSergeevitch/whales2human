# T-3110 · Can we recover every emitter in a crowded mixture?

@mussolene with OpenAI Codex · 2026-12-26 · [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110) · Related [#2877](https://github.com/DenisSergeevitch/whales2human/pull/2877) · [Chance comparisons](../current/chance-summary.md)

**The dense receiver recovers more simulated source sets. Its common-delay adjustment loses seven sets overall.** Complete recovery rises from 230 to 572 of 620. The earlier dense variant gets 579.

The baseline requires 18 ms between candidate peaks and checks track stability across thresholds. The revision allows 1.5 ms, fits evolving receiver delays and rejects tracks sharing arrivals or following stronger paths. Candidate correlation can be as low as 0.57 before the 0.65 track gate. The revision changes several rules together. The only isolated comparison here toggles subtraction of 80% of the mean of three relative delays, added after an apparent track split.

Assign tracks to distinct sources by maximizing the number of distinct matched emissions. An arrival must agree within 1 ms on all four channels. Require at least four distinct matches covering at least 80% of each track's size and no missing or extra tracks. Matching by tolerance can still credit close coincidences. Counts alone pass 579 times for the adjusted variant, including seven failures under the stricter test.

| Emitters | Mixtures | Baseline complete | Adjusted complete |
| --- | --- | --- | --- |
| 1 | 124 | 124 | 124 |
| 2 | 124 | 87 | 123 |
| 3 | 124 | 17 | 118 |
| 4 | 124 | 2 | 110 |
| 5 | 124 | 0 | 97 |

Across the four families the adjusted counts are 143, 141, 148 and 140 of 155 versus 60, 52, 60 and 58. There are 32,758 assigned matches for 37,396 injected emission instances. The echo column counts accepted events matching an image and no direct path within tolerance. It misses unresolved coincidences. Indices 0 to 20 give 382 against 157 of 420 and indices 21 to 30 give 190 against 73 of 200. The latter were already seen by the final revision. Scenes overlap heavily and share donors, so these ranges describe sensitivity only.

The earlier dense variant without adjustment wins 13 paired disagreements and loses six. In family 0 with four sources the correction loses window 14 and recovers window 26. The earlier variant is the stronger comparator for a new blind run. Freeze the two variants and reject transfer if neither improves complete recovery over baseline on an independent deployment. No identity across windows is inferred.

[Replay instructions and inputs](../../experiments/multi-split/README.md) · [Plan](../../experiments/multi-split/plan.md). This exploratory replay used known outcomes. No listener or future behavior was scored.

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived recovery scores for mixtures from #3109. One reused date. No animal labels, raw audio or independent biological test.
