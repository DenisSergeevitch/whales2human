# T-1866 · Are two voices closer in tempo within 5 s than over 15 s apart? The answer depends on how calls are sorted by rhythm

**Corrected on 27 December 2026.** The published step of +.048 on S01 is not tempo alone. Our sorting puts most `1+1+3` calls and the even five-click calls into one class, so part of the step is "two calls close in time have the same rhythm". With the call types listed by the authors of the data the step is +.035 on S01 and +.028 on S19A. With another sorting that keeps the two rhythms almost apart it is +.001 and +.003, not told from zero. Nor is it shown to be special to the first 5 s: in our follow-up [T-2068](tempo-agreement-windows.md) calls 5 to 15 s apart were about as close. The [correction](#correction-27-december-2026) has the numbers. Below it the page is as published, with dated notes.

*The old title was "Two whales match tempo more closely within 5 s than across an episode (answering not separated from shared state)".*

**Open exploratory lead (extends [T-1560](agreement-scale.md)).** [T-1560](agreement-scale.md) showed that whales in one Dominica episode share the same **kind** of coda mostly at the episode scale (`.516` within 5 s vs `.510` over 15 s away) and noted that *"whales may still adjust tempo or timing to each other."* Applying the same four-scale decomposition to **kind-centered log-tempo** (`ln(mean_ICI) - mean_kind(ln(mean_ICI))`) on [S01](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, 13 days, 111 episodes, 2,124 calls; cross-tag deduplicated: 98 episodes, 1,963 calls) and [S19A](../../SOURCES.md#s19a-retagged-deployment) (`14` days, `119` episodes, `1,799` calls) finds a short-timescale (`<= 5 s`) tempo step beyond the `> 15 s` episode baseline: `step_moment = +0.04781 [+0.01579, +0.08279]` on `S01` (`p_perm = 0.001`, post-hoc circular-shift `p_circ = 0.010`, `10/13` days, `LODO [+0.03689, +0.05546]`; cross-tag deduplicated `+0.05228 [+0.01667, +0.09352]`, `9/13` days; same-kind-only `+0.06285 [+0.01027, +0.11709]`) and `+0.06869 [+0.01306, +0.15084]` on `S19A` (`p_perm = 0.001`, `p_circ = 0.020`). **Directional answering is not separated from shared local state or retrospective caller-label splits**; this four-scale distance test is undirected, and the related directional test controlling for prior tempo is [T-34](../failed/rubato-following.md).

2026-12-23 · exploratory (reanalysis on reused S01 and S19A) · @lebedevilya · [#1866](https://github.com/DenisSergeevitch/whales2human/pull/1866) · [Plan](../../experiments/tempo-agreement-scale/plan.md) frozen in `3cc6d386d` before scoring · [Score](../../experiments/tempo-agreement-scale/score.py) · [Check](../../experiments/tempo-agreement-scale/check.py) · [Post-hoc circular-shift check](../../experiments/tempo-agreement-scale/posthoc_falsify.py) · Corrected 2026-12-27 by @lebedevilya with an AI agent, [#4054](https://github.com/DenisSergeevitch/whales2human/pull/4054)

## Correction, 27 December 2026

The program of this page again, with only the rhythm class changed. Exploratory, on the same recordings (`S01` and `S19A` share underlying Dominica deployments, so their agreement is not an independent replication), and the outcome was partly known before. The fault, all six sortings on more contrasts and how to read them are on the page of [T-2068](tempo-agreement-windows.md#correction-27-december-2026-the-rhythm-class-decides-the-size).

| Calls sorted by | S01, within 5 s against over 15 s | S01 without tag copies | S19A | Share of that step in the whole likeness, S01 and S19A | Rule of this plan (S01) |
| --- | --- | --- | --- | ---: | --- |
| Gaps over 1.5 × median, **published** | +.048 (+.016 to +.083) | +.052 (+.017 to +.094) | +.069 (+.013 to +.151) | 20%, 31% | Tempo matching |
| The same, lower middle gap | +.001 (−.015 to +.015) | +.001 (−.014 to +.014) | +.003 (−.008 to +.014) | 2%, 3% | Inconclusive |
| The same, upper middle gap | +.056 (+.021 to +.094) | +.058 (+.020 to +.103) | +.070 (+.013 to +.154) | 20%, 29% | Tempo matching |
| Click count only | +.055 (+.009 to +.103) | +.059 (+.011 to +.109) | +.070 (+.006 to +.155) | 18%, 25% | Tempo matching |
| Type listed in S19A | +.035 (+.019 to +.053) | +.034 (+.017 to +.052) | +.028 (+.011 to +.043) | 47%, 35% | Tempo matching |
| Listed type, the even fives as one, *added after the others were seen* | +.029 (+.005 to +.050) | +.025 (−.005 to +.048) | +.012 (−.010 to +.028) | 30%, 7% | Tempo matching |

- **"Tempo matching" is the name of a rule in our plan and not a finding.** The rule compares calls within 5 s with calls over 15 s apart. It cannot say that the first 5 s are special, nor that one whale matches the other.
- **Which step shrinks more also depends on the sorting.** The other step of this page goes from the episode to the rest of the day. With the listed types it shrinks more than the step within 5 s: from +.129 to +.023 (−.003 to +.048) on S01 and from +.120 to +.039 (+.010 to +.066) on S19A, that is by 82% and 68% against 27% and 59%. With the even fives as one it is the other way round on S19A: +.120 to +.083 (−31%) against +.069 to +.012 (−82%). So about half of the fall to +.039 comes only from splitting `5R` by duration. With the lower middle gap the step within 5 s loses 97% and 96% (S01, S19A), the episode step 76% and 56% (with a thin margin on S01: +.031, band −.00008 to +.073).
- **Shuffled calls:** p is .004 or less in all three columns, except with the lower middle gap (.898, .941 and .705) and with the even fives as one on S19A (.449).
- **The circular shift below was not repeated.** It used the published class, so it shares the fault.

Tests by others that bear on this page:

- [T-2307](two-animals-tempo.md) by @maxim-k: one whale under two labels through a whole exchange does not explain the step. It saw first that the step depends on the class, and nothing marks 15 s as the end of the closeness.
- [T-2742](setting-dive.md#tempo-the-rule-said-yes-but-it-was-two-types) by @makifag: with quick five-click calls apart the steps of this page fall to less than half, on nine days.
- [T-2775](../../experiments/few-days/README.md) by @Danikanik: bands from 13 or 14 redrawn days, like all on this page, are too narrow.

## Four-scale tempo distance (equal-day weighting; lower `|z_i - z_j|` = closer tempo)

| Corpus & measure | Days | Ep | Calls | Moment (`<= 5 s`) | Episode (`> 15 s`) | Same day (other ep) | Other days | `step_moment` (`ep - mom`) [95% CI] | `p_perm` | `step_episode` (`day - ep`) [95% CI] | Moment share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: |
| **S01 kind-centered** | 13 | 111 | 2,124 | 0.30751 | 0.35532 | 0.48390 | 0.54271 | **`+0.04781 [+0.01579, +0.08279]`** | 0.001 | `+0.12857 [+0.05902, +0.20045]` | 20.3% |
| **S01 cross-tag dedup, kind-centered** | 13 | 98 | 1,963 | 0.29794 | 0.35022 | 0.48556 | 0.52032 | **`+0.05228 [+0.01667, +0.09352]`** | 0.001 | `+0.13534 [+0.05959, +0.21889]` | 23.5% |
| **S01 same-kind only** | 13 | 89 | 1,125 | 0.22235 | 0.28520 | 0.45563 | 0.59910 | **`+0.06285 [+0.01027, +0.11709]`** | 0.001 | `+0.17043 [+0.09726, +0.25588]` | 16.7% |
| S01 cross-tag dedup, same-kind only | 13 | 77 | 1,014 | 0.22266 | 0.28802 | 0.46374 | 0.58408 | `+0.06536 [+0.01077, +0.12283]` | 0.001 | `+0.17572 [+0.09582, +0.27062]` | 18.1% |
| S01 raw `ln(mean_ICI)` | 13 | 111 | 2,124 | 0.37178 | 0.42395 | 0.58348 | 0.68302 | `+0.05217 [+0.00383, +0.10374]` | 0.001 | `+0.15953 [+0.08468, +0.23628]` | 16.8% |
| **S19A kind-centered** | 14 | 119 | 1,799 | 0.27842 | 0.34711 | 0.46728 | 0.49907 | **`+0.06869 [+0.01306, +0.15084]`** | 0.001 | `+0.12017 [+0.03816, +0.20626]` | 31.1% |
| **S19A same-kind only** | 14 | 85 | 860 | 0.20877 | 0.28240 | 0.44680 | 0.55180 | **`+0.07364 [+0.00820, +0.16096]`** | 0.001 | `+0.16439 [+0.06871, +0.26495]` | 21.5% |
| S19A raw `ln(mean_ICI)` | 14 | 119 | 1,799 | 0.36535 | 0.41249 | 0.57419 | 0.65250 | `+0.04713 [-0.02112, +0.13877]` | 0.015 | `+0.16171 [+0.07024, +0.24830]` | 16.4% |

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the raw pace in S01 gives +0.03942 [−0.00376, +0.08622] on 2,093 calls in 134 episodes, in place of +0.05217 [+0.00383, +0.10374], so its range takes in zero. As many borders at other codas of that day do the same in 20 of 20 copies. The six other rows whose range leaves out zero keep that, and the answer stays.

- **Stability:** On `S01` kind-centered, `step_moment` is positive on `10/13` days, call-equal `+0.05354`, and every leave-one-day-out stays between `+0.03689` and `+0.05546`. Removing cross-tag duplicate copies in `S01` (`<= 2 ms` on the same day and `nClicks` across different tags, keeping one copy: `346` of `3,774` calls dropped, leaving `3,428` kept calls and `1,963` eligible calls) yields `+0.05228 [+0.01667, +0.09352]` (`9/13` days, `LODO [+0.03680, +0.05953]`). On `S19A` kind-centered, `10/14` days, call-equal `+0.03924`, leave-one-day-out `[+0.03399, +0.07675]`.
- **Episode and day scales still dominate** *(published class; corrected on 27 December 2026: here stood "Even though the `< 5 s` step is real", which this page does not show)*: the episode and day scales together hold **79.7%** (`S01`; **76.5%** cross-tag deduplicated) and **68.9%** (`S19A`) of the total excess (`step_episode = +0.12857` on `S01`, `+0.12017` on `S19A`), reinforcing [T-1560](agreement-scale.md)'s rule to benchmark against the episode, not other days.

## Post-hoc circular-shift check (`posthoc_falsify.py`)

- **Within-episode circular-shift null (199 draws, seed `2026`, preserving each caller's own temporal autocorrelation):**
  - `S01`: observed `+0.04781` vs circular-shift null mean `+0.00199`, **`p_circ = 0.010`**.
  - `S19A`: observed `+0.06869` vs circular-shift null mean `-0.00130`, **`p_circ = 0.020`**.
  - So the `< 5 s` closeness, with the published class, is **not** an artifact of slow independent drift by each caller.
- **Review correction (direction):** An earlier draft reported a pooled past-vs-future 5 s `|z_i - z_j|` contrast as evidence of time symmetry. Review showed that `|z_i - z_j|` is identical from both pair endpoints (so planted 10%–100% one-way copying on the same timestamps produces the same near-zero difference), and that contrast has been removed. This four-scale analysis does not separate directional answering from shared local state; see [T-34](../failed/rubato-following.md) for a directional test controlling for the caller's own previous tempo.

## Limits and next decisive test

- **Shared underlying Dominica deployments:** `S01` and `S19A` overlap heavily on 2014–2016 Dominica recordings, so `S19A` is a cross-check of table/bout/duplicate handling, not an independent ocean.
- **Retrospective caller labels:** As in [T-1560](agreement-scale.md), one whale split across two `Whale` labels would create `< 5 s` tempo closeness without interaction between two animals.
- **Several conversations in one S01 file:** in the largest such file the caller numbers start again in each conversation. [T-2595](one-name.md) read the S01 contrast by conversation: +.044 (+.012 to +.087) against +.052 by file. It stands.
- **Next decisive test:** *(27 December 2026: fix one way of sorting rhythms before the score.)* Repeat the `< 5 s` vs `> 15 s` tempo test (plus a directional test controlling for each caller's own previous tempo, as in [T-34](../failed/rubato-following.md)) on **independently localized callers** (e.g. stereo or multi-tag deployments where caller identity is separated acoustically) on untouched encounters.

## Which marks were in before the next start?

[T-2263](../failed/tempo-before-onset.md) reproduced both S01 contrasts.
After screening tag copies, 802 of 2,924 near pairs had an unfinished
earlier call. The contribution from completed calls with a same-role
comparison was +.024255 of +.052283. In a separate first-gap forecast
on the same dates, a quarter step toward the other role's latest
opening lost to repeating the returning role's previous gap on all 13.
