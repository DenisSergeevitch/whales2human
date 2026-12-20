# T-35 · Apparent floor yielding after overlap was a self-overlap artifact

**Verdict:** Failed (falsified by physical-possibility control). In the naive pre-registered test, overlapping another whale's coda appeared to increase the chance that the interrupter kept the floor (`194/714`, 27.2% vs `184/969`, 19.0%, `Delta = +0.0818`, `p = 0.0005`). However, a falsification check showed that this apparent effect was an artifact of **self-overlap impossibility**: a single whale cannot overlap its own coda, and when `B` did not overlap `A`, the next coda `C` overlapped `B` in 458 of 969 cases (forcing `Whale_C != Whale_B`). Conditioning on `gap_bc >= 0` (cases where `B` could physically speak next) **reversed** the effect (`194/663`, 29.3% vs `184/511`, 36.0%, `Delta = -0.0675`).

- **Owner:** [@Darknesslog](https://github.com/Darknesslog)
- **PR:** [#35](https://github.com/DenisSergeevitch/whales2human/pull/35)
- **Plan commit:** `3b11429` (frozen before viewing outcomes)
- **Source:** [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`)
- **Script:** [experiments/overlap_floor_yield.py](../../experiments/overlap_floor_yield.py)

## Naive pre-registered result (before falsification)

On the 7 development dates (`3,030` rows -> `1,683` eligible speaker-switch entries `A -> B` with a subsequent coda `C` within `10.0 s`):

| Evaluation | Eligible | Overlap (`gap_ab < 0`) floor kept | No overlap (`gap_ab >= 0`) floor kept | `Delta` | Within-`(REC, Whale_B)` perm (2,000) | LODO-CV Brier (`base -> +cue`) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Primary naive (7 dev dates, all tags) | 1,683 | **194/714** (27.2%) | **184/969** (19.0%) | **+0.0818** | null `-0.0220 ± 0.0168`, `p = 0.0005` | `0.17818 -> 0.17728` (`-0.00091`) |
| Deduplicated naive (1 tag/date) | 1,461 | **152/613** (24.8%) | **154/848** (18.2%) | **+0.0664** | null `-0.0251 ± 0.0182`, `p = 0.0005` | `0.16895 -> 0.16833` (`-0.00062`) |
| Non-unseen naive (6 later dates, [F04](dive-state.md)) | 443 | **55/154** (35.7%) | **42/289** (14.5%) | **+0.2118** | null `+0.0481 ± 0.0302`, `p = 0.0005` | `0.17666 -> 0.16839` (`-0.00827`) |

## Decisive falsification: self-overlap impossibility

In `S01`, a single whale cannot produce two overlapping codas (`gap_bc < 0` implies `Whale_C != Whale_B` with probability 1). Because paired overlaps occur in alternating bursts (`A` overlapped by `B`, then pause, rather than `B` immediately overlapped by `C`):

- After an **overlapping** entry (`gap_ab < 0`), `C` overlapped `B` in only **51/714 (7.1%)** of cases.
- After a **non-overlapping** entry (`gap_ab >= 0`), `C` overlapped `B` in **458/969 (47.3%)** of cases — mechanically forcing `floor_kept = 0` in nearly half the baseline denominator.
- Restricting to **`gap_bc >= 0`** (`n = 1,174`, where Whale B is physically able to speak next):
  - Overlap (`gap_ab < 0`): **194/663 (29.3%)**
  - No overlap (`gap_ab >= 0`): **184/511 (36.0%)**
  - **`Delta = -0.0675`** (complete reversal of the naive result).

## Reproduce

```sh
python3 -I experiments/overlap_floor_yield.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

An independent recount verified both the naive counts (`1,683` eligible; `194/714` vs `184/969`) and the conditioned `gap_bc >= 0` reversal (`194/663` vs `184/511`, `Delta = -0.0675`).

## What to preserve

Any turn-taking or floor-yielding test on overlapping whale exchanges must separate **next-coda identity** from **whether the next coda overlaps the current coda**, because a whale cannot overlap itself.

[Failed theories](README.md) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)
