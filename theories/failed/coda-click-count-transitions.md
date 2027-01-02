# T-4562 · Click-Count Jump Locality and Up-vs-Down Asymmetry Across Oceans (`HETEROGENEOUS_OR_NULL`)

- **Status:** `HETEROGENEOUS_OR_NULL` (exploratory reanalysis of familiar public catalogues `S19A`, `S782M`, `S02`; no discovery or progress-bar change)
- **Frozen plan:** [`experiments/coda-click-count-transitions/plan.md`](../../experiments/coda-click-count-transitions/plan.md) (committed in `f8de8dae15` before scoring)
- **Full report & artifact:** [`report.md`](../../experiments/coda-click-count-transitions/report.md) · [`results.json`](../../experiments/coda-click-count-transitions/results.json)
- **Scorer & independent stdlib verifier:** [`score.py`](../../experiments/coda-click-count-transitions/score.py) · [`check.py`](../../experiments/coda-click-count-transitions/check.py) (`CHECK_PASS max_exact_diff=0.000e+00`)

## Plain-language summary

When sperm whales switch coda click count ($n_t \neq n_{t+1}$, removing trivial self-repetition via the run-collapsed jump chain), do they make smaller click-count jumps than expected under a within-bout valid-jump permutation null, and do they step up more often than down?

Across the two pre-registered primary oceans (`S19A` Dominica focal bouts `<= 10 s` and `S782M` Mediterranean clean recording-ordered sequences), **cross-ocean step-size locality does not clear the frozen replication gate and no directional up-vs-down asymmetry is detected (intervals admit either direction)**:

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [every click listed once](../../experiments/s19a-rows/README.md) the Dominica part stays as open as before, −.644 (95% interval −1.054 to +.012) on 196 jumps. **With the joined codas cut apart too the interval is −1.056 to −.030, and the rule of the plan gives `LOCAL_SYMMETRIC`.** Nine of the rows behind it hold two or three codas each, one of them 15 clicks for three codas of five. The interval still ends close to zero. With 20 other draws of random numbers it lies below zero in 19, and in none on the published table. If the nine rows (lines 176, 293, 396, 860, 1238, 1340, 1650, 1753 and 1882) are left out of the table with corrected clicks instead, the word is `LOCAL_SYMMETRIC` too, −.732 (−1.211 to −.005) on 183 jumps. If they are left out of the published table, the published word stays, −.695 (−1.167 to +.016) on 187 jumps. It also stays if all 77 rows that the repair changes are left out of the published table, −.729 (−1.217 to +.030) on 179 jumps. *Corrected 2 January 2027 ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)) after a review by @DenisSergeevitch:* this note first said that the published word stays without the nine rows, and did not say in which table.

- **Primary 1 (`S19A`, 13 tag-days, 200 jumps):** `Delta_step = -0.5962` (`p_step = 0.0005`, LODO `[-0.6754, -0.1022]`), **but** the date-cluster bootstrap 95% CI `[-0.9941, +0.0117]` crosses zero (`locality_replicated = False`) because between-date variance is large across 13 days. No directional asymmetry is detected (`A_up = +0.0200`, 95% CI `[-0.0633, +0.0735]`, exact `p_rev = 0.6113`, interval admits either direction). Because the cross-tag screen retains one copy of 51 pairs where both rows are labeled `Focal == 1`, individual attribution is qualified; dropping both rows of all 51 pairs leaves `197` jumps and leaves both gates unchanged (`Delta_step = -0.6208`, 95% CI `[-1.0223, +0.0014]`, `A_up = +0.0152`, exact `p_rev = 0.7246`).
- **Primary 2 (`S782M`, 78 dates, 1,525 jumps):** Pooled `Delta_step = -0.0902` (95% CI `[-0.1335, -0.0471]`, `p_step = 0.0005`, LODO `[-0.0997, -0.0822]`; robust to `codamax >= 0.80` at `-0.0922`), driven by **Hellenic (`HEL`)** (`Delta_step = -0.1204`, 95% CI `[-0.1781, -0.0610]`, `p = 0.0005`) while absent in **Balearic (`BAL`)** (`Delta_step = -0.0178`, 95% CI `[-0.0350, +0.0014]`, `p = 0.1664`). No directional asymmetry is detected (`A_up = +0.0020`, 95% CI `[-0.0229, +0.0251]`, `p_rev = 0.9132`, interval admits either direction).
- **Secondary (`S02`, Pacific numeric-`coda_number` scope, encounter-order without timestamps, 192 dates, 10,606 jumps; excludes 3,077 alphanumeric IDs incl. 1,097 `TON` rows):** Shows step-size locality (`Delta_step = -0.1893`, 95% CI `[-0.2509, -0.1373]`, `p_step = 0.0005`) and a slight downward excess (`A_up = -0.0126`, 95% CI `[-0.0211, -0.0043]`, `p_rev = 0.0023`), but lacks per-coda timestamps and single-whale isolation.
- **Approximate-null deviation & post-hoc sampler check:** Unlike `plan.md` §4 (50 attempts per draw), `score.py` switched the remaining draws of a bout to a `4*L`-step Markov chain from the observed order after one failure, so the pre-registered nulls are **approximate nulls**. Post-hoc exact permutation counting on `S19A` (`Delta_step = -0.6012`, `B = 10,000` CI `[-1.0068, +0.0170]`) and longer burned-in independent restarts (`500` attempts, `4` restarts, `40L` burn-in, `8L` thinning: `S19A` `-0.6013`, CI `[-1.0066, +0.0096]`; `S782M` `-0.0894`, CI `[-0.1353, -0.0452]`; `BAL` `-0.0189`, `p = 0.1499`; `HEL` `-0.1202`, `p = 0.0005`) leave every gate unchanged.

## Key results table

| Dataset / Subset | Dates | Jumps | `Delta_step` | 95% Date-Boot CI | `p_step` | `A_up` | 95% Date-Boot CI | `p_rev` |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | :--- | ---: |
| **`S19A` (Primary 1, 10 s, approx null)** | 13 | 200 | `-0.5962` | `[-0.9941, +0.0117]` | `0.0005` | `+0.0200` | `[-0.0633, +0.0735]` | `0.6113` (exact) |
| **`S782M` (Primary 2, pooled, approx null)** | 78 | 1,525 | `-0.0902` | `[-0.1335, -0.0471]` | `0.0005` | `+0.0020` | `[-0.0229, +0.0251]` | `0.9132` (mc) |
| `S782M` `BAL` | 38 | 451 | `-0.0178` | `[-0.0350, +0.0014]` | `0.1664` | `-0.0377` | `[-0.0753, +0.0000]` | `0.0856` (mc) |
| `S782M` `HEL` | 40 | 1,074 | `-0.1204` | `[-0.1781, -0.0610]` | `0.0005` | `+0.0186` | `[-0.0090, +0.0472]` | `0.2332` (mc) |
| `S782M` `codamax >= 0.80` | 76 | 1,221 | `-0.0922` | `[-0.1461, -0.0443]` | `0.0005` | `+0.0025` | `[-0.0265, +0.0339]` | `0.9132` (mc) |
| `S02` (Secondary, numeric-ID encounter-order) | 192 | 10,606 | `-0.1893` | `[-0.2509, -0.1373]` | `0.0005` | `-0.0126` | `[-0.0211, -0.0043]` | `0.0023` (mc) |
| Post-hoc: `S19A` exact null (`B=10,000`) | 13 | 200 | `-0.6012` | `[-1.0068, +0.0170]` | — | `+0.0200` | `[-0.0633, +0.0735]` | `0.6113` (exact) |
| Post-hoc: `S19A` drop both of 51 dual-focal pairs | 13 | 197 | `-0.6208` | `[-1.0223, +0.0014]` | `0.0005` | `+0.0152` | `[-0.0668, +0.0643]` | `0.7246` (exact) |

## Strongest competing explanation and next decisive test

- **Strongest competing explanation:** Within-file or within-encounter multi-whale turn-taking and repertoire clustering (e.g., two whales alternating narrow click-count repertoires, or gradual bout-level context shifts across a recording file without timestamps) can create apparent click-count locality in `S782M` (`HEL`) and `S02`, while `S19A` focal bouts (with 51 dual-wearer rows excluded or retained) have too few switching days (13 tag-days) to rule out zero under date-cluster resampling.
- **Next decisive test:** Repeat the run-collapsed jump-chain test on larger multi-year single-whale timestamped DTAG deployments (with independent caller identity) across >= 30 dates per ocean, separating within-type rubato/ornamentation from genuine click-count switches.

## Reproduction

```bash
python3 -I experiments/coda-click-count-transitions/score.py --self-test
python3 -I experiments/coda-click-count-transitions/score.py --data-dir "$D"
python3 -I experiments/coda-click-count-transitions/check.py --data-dir "$D"
```
