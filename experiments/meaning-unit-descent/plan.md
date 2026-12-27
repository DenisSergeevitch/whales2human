# Plan · Does the fast diving call mean the same in every Dominica family?

Branch `meaning-unit-descent` · owner @aklto · agent: Claude Code (Claude Opus 5.5) · 2026-12-26 · **exploratory re-check across groups** (every tag here was used by [T-1947](../../theories/current/way-down.md), pooled).

This plan is committed before any program has set coda type against vertical movement on these tags.

## Stage and check

- **Stage 6 Meaning, check `found`.** The lane asks whether one call goes with one situation *the same way in different groups*. Off Dominica, T-1947 pooled 15 whales and counted them whale by whale. It never asked family by family, and it matched on depth only. The maintainer left the bar at 0 for T-1947 ("what a listener makes of it is not tested").
- **What would pass it:** the label-free map below holds, by the frozen rule, in at least 3 of the 4 test families (F, J, S, U) and goes the wrong way in none. Even then this is a pattern on reused tags. I will name it in the PR text as a candidate for `found` and leave `assets/progress.json` alone unless the maintainer agrees: `held` and `transferred` cannot pass here, because no tag is new.

## Question

When a tagged sperm whale off Dominica makes its own coda below 10 m, does a **fast start** (first to fifth click in under 0.5 s) go with **going down**, beyond depth and time since leaving the surface, in the same direction and at least half the size in each social unit as in unit A?

- **Acoustic distinction:** fast start = `nClicks >= 5` and `ICI1 + ICI2 + ICI3 + ICI4 < 0.5` s ([W02](../../discoveries/dive.md)'s cutoff). Codas of fewer than 5 clicks are "slower". No type label is used, so a family that makes another type of fast call (U makes 5R2, not 5R1) is scored on the same footing.
- **Situation:** going down = depth 10 s later minus depth 10 s earlier, divided by 20 s, above **0.5 m/s**. Depth only. **Pitch, roll and heading are not read**, so the drifting frames of [drifting-posture](../../discoveries/drifting-posture.md) and the compass repair of [compass-repair](../../discoveries/compass-repair.md) do not matter here. Depth is read through `tools/s06.py` with its default repair (faults mended, records cut at tag-off; the compass part touches no field used). The pressure faults listed there are mended by that reader.
- **Caller:** the tag wearer (`Focal == 1.0`), as T-1947.
- **Unit of comparison:** the call, grouped in excursions (a maximal run of samples deeper than 10 m) for all uncertainty. Families are the replicates for the verdict.
- **Expected direction:** fast start goes with going down (odds ratio above 1), as in T-1947.
- **Strongest rival:** the family's **repertoire** (fast types differ by family) and **depth and time in the dive** (a whale early in a dive is both going down and at a depth where fast codas are common). The label-free type answers the first, the strata the second. **Which whales carried tags** is shown whale by whale.

## Data and who qualifies

- [S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605…7460c` (as in `experiments/inputs.sha256`). Columns used: `Tag`, `TsTo` (s from the start of the tag record, the clock of the depth record, as T-1947), `Focal`, `nClicks`, `ICI1`–`ICI12`, `Unit`, `Name`, `guy_coda_type`.
- [S06](../../SOURCES.md#s06-depth-and-posture) depth `p` and `fs` of each `prh` file, checked against `experiments/inputs.sha256` before scoring.
- **Rows:** `Focal == 1.0`. Left out, each with a count: (1) a call that two tags credit to their own wearer, on both tags: same day, same `nClicks`, every one of the first 12 gaps within 3 ms, and at least 3 such matches whose time offset lies within 3 s of the commonest offset (T-1947's rule, copied from [score.py](../way-down/score.py)); (2) calls after the tag came off (`tools/s06.py` `END`); (3) calls with no depth sample 10 s before or after; (4) calls shallower than 10 m at their start (annotation is thin near the surface, [T-1487](../../theories/current/deaf-surface.md)); (5) units N (`sw078b`, one whale) and ZZZ (`sw103a`, another clan), which are shown but not scored.
- **No join between tables of different clocks.** Each call meets the depth record of its own tag. No partner tag is read.
- **Families:** development **A** = `sw061b`, `sw106a`, `sw106b`, `sw115b`. Test **F** = `sw078c`, `sw090a`; **J** = `sw100a`, `sw100b`, `sw114b`, `sw133a`, `sw134a`; **S** = `sw091a`, `sw091b`, `sw097a`, `sw119a`, `sw119b`; **U** = `sw078a`, `sw085a`, `sw090b`. Tags without wearer calls drop out by themselves.

## Score

1. Strata: depth at the call in [10, 60), [60, 250), [250, ∞) m × time since the excursion began in [0, 60), [60, 180), [180, ∞) s: 9 strata.
2. In each stratum with at least one fast and one slower call, the 2×2 table going down × fast. Add 0.5 to every cell (Haldane), so a stratum with no exceptions stays finite.
3. **Mantel–Haenszel odds ratio** over those strata, per family.
4. **Uncertainty:** 2,000 resamples of whole excursions with replacement within the family, seed 1. The 2.5% quantile of the resampled MH odds ratio is the lower bound.
5. **Gate:** a family is scored only with at least 10 fast and 10 slower calls inside informative strata, from at least 5 excursions. Else it abstains.
6. **Threshold fixed on A:** let `L_A` be the log MH odds ratio of A. A test family **passes** if its log MH odds ratio has the sign of `L_A` and is at least `L_A / 2`, and its bootstrap lower bound lies beyond 1 on that side.
7. **Verdict:** **held across families (exploratory)** if at least 3 of F, J, S, U pass and no scored family has its point estimate on the other side of 1. **Failed** if two or more scored families fail. Otherwise (fewer than 3 scored) **inconclusive**.

## Secondary (do not change the verdict)

- **Label map, the repertoire rival.** The type = the commonest `guy_coda_type` among A's fast calls below 10 m (chosen by the program on A only). Score each family with "this label" against all other calls, by the same rule. If families differ in repertoire, this map should abstain or fail where the label-free one passes.
- **Whale by whale:** for each `Name`, fast calls going down / fast calls, slower going down / slower, and the MH odds ratio.
- **Sensitivities:** going down at 0.3 m/s; dropping the [10, 60) m band.
- **N and ZZZ** shown, not scored.

## What I have already seen

T-1947's page (pooled: fast start 98% of 281 calls going down below 10 m, slower 17% of 574; whale by whale for 5R1 against 1+1+3; FORK of unit U fast calls 33 of 33 going down), F04, T-2742, T-2597, T-2871, T-2639, T-3049. On these tags I counted wearer types by tag (no movement), and, without types, wearer calls going steeply down by family and first descent versus later descents (all 424 fell in the first descent of a dive, none after a climb inside a dive; 3 more in excursions that never passed 30 m), and wearer calls at the surface against the partner tag's depth (5 of about 270 had the partner below 100 m). Those last two questions are therefore untestable and were dropped before this plan. I have not set type against movement.

## Related open PRs (open-prs.tsv read 2026-12-26)

- [#3281](https://github.com/DenisSergeevitch/whales2human/pull/3281) (@aklto): coda type against activity *near the surface*, unit A to F, J, S, U; not found. Same families, other situation (surface activity, VeDBA). Here: below 10 m, going down.
- [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120) (@crimeacs): a table of Dominica calls labelled diving or not. A data table, no family test.
- [#2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) (@crimeacs, draft): a pattern of rhythm and sound does not find diving calls at sea. Other recordings, no tag depth.
- [#3269](https://github.com/DenisSergeevitch/whales2human/pull/3269) (@aklto): own coda on the way down and hunt length. Other outcome.
- [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) (@SeiOkami): listing rate of 1+1+3 below the surface. Rate, not type against movement.

Merged and closest: [T-1947](../../theories/current/way-down.md) (same tags, pooled, by whale; this splits by family, adds time-in-dive strata and drops posture), [F04](../../theories/failed/dive-state.md), [T-2742](../../theories/current/setting-dive.md), [T-2871](../../theories/failed/gulf-fast-start.md) (Gulf: does not carry over), [T-2639](../../theories/current/pacific-fast-start.md) (Pacific: undecided), [T-3049](../../theories/current/dive-call-islands.md), [T-2597](../../theories/current/quick-call-at-surface.md).

## What it cannot show

All tags were used by T-1947, so this is a re-check, not `held`. Families share days (078, 090 hold tags of U and F on one day). Calls in one descent hang together; the bootstrap works on excursions, not calls. That a type goes with a movement does not show that any listener reads it.

## Commands

```sh
python3 -I experiments/meaning-unit-descent/score.py --s19a D/S19A/dswp-2014-2016-retagged-maor-2025.csv --s06 D/S06 --sha experiments/inputs.sha256 --out experiments/meaning-unit-descent/results/score.txt
```

---

## Dated note · 2026-12-26, after the score and an independent review

Added below the plan. Nothing above this line was changed.

1. **What was known.** The opening sentence ("before any program has set coda type against vertical movement on these tags") is wrong. T-1947's programs had done so on the same tags. [fast-opening.txt](../way-down/results/fast-opening.txt), merged on 24 December 2026 in [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947), prints the share going down of fast and of slower calls for ATWOOD, FORK, JOCASTA, PINCHY, SAM, SOPH, TBB and TWEAK. "What I have already seen" names only the pooled result, FORK, and a table by whale for 5R1 against 1+1+3. Only the scorer of this branch had not run before the plan. The cutoffs, the strata, the gate, "half of A's log odds ratio" and "three of four" were chosen with that split public.
2. **The rule cannot tell "nothing to compare" from "pass".** Step 2 calls a stratum informative when it holds one fast and one slower call. With 0.5 in every cell, a stratum where all calls move alike then still gives an odds ratio other than 1 if the groups differ in size. F passes on two such strata and nothing else. Step 4 does not say what happens to a resample with nothing to compare. The program drops it if no stratum holds both kinds of call, and otherwise scores it from the 0.5 alone. All of U's lowest 2.5% of resamples and about half of S's are of that second kind. With nothing added, J passes in F's place and the rule still prints "held". [posthoc_zero_cells.py](posthoc_zero_cells.py) shows what follows.
3. **One whale.** N is left out for being one whale, but U, also one whale, is scored.
4. **Missed related work:** [T-2054](../../theories/current/fast-call-deeper.md) and [#1974](../way-down-prefix-report.md), both merged, and the open [#937](https://github.com/DenisSergeevitch/whales2human/pull/937) and [#356](https://github.com/DenisSergeevitch/whales2human/pull/356).
