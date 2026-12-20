# T-65 · Caller speeding up did not predict partner speeding up (exploratory)

**Verdict:** Failed (exploratory null result). When a caller sped up its median inter-click interval relative to its own previous coda (`med_ICI_curr < med_ICI_prev_same` within `30 s`), the responding whale did **not** speed up its own next coda more often than when the caller slowed down or held steady (`373/722`, 51.7% vs `371/709`, 52.3%, `Delta = -0.0067`, within-`(REC, Partner)` perm `p = 0.8216`).

- **Owner:** [@Darknesslog](https://github.com/Darknesslog)
- **PR:** [#65](https://github.com/DenisSergeevitch/whales2human/pull/65)
- **Status:** Exploratory (selected from a 10-test local screening suite before opening this PR; explicitly marked exploratory per `AGENTS.md`).
- **Source:** [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`)
- **Script:** [experiments/tempo_convergence.py](../../experiments/tempo_convergence.py) (stdlib-only by default; optional `--z3` proves tempo-comparison trichotomy and ratio-equivalence invariants)

## Results versus comparison

| Evaluation | Eligible (`n`) | Caller faster -> partner faster | Caller slower/eq -> partner faster | `Delta` | Within-`(REC, Partner)` perm (2,000) |
| --- | ---: | ---: | ---: | ---: | --- |
| Primary (7 dev dates, all tags) | 1,431 | **373/722** (51.7%) | **371/709** (52.3%) | **-0.0067** | null `+0.0001 ± 0.0257`, `p = 0.8216` |
| Deduplicated (1 tag per date) | 1,258 | **333/638** (52.2%) | **326/620** (52.6%) | **-0.0039** | null `+0.0065 ± 0.0272`, `p = 0.7281` |
| Non-unseen check (6 later dates, [F04](dive-state.md)) | 385 | **101/190** (53.2%) | **89/195** (45.6%) | **+0.0752** | null `+0.0046 ± 0.0485`, `p = 0.1584` |

## Reproduce

```sh
python3 -I experiments/tempo_convergence.py --dominica "$D/S01/sperm-whale-dialogues.csv"
python3 experiments/tempo_convergence.py --dominica "$D/S01/sperm-whale-dialogues.csv" --z3
```

[Failed theories](README.md) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)
