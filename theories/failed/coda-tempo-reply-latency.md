# T-5646 · Does one whale's coda tempo predict the other whale's reply latency?

**Retire this forecast (`FAIL_NOT_SUPPORTED`).** In Dominica sperm whale dialogues (`S01`), knowing how fast or slow whale A's just-completed coda was (its total duration and mean inter-click interval) did **not** improve out-of-date-fold forecasts of how long whale B waited before replying, once B's own recent rhythm and elapsed time were accounted for. Across **1,262** deduplicated non-overlapping turns on all **13** Dominica recording dates, adding A's tempo changed equal-date leave-one-date-out (LODO) mean squared error by only **+0.001431** log10-s^2 (95% date-cluster bootstrap CI **[−0.003827, +0.006681]**, positive on 7/13 dates, within-recording permutation one-sided **p = 0.1764**), and pooled error actually **rose** (**−0.001492**, from 0.179177 to 0.180669). Most decisively, on the **1,149** matched exchanges where A also called again *after* B began replying, **A's unheard future coda predicted B's reply latency slightly better (+0.002704) than A's just-heard coda (+0.002076)** (heard minus unheard = **−0.000628**, 95% CI **[−0.002441, +0.001159]**, positive on 6/13 dates). Any weak correlation between A's coda tempo and B's reply gap is consistent with shared local bout tempo rather than a causal acoustic pacing response. These are the original run's results; the [review revision](#review-revision-2027-01-02) below reports the selection written in the frozen plan. Both comparisons are conditional on knowing which whale eventually responds.

- **Track:** T-5646 (opened as `[NEW]`) ([#5646](https://github.com/DenisSergeevitch/whales2human/pull/5646); exploratory test on reused `S01` dates)
- **Owner:** `@kraffty4` with Grok Bot running `$autoresearch`
- **Date:** 2027-01-02
- **Frozen plan:** [`experiments/coda-tempo-reply-latency/plan.md`](../../experiments/coda-tempo-reply-latency/plan.md) (committed at `fce4c7c3` before inspecting any target outcomes)
- **Replay & independent verifier:** [`experiments/coda-tempo-reply-latency/README.md`](../../experiments/coda-tempo-reply-latency/README.md) · [`score.py`](../../experiments/coda-tempo-reply-latency/score.py) · [`check.py`](../../experiments/coda-tempo-reply-latency/check.py) (stdlib-only, exact match to 12 decimal places, `CHECK_PASS`)
- **Source:** Reused [`S01` Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, 3,840 coda rows, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`; Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas 2024, Project CETI / Dominica Sperm Whale Project).

## Plain-language summary

Sperm whales exchange short bursts of clicks called **codas**. Earlier studies here tested whether one whale copies another whale's click count ([T-896](heard-count.md)), coda duration ([T-34](rubato-following.md)), or pauses for two seconds after any coda ([T-1402](../current/pause-summary.md)). Here we asked a different timing question: **when whale A finishes a faster coda, does whale B reply sooner, and when A finishes a slower coda, does B wait longer?**

To separate genuine listening from two whales simply clicking in the same busy or quiet bout, we predicted B's silent reply gap (`log10` seconds from A's last click to B's first click) from B's own prior inter-coda interval and elapsed time (`M0`), then added A's just-completed coda duration and mean inter-click interval (`M1`). We also ran a causal-direction check: we predicted the exact same reply gap using **A's next coda after B had already started replying** (`M_unheard`). Because B could not have heard A's future coda, a real acoustic pacing effect must beat that unheard control. It did not: A's unheard future coda actually scored slightly higher than A's just-heard coda. Both models, including the `M0` baseline, use the identity of the whale that eventually responds, so this is a retrospective comparison conditional on that identity, not a live forecast.

## Closest result, shared encounters, and distinguishing observation

- **Closest studies:** [T-34 (`rubato-following.md`)](rubato-following.md) (whether A's coda duration pulls B's next coda *duration*, heard vs. unheard), [T-380 (`match-latency.md`)](match-latency.md) (whether A *matching B's last rhythm type* shortens B's return latency), [T-463 (`w01-listener-start.md`)](w01-listener-start.md) (whether a W01 closing slowdown at click >= 9 makes another voice start sooner), and [T-1402 (`pause-summary.md`)](../current/pause-summary.md) / [T-1288 (`turn-speed.md`)](turn-speed.md) (whether B pauses after *any* coda of A).
- **Shared encounters:** All 13 Dominica dates in `S01` (2014–2016) are reused across those studies. Every result here is **exploratory** on reused dates.
- **Distinguishing observation:** Out-of-date-fold MSE reduction from adding A's just-heard tempo (`M1`) over B's own prior rhythm and elapsed time (`M0`), compared directly against A's unheard future coda tempo (`M_unheard`) on the same 1,149 exchanges and against 2,000 within-recording permutations.

## Counts, exclusions, and abstentions

Starting from all **3,840** coda rows in `sperm-whale-dialogues.csv` (219 `REC` bouts, 22 tags, 13 recording day-codes), after sorting strictly by `(REC, TsTo, line)`, repairing the 11 double-click rows ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)), and applying the line-3514 `nClicks = 5` rule:

| Stage | Count |
| --- | ---: |
| Total coda rows in `sperm-whale-dialogues.csv` | 3,840 |
| Excluded as `A_heard`: one or two cleaned clicks (8 one-click and 6 two-click codas) | 14 |
| Candidate `A_heard` codas (`nClicks_clean >= 3`, `Duration > 0`) | 3,826 |
| Abstained: no subsequent coda by another role `B != A` in `REC` | 723 |
| Abstained: overlap or gap `<= 0.05` s (or intervening `B` coda) | 927 |
| Abstained: reply gap `> 10.0` s | 388 |
| Abstained: missing `B_prev` or `B_prev2` within 30 s (no own-rhythm baseline) | 415 |
| Excluded: `A_heard` or `B_next` in `coda_pairs.second("dialogues")` ([T-3074](../../tools/coda-pairs.md)) | 111 |
| **Qualified deduplicated turn triplets** | **1,262** |
| **Matched quadruplets with `A_unheard` within 30 s after `B_next`** | **1,149** |

## Main results vs. pre-registered gates

All four coverage gates passed (`13 >= 5` dates, `1,262 >= 100` triplets, `1,149 >= 50` quadruplets). **All four pre-registered support gates failed:**

| Model / comparison | Units (dates) | Equal-date LODO Gain (log10-s^2) | 95% Date-boot CI | Pooled Gain | Pos dates | Gate / note |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| **Primary `M1`** (`log10 Dur + log10 mean_ICI`) | 1,262 (13) | **+0.001431** | [−0.003827, +0.006681] | **−0.001492** | 7 / 13 | **FAIL** (threshold >= +0.005; CI spans 0; LODO range [−0.000044, +0.003026]) |
| Within-`REC` permutation null (2,000 draws) | 1,262 (13) | +0.000598 (SD 0.000878) | — | — | — | **FAIL** (one-sided **p = 0.1764**, two-sided p = 0.1779) |
| Secondary `M1_dur` (`log10 Dur` only) | 1,262 (13) | +0.001857 | [−0.003244, +0.006922] | −0.000546 | 7 / 13 | CI spans 0; pooled negative |
| Secondary `M1_ici` (`log10 mean_ICI` only) | 1,262 (13) | +0.001278 | [−0.002828, +0.005288] | −0.001884 | 8 / 13 | CI spans 0; pooled negative |
| Secondary `M1_nclicks` (`Dur + ICI + nClicks`) | 1,262 (13) | +0.001557 | [−0.004040, +0.007414] | −0.002044 | 6 / 13 | CI spans 0; pooled negative |
| **Causal control: `M1` (heard) on quadruplets** | 1,149 (13) | +0.002076 | — | −0.001189 | — | Matched subset |
| **Causal control: `M_unheard` (future A)** | 1,149 (13) | **+0.002704** | — | — | — | Unheard future coda beats heard coda |
| **Causal contrast (`Heard − Unheard`)** | 1,149 (13) | **−0.000628** | [−0.002441, +0.001159] | — | 6 / 13 | **FAIL** (wrong sign; shared bout tempo suffices) |

- **Classic 7 development dates vs. 6 later dates:** Classic 7 dev dates (`sw061, sw078, sw085, sw090, sw106, sw114, sw119`) averaged **−0.002265**; the 6 later dates averaged **+0.005742**, driven by two small dates (`sw097`, `n = 11`, `+0.019131`; `sw134`, `n = 17`, `+0.016658`), while the largest date `sw061` (`n = 552`) lost (**−0.006374**).
- **Planned known-fault sensitivities (all agree with `FAIL_NOT_SUPPORTED`):**
  - Excluding `sw106a` post-tag-off (`TsTo > 30625` s): `n = 1,242`, equal-date gain **+0.001086**.
  - Excluding missing-click/artifact lines 52, 129, and 3514: `n = 1,258`, equal-date gain **+0.001418**.
  - Without duplicate-view deduplication: `n = 1,373`, equal-date gain **+0.002162** (keeping duplicate tag views inflates the apparent gain by 51%).

## Per-date breakdown (`M0` vs. `M1`)

| Day code | Triplets (`n`) | `M0` MSE | `M1` MSE | Gain (`M0 − M1`) |
| --- | ---: | ---: | ---: | ---: |
| `sw061` | 552 | 0.204264 | 0.210638 | −0.006374 |
| `sw078` | 77 | 0.187793 | 0.188514 | −0.000722 |
| `sw085` | 173 | 0.141746 | 0.139512 | +0.002234 |
| `sw090` | 110 | 0.126480 | 0.121793 | +0.004687 |
| `sw091` | 65 | 0.196606 | 0.186928 | +0.009678 |
| `sw097` | 11 | 0.250920 | 0.231789 | +0.019131 |
| `sw100` | 91 | 0.077484 | 0.075623 | +0.001861 |
| `sw106` | 62 | 0.241742 | 0.236437 | +0.005305 |
| `sw114` | 14 | 0.179551 | 0.197258 | −0.017707 |
| `sw115` | 16 | 0.168334 | 0.174020 | −0.005685 |
| `sw119` | 10 | 0.056912 | 0.060187 | −0.003275 |
| `sw133` | 64 | 0.189982 | 0.197171 | −0.007189 |
| `sw134` | 17 | 0.291689 | 0.275030 | +0.016658 |

## Counterexamples (`sw061`)

- **Fast coda followed by a long reply:** In `sw061b001_513`, line 63 (role 2, `Duration = 0.298` s, `mean_ICI = 0.149` s) was followed by line 64 (role 1) after **9.255 s** (despite role 1's prior interval `P_B = 5.542` s). Similarly, in `sw061b003`, line 1238 (role 2, `Duration = 0.299` s) was followed by line 1240 (role 1) after **7.994 s**.
- **Slow coda followed by an immediate reply:** In `sw061b002_13766`, line 283 (role 1, `Duration = 1.348` s, `mean_ICI = 0.337` s) was followed by line 284 (role 2) after only **0.052 s** (`P_B = 4.235` s). In `sw061b003`, line 543 (role 2, `Duration = 1.186` s) was followed by line 544 (role 1) after **0.051 s**.

## Review revision, 2027-01-02

Following the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/5646#pullrequestreview-6589495431), we reconstructed both runs from the same pinned S01 data and retained the original selection above. The original programs looked at the first eligible coda by any different role after A started and stopped at the first overlap. Two other reviewers identified this discrepancy independently ([cheack](https://github.com/DenisSergeevitch/whales2human/pull/5646#issuecomment-8300823556), [stghoul](https://github.com/DenisSergeevitch/whales2human/pull/5646#issuecomment-8303644132)).

The added [`score_planned.py`](../../experiments/coda-tempo-reply-latency/score_planned.py) and independent [`check_planned.py`](../../experiments/coda-tempo-reply-latency/check_planned.py) follow step 3 of the [frozen plan](../../experiments/coda-tempo-reply-latency/plan.md): select the first eligible coda by a different role that starts strictly after A ends, require `0.05 < G <= 10.0` s, and discard that turn if the selected role B started any coda at or after A's onset and before B's selected reply. This screening searches the whole recording bout, including starts tied with A that precede A in the sorted order. The planned run includes S01 lines 346→348. It shares 1,258 turns with the original run, adds 98 and omits 4. All other features, models, seeds and gates are unchanged. The baseline `M0` remains conditional on knowing the eventual responder.

Correction: the original plan recorded 3,839 coda rows; the pinned file contains 3,840. The frozen plan is preserved unchanged.

| Count | Original run | Planned selection |
| --- | ---: | ---: |
| Total coda rows | 3,840 | 3,840 |
| Candidate A codas | 3,826 | 3,826 |
| Excluded as A: one or two cleaned clicks | 14 | 14 |
| Abstained: no subsequent coda by another role | 723 | 775 |
| Abstained: overlap or gap <= 0.05 s (or intervening B coda) | 927 | 703 |
| Abstained: reply gap > 10 s | 388 | 435 |
| Abstained: missing B history | 415 | 446 |
| Excluded: duplicate views | 111 | 111 |
| **Qualified turns** | 1,262 | 1,356 |
| **Matched turns with unheard future A** | 1,149 | 1,238 |

| Comparison (equal-date LODO gain [95% CI]; pooled gain; positive dates) | Original run | Planned selection |
| --- | --- | --- |
| Primary `M1` | +0.001431 [−0.003827, +0.006681]; pooled −0.001492; 7/13 | +0.001268 [−0.003519, +0.006073]; pooled −0.001412; 8/13 |
| Secondary `M1_dur` | +0.001857 [−0.003244, +0.006922]; pooled −0.000546; 7/13 | +0.001660 [−0.003141, +0.006419]; pooled −0.000633; 8/13 |
| Secondary `M1_ici` | +0.001278 [−0.002828, +0.005288]; pooled −0.001884; 8/13 | +0.000961 [−0.002594, +0.004495]; pooled −0.001959; 8/13 |
| Secondary `M1_nclicks` | +0.001557 [−0.004040, +0.007414]; pooled −0.002044; 6/13 | +0.001303 [−0.003960, +0.006715]; pooled −0.002025; 6/13 |
| Within-`REC` permutation, one-sided p | 0.1764 | 0.1269 |
| Matched heard `M1` | +0.002076 | +0.001837 |
| Matched unheard future A | +0.002704 | +0.002162 |
| Heard minus unheard [95% CI] | −0.000628 [−0.002441, +0.001159] | −0.000325 [−0.001753, +0.001121] |
| Corrected development dates (`sw119`, not `sw115`) | −0.002609 | −0.001657 |
| Remaining six dates | +0.006144 | +0.004680 |
| Verdict | `FAIL_NOT_SUPPORTED` | `FAIL_NOT_SUPPORTED` |

Both runs pass the coverage gates and fail all four support gates. The two programs agree on the planned counts and primary gains. This revision also corrects the original table's positive-date counts for `M1_dur` (8/13 to 7/13) and `M1_nclicks` (7/13 to 6/13), and restores `sw119` to the development dates. No data or thresholds changed.

| Day code | Planned turns | Planned `M0` MSE | Planned `M1` MSE | Planned gain |
| --- | ---: | ---: | ---: | ---: |
| sw061 | 633 | 0.208015 | 0.213520 | −0.005506 |
| sw078 | 92 | 0.203157 | 0.202991 | +0.000165 |
| sw085 | 174 | 0.145055 | 0.142719 | +0.002336 |
| sw090 | 110 | 0.134526 | 0.130059 | +0.004467 |
| sw091 | 65 | 0.191997 | 0.183448 | +0.008549 |
| sw097 | 11 | 0.245054 | 0.227629 | +0.017425 |
| sw100 | 88 | 0.081511 | 0.079855 | +0.001655 |
| sw106 | 62 | 0.243716 | 0.238517 | +0.005199 |
| sw114 | 14 | 0.171682 | 0.187169 | −0.015487 |
| sw115 | 16 | 0.166422 | 0.174137 | −0.007715 |
| sw119 | 10 | 0.055117 | 0.057894 | −0.002777 |
| sw133 | 64 | 0.188815 | 0.195802 | −0.006987 |
| sw134 | 17 | 0.287911 | 0.272756 | +0.015155 |

## Limits and next decisive test

- **Scope limits:** This test covers only non-overlapping reply gaps (`0.05 < G <= 10.0` s) on reused Dominica `S01` annotations where role labels are retrospective and partial coverage means an empty interval cannot prove silence. It does not support a consistent cross-date linear pacing effect of A's completed coda tempo on B's non-overlapping reply latency in `S01`. An independent reviewer ([comment](https://github.com/DenisSergeevitch/whales2human/pull/5646#issuecomment-8300823556)) planted effects after seeing the results and found, in one run per slope, that some moderate effects did not pass all four gates; this was not a power study, so a null result does not rule out moderate effects. It also does not rule out overlapping-entry entrainment (`G <= 0.05` s), nonlinear/individual-specific effects, or effects in unseen populations.
- **Next decisive test:** Only needed if new, independently localized, time-synchronized multi-whale recordings become available where two whales' individual rhythms and acoustic arrival times are verified without retrospective role assignment.
