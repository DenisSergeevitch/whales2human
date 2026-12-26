# Plan · Does a call on the way up say how long the caller stays up?

Branch `caller-ascent-coda-stay` · owner: contributor of this fork (handle to be filled at submission) · agent: Claude (Opus 5.5) through Claude Code · 25 December 2026.

This plan was committed **before any ascent, stay or cue was computed on any date**, development or later. The agent has not looked at the depth records or S19A coda times of any date for this question.

## Stage and check

- **Stage 3, Caller ("tie a call to what the caller itself does next"), check `held`** (now 1 of 4: found only).
- **The exact result that would pass it** is criteria P1 to P4 below on the later recordings.
- **Why it can still not count as held, stated in advance.** The later Dominica dates (1 April 2015 to 13 May 2016) are already scored ([which recordings count](../README.md#which-recordings-count)). sw103a has been used for other outcomes (W02 addendum in #876, T-1590, caller-own-turn). None of these was used to choose *this* rule, which is fixed here from the literature and fitted on the seven development dates only. But their dive outcomes have been examined by others. A public coda table with the caller's depth outside these 14 dates does not exist (S04 May 2018 has no deployment clock and S429C gives no depth above 92 m on those tags, as [last-buzz-plan](../last-buzz-plan.md) and [calling-together](../../theories/failed/calling-together.md) found; [quorum-descent-plan](../quorum-descent-plan.md) reached the same conclusion). **So a pass is reported as "passed the planned criteria on reused later dates"**. Whether that counts as `held` is left to the maintainer, and `assets/progress.json` is not changed by this branch. A failure is reported as a failure.

## Question and reason for the cue (chosen before any data)

When a tagged sperm whale returns from a deep dive, does its own coda made **on the final ascent** forecast how long it then stays near the surface, beyond what its dive and movement already say?

Reason, from the literature and not from these data: codas are produced mostly near the surface and in social groups at the surface (Whitehead & Weilgart 1991; Watwood et al. 2006, Dominica field descriptions by Gero and colleagues). A whale that calls on its way up may be heading into a social surface period, which lasts longer than an ordinary breathing stay. **Expected direction: a coda on the ascent goes with a longer stay.** The mechanical rival is recovery: the stay grows with the depth and length of the dive just finished ([T-1862](../../theories/failed/breath-ahead.md): about 19% longer per km deeper), and with how the whale is moving as it arrives.

## Closest work and how this differs

- [T-1590 surface opening](../../theories/current/surface-opening.md) (#1590): W02 fast opening of the wearer's codas **in the top 10 m** against time to its next 30 m dive. Inconclusive, 3 later surface intervals. Here the cue is any own coda **on the ascent, before the stay begins**, and every qualifying stay is a unit, with or without a coda.
- [T-428 surface codas and the next dive's depth](../../theories/current/dive-depth.md): surface codas against the **next dive's depth**. Inconclusive on 7 cue dives.
- [W02](../../discoveries/dive.md), #876: fast opening at depth against time away. The outcome here is the time **up**, not down.
- Open [#2966](https://github.com/DenisSergeevitch/whales2human/pull/2966) (T-2966): a call while coming up against **another** whale leaving the surface (listener, 7 of 18). Here the caller itself.
- Open [#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907) (T-2907): a whale's own click record forecasts when a rest ends, S429C, no codas. Its rival is the type of rival used here; its cue is not a call.
- Open [#2892](https://github.com/DenisSergeevitch/whales2human/pull/2892), [#3000](https://github.com/DenisSergeevitch/whales2human/pull/3000), [#2977](https://github.com/DenisSergeevitch/whales2human/pull/2977): other whales' departures, forecast weighting, buzz-free minutes. None tests an ascent coda against the caller's own stay.
- Claims of this contributor not yet public (`surface-opening-departure`, `caller-dive-coda-rate`, `caller-deep-stay`, 2026-12-22/23) used codas at the surface or deeper than 10 to 100 m against time **away**. Not repeated here.

Encounters shared with all of these: the 14 Dominica dates of S19A/S06. What would separate the explanations: a coda that forecasts the stay when max depth, dive length and arrival movement are held fixed; a placebo coda earlier in the same dive (below) that forecasts it equally would point to a "social day" rather than the ascent call.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605…9856`, as in [inputs.sha256](../inputs.sha256)). Columns `Tag`, `TsTo` (s from tag start, the S06 clock), `Duration`, `Whale` (`1` = the tag wearer), `nClicks`, `TagOnTime`, `Date`.
- [S06](../../SOURCES.md#s06-depth-and-posture) v2 `prh` files, SHA-256 as in [inputs.sha256](../inputs.sha256). Fields `p` (depth, m), `pitch` (rad), `fs`.
- **Repairs:** read through [tools/s06.py](../../tools/s06.md) with `S06_REPAIR=faults,end` (depth faults bridged, record cut where the tag came off). Heading and roll are not used, so the compass repair is irrelevant. Pitch is used only in the horizontal-speed proxy; its [drift](../../discoveries/drifting-posture.md) on 10 tags is **not** repaired, so a sensitivity without that proxy is pre-declared (S2).
- No other input. Nothing downloaded for this study; all files were already in the shared data folder and are verified against the pinned SHA-256 before use.

## Split (fixed)

- **Development (fit only):** the 7 development dates of [which recordings count](../README.md#which-recordings-count): 2014-04-16 (sw106a, sw106b), 2014-04-24 (sw114a, sw114b), 2014-04-29 (sw119a, sw119b), 2015-03-02 (sw061b), 2015-03-19 (sw078a, sw078b, sw078c), 2015-03-26 (sw085a), 2015-03-31 (sw090a, sw090b).
- **Later (scored once):** 2015-04-01 (sw091a, sw091b), 2015-04-07 (sw097a), 2015-04-10 (sw100a, sw100b), 2016-04-12 (sw103a), 2016-04-24 (sw115b), 2016-05-12 (sw133a, sw133b), 2016-05-13 (sw134a). Ten tags, 8 dates.
- A tag is used only if S19A lists at least one row for it and its S06 file is present.

## Units and rules (every constant)

1. **Depth.** Repaired `p`, then a centred running median of 5 samples (as W02's `dive.py`). Time of sample `i` is `i / fs` s.
2. **Annotated span** of a tag: from the earliest to the latest `TsTo` of any S19A row of that tag (any `Whale`). Outside it, absence of codas is unknown.
3. **Deep dive.** A maximal run of samples with depth > 10 m whose maximum depth is ≥ 100 m and whose length is ≥ 300 s. Its start `t0` is the first sample > 10 m; its end `tA` is the first sample ≤ 10 m after it (arrival).
4. **Final ascent.** `tU` = the last sample of the dive with depth ≥ 100 m. Window `[tU, tA]`.
5. **Stay (outcome).** From `tA` to the first later sample with depth > 30 m (`tN`). `Y = ln(tN − tA)` in seconds. If depth never exceeds 30 m before the (repaired) end of record, the stay is **censored** and excluded; censored counts are reported per set.
6. **Eligible unit:** `tU ≥` span start and `tA ≤` span end (rule 2), stay not censored. One unit per deep dive.
7. **Cue `C`.** `C = 1` if at least one S19A row of the same tag with `Whale == 1` and `nClicks ≥ 3` has `TsTo ≥ tU` and `TsTo + Duration ≤ tA`; else `0`. Only information before `tA` enters.
8. **Rival features (all known at `tA`):**
   - R1 `ln(max depth of the dive, m)`
   - R2 `ln(tA − t0, s)`, the dive's length
   - R3 mean vertical speed over `[tA − 60 s, tA]`: (depth at `tA` − depth at `tA − 60 s`) / 60, m/s (negative = rising)
   - R4 horizontal-speed proxy over the same 60 s: for each whole second `k`, `|vz_k| / tan(max(|pitch_k|, 15°))` with `vz_k` the 1 s depth change and `pitch_k` the published pitch at that second; the mean, capped at 4 m/s
   - R5 elapsed time on tag, `tA / 3600` h
   - R6, R7 time of day: `sin` and `cos` of `2π h / 24`, `h` = `TagOnTime` (clock as listed in S19A) + `tA`. If `TagOnTime` is missing for a tag (sw133a), R6 and R7 are set to the development mean (0 after standardising).
9. **Model.** Ordinary least squares with intercept. Features standardised with development means and SDs. Rival model **R** uses R1–R7; cue model **RC** uses R1–R7 and `C`. Both are fitted on development units only, once.
10. **Score on later units.** `MSE_R`, `MSE_RC` (on `Y`). Gain `G = 1 − MSE_RC / MSE_R`.
11. **Uncertainty.** Date-cluster bootstrap of the later units: resample later dates with replacement, 2,000 draws, `numpy.random.default_rng(20261225)`, recompute `MSE_R − MSE_RC` per draw with the development fit fixed. Report the 2.5 and 97.5 percentiles. Same-date tag pairs (shared dives, a coda possibly credited to two wearers) stay together in one cluster.

## Verdict rules (fixed)

- **INCONCLUSIVE** if the later set has fewer than 20 eligible units, or fewer than 4 dates with a unit, or fewer than 5 units with `C = 1` or fewer than 5 with `C = 0`.
- **PASS** (passes the planned criteria) only if all hold:
  - P1 the development coefficient of `C` in RC is > 0 (expected direction);
  - P2 `G ≥ 0.03` on the later units;
  - P3 the bootstrap 2.5 percentile of `MSE_R − MSE_RC` is > 0;
  - P4 the gain is positive on at least half of the later dates that have both a `C = 1` and a `C = 0` unit (per-date `MSE_R − MSE_RC` > 0).
- **FAIL** otherwise.

## Pre-declared secondary checks (do not change the verdict)

- S1 **Placebo cue:** own coda (rule 7) earlier in the same dive, in `[t0, tU)`. If it gains as much as `C`, the effect is "a calling day", not the ascent call.
- S2 Rival without R4 (pitch drift).
- S3 One tag per date (the first letter in alphabetical order), to remove shared dives.
- S4 Cue as count, `ln(1 + n)` of qualifying own codas.
- S5 Development leave-one-date-out gain (diagnostic of the development fit).
- S6 Per-unit listing of later units: tag, `tA`, max depth, `C`, stay, both forecasts.

## Strongest rival and what the test cannot exclude

Recovery and movement (R1–R4) and the time of day (R6–R7). The test cannot exclude: annotation coverage that is denser in social periods (a coda is more likely to be *annotated* when a whale is socialising, which also lengthens stays); caller misattribution of `Whale == 1`; that a stay ending at 30 m is not a foraging dive; clock and pitch errors. A timing association of this kind says nothing about intent or meaning.

## Commands (to be filled with outputs in the result)

```sh
D=<folder holding S01/retag.csv and S06/>
S06_REPAIR=faults,end python3 -I tools/s06.py run experiments/caller-ascent-stay/score.py "$D" --dev
S06_REPAIR=faults,end python3 -I tools/s06.py run experiments/caller-ascent-stay/score.py "$D" --later
```

The development run may be executed before the later run to check the code (development data only). The later run is executed once after the script is committed.
