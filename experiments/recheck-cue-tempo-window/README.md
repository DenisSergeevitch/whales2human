# T-2728 · Which caller tempo transfers fit the reply window?

[@SeiOkami](https://github.com/SeiOkami) with OpenAI Codex · [#3026](https://github.com/DenisSergeevitch/whales2human/pull/3026) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/66be1d5c7e9adf5cd2f18b8231af6d938d65dc99/experiments/recheck-cue-tempo-window/plan.md) · [Parent #2728](https://github.com/DenisSergeevitch/whales2human/pull/2728)

A transferred mean gap and the original click count fix the cue's new end. Keep each start in place and ask whether the original first other-role reply is still in the ten-second window. On seven spent [T-269](../../theories/current/tempo-following.md) dates, **138 of 166** positions with a different tempo available under class-preserving rotation still had one in a rotation that kept every reply in bounds. **487 of 502** kept a different option under within-class permutations. On six later spent dates the respective counts were **106 of 114** and **142 of 143**.

## Same roster, two controls

I rotates cues within each recording and local role, keeping every click-count class in place. We retain an offset only if all its assignments satisfy the original window. C permutes within recording, local role and class. We keep a feasible donor if it belongs to at least one entirely feasible permutation. Every nonidentity edge in such a permutation is on a directed cycle. An edge on a directed cycle can be used in a permutation that applies the cycle and leaves every other position fixed. This gives the supported edges without treating them as equally likely.

| Dates | Control | Cases | Index-only → window-screened movable | Incompatible transfers / allowed edges | Weighted failure, pooled | Weighted failure, equal-date |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Development (7) | I | 559 | 166 → 138 | 26 / 1,129 | 0.985% | 1.273% |
| Development without sw061b (6) | I | 223 | 122 → 97 | 22 / 641 | 2.003% | 1.434% |
| Later (6) | I | 163 | 114 → 106 | 11 / 639 | 1.483% | 1.097% |
| Development (7) | C | 559 | 502 → 487 | 369 / 8,871 | 3.247% | 2.142% |
| Development without sw061b (6) | C | 223 | 186 → 175 | 30 / 1,015 | 2.519% | 1.878% |
| Later (6) | C | 163 | 143 → 142 | 11 / 705 | 1.483% | 1.097% |

The raw edge fraction weights positions with more possible donors more heavily. The pooled weighted fraction gives each position one vote and each of its original donors equal weight. Identity violates the window in **0/722** cases. Development failures split into 24 cues ending at or after the reply and two ending more than ten seconds before it under I. Under C the split is 349 and 20. The later split is nine and two under both. A full I draw selects an independent uniform offset in each block. Its exact probability of at least one violation is 76,793/76,800 on development, 2,399/2,400 without sw061b, and 39/40 later. These probabilities concern whole draws, which combine many blocks.

| Tag | Cue/reply pairs | I movable → kept | C movable → kept | I passing offsets / original |
| --- | ---: | ---: | ---: | ---: |
| sw106a | 26 | 7 → 7 | 18 → 16 | 13/13 |
| sw114b | 9 | 9 → 9 | 9 → 9 | 9/9 |
| sw119a | 8 | 6 → 6 | 6 → 6 | 8/8 |
| sw061b | 336 | 44 → 41 | 316 → 312 | 65/69 |
| sw078a | 46 | 31 → 15 | 41 → 34 | 24/36 |
| sw085a | 88 | 42 → 39 | 79 → 78 | 48/52 |
| sw090a | 46 | 27 → 21 | 33 → 32 | 35/40 |
| sw091b | 41 | 34 → 34 | 34 → 34 | 40/40 |
| sw097a | 10 | 10 → 10 | 10 → 10 | 10/10 |
| sw100b | 53 | 33 → 28 | 47 → 47 | 34/41 |
| sw115b | 15 | 9 → 9 | 13 → 13 | 10/11 |
| sw133b | 32 | 18 → 15 | 29 → 28 | 19/21 |
| sw134a | 12 | 10 → 10 | 10 → 10 | 12/12 |

Sw061b supplies 339 of 369 invalid C edges on development. Excluding it leaves 11 of the 15 C mobility losses. Under I, sw078a accounts for 16 of the 28 development losses. Across both panels the original T-269 roster excludes 8 short or invalid cues, 1,450 overlaps, 737 cases with no listed reply in bounds, and 166 with unusable replies or history. Coverage and hearing were not verified.

## What the constraint tells us

The rejected assignments cannot preserve the original pairing rule at the observed starts and destination count. Passing only asserts the particular window fits. Other overlapping intervals can change, and a shifted tempo at fixed count and starts changes the continuous reply delay even when it stays within ten seconds. Missing calls and shared activity could also matter.

This is a support audit for interpreting a permutation as an exchange on a fixed timeline. T-2728 studied mobility without elapsed time and [T-2720](https://github.com/DenisSergeevitch/whales2human/pull/2720) studied simulated replies. T-269 already reported an inconclusive tempo forecast. To calibrate a null for full exchanges, define which timings remain fixed, reconstruct eligibility and baseline quantities affected by the draw, and test false alarms and recovery on complete timelines before opening new encounters.

## Replay

The programs verify the [pinned S01 table](../../SOURCES.md#s01-dominica-dialogues) by SHA-256. Credit Sharma et al., Project CETI, Gero and DSWP. The [plan](plan.md#data-and-replay) identifies the source version and dates. From the repository root set S01 locally to that CSV.

```sh
python -I experiments/recheck-cue-tempo-window/score.py "$S01"
python -I experiments/recheck-cue-tempo-window/check.py "$S01"
```

Add `--cases /path/outside/checkout/failed-edges.tsv` to the first command to write the private cue, reply and donor row numbers for every rejected edge. The path must be unused. The checker separately parses the CSV, rebuilds the eligible pairs and exclusions, finds cyclic offsets by minimal period, and verifies C support using return-path search. Both implementations agree on 722 pairs, 26 date-control panels, all 417 rejected edges, exact weights and mobility. Tested with Python 3.11.9, standard library only.
