# T-5711 · Do hunting sperm whales change click activity after a male slow-click onset on strictly interior (t-2..t+2) minutes?

**Verdict: `NOT_SUPPORTED`.** Requiring strictly interior listener minutes `(t-2, t-1, t, t+1, t+2)` and subtracting each recorder's matched non-onset interior baseline `b_rec` completely removes the track-start truncation artifact identified in `T-5707` (`+0.1716` → raw interior **`+0.0121`**, `p = 0.8883`). Across `67` interior slow-click onset pairs (`47` clusters, `4` Atlantic sites), baseline-adjusted log click-activity shift is **`+0.0437`** (`95% CI [-0.1259, +0.2080]`, `p = 0.6087`), showing no detectable post-onset click-activity change.

Owner: @kviz781 · PR: [#5711](https://github.com/DenisSergeevitch/whales2human/pull/5711) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-slow-click-interior-activity/plan.md)

## Results (Pair-Weighted Cluster Sign-Flip, Interior Minutes `t-2..t+2`)

| Slice | Pairs | Clusters | Sites | `d_adj` (baseline-adjusted) | 95% CI | `p_adj` | Pos clusters | `d_raw` (unadjusted interior) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| **P1 (all interior, `sep >= 15°`)** | 67 | 47 | 4 | +0.0437 | `[-0.1259, +0.2080]` | 0.6087 | 29/47 | +0.0121 (`p=0.8883`) |
| **G1 (confirmed `sperm` days)** | 66 | 46 | 3 | +0.0430 | `[-0.1309, +0.2028]` | 0.6274 | 28/46 | +0.0112 (`p=0.8975`) |
| **G2 (clear bouts `>=7` clicks, `scatter<=0.15`)** | 45 | 33 | 3 | +0.1452 | `[+0.0021, +0.2908]` | 0.0642 | 22/33 | +0.1145 (`p=0.1318`) |
| **G3 (wide angle `sep >= 45°`)** | 46 | 33 | 3 | +0.0548 | `[-0.1281, +0.2490]` | 0.5708 | 19/33 | +0.0242 (`p=0.8092`) |
| **G4 (by Atlantic site)** | 67 | 4 | 4 | +0.0437 | `[+0.0115, +0.2522]` | 0.1270 | 4/4 | +0.0121 (`p=0.6305`) |
| **Power check (`P1` + `ln(0.80)`)** | 67 | 47 | 4 | -0.1795 | `[-0.3455, -0.0218]` | 0.0293 | 17/47 | -0.2110 (`p=0.0120`) |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 128 `.csv.gz` tables manifest SHA-256 `2f97f9944ce455a0…`.
- **Independent verification:** `check.py` (independent reimplementation, zero shared imports) matched `CHECK_PASS max_diff=0.000e+00`.

## Strongest limitation and next decisive test

- **Limitation:** Requiring five consecutive tracked minutes (`t-2..t+2`) reduces sample size to `67` pairs (`47` clusters) and only tests whales that keep clicking continuously through the bout onset (a `-20%` planted drop reaches `p = 0.0293` at this `n`).
- **Next decisive test:** Click-level or biologging multi-tag recordings near slow-clicking males (`issue #1062`), where both brief sub-minute pauses and silent listeners are directly observed.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-slow-click-interior-activity/score.py --self-test
python3 experiments/sadeon-slow-click-interior-activity/score.py --json-out "$D/out.json"
python3 experiments/sadeon-slow-click-interior-activity/check.py --json-in "$D/out.json"
```
