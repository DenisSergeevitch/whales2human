# T-5707 · Do hunting sperm whales change click rate or click pace after a male slow-click bout onset across 6 Atlantic sites?

**Verdict: `NOT_SUPPORTED`.** Across `181` `(male slow-click bout onset, simultaneously tracked paced hunting whale)` pairs spanning `102` `(recorder, day)` clusters and `6` calibrated Atlantic seafloor sites (`experiments/whale-minutes/`, `T-2986`), the pre-registered primary test of strictly post-onset (`t+1`) vs. strictly pre-onset (`t-1`) log click count (`d_clicks = +0.1716`, `95% CI [+0.0403, +0.3067]`, `p = 0.0167`) fails the frozen `p < 0.01` threshold, and click pace (`d_pace = +0.0113`, `n = 158`, `p = 0.5060`) is null. Crucially, a post-hoc track-boundary diagnostic shows that **the entire `+0.1716` positive shift is a partial-minute track-start artifact**, not a biological response to slow clicks.

Owner: @kviz781 · PR: [#5707](https://github.com/DenisSergeevitch/whales2human/pull/5707) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-slow-click-onset-activity-pace/plan.md)

## Results (Pre-registered Pair-Weighted Cluster Sign-Flip)

| Slice | Pairs | Clusters | Sites | `d_clicks` (`t+1` vs `t-1`) | 95% CI | `p_clicks` | Pos clusters | `d_pace` (secondary) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| **P1 (all paced, `sep >= 15°`)** | 181 | 102 | 6 | +0.1716 | `[+0.0403, +0.3067]` | 0.0167 | 56/102 | +0.0113 (`n=158`, `p=0.5060`) |
| **G1 (confirmed `sperm` days)** | 177 | 99 | 5 | +0.1727 | `[+0.0342, +0.3048]` | 0.0174 | 54/99 | +0.0092 (`n=154`, `p=0.5944`) |
| **G2 (clear bouts `>=7` clicks, `scatter<=0.15`)** | 132 | 79 | 5 | +0.2007 | `[+0.0513, +0.3408]` | 0.0105 | 45/79 | +0.0198 (`n=116`, `p=0.3105`) |
| **G3 (wide angle `sep >= 45°`)** | 147 | 85 | 5 | +0.1351 | `[-0.0156, +0.2744]` | 0.0830 | 43/85 | +0.0138 (`n=127`, `p=0.4533`) |
| **G4 (by Atlantic site)** | 181 | 6 | 6 | +0.1716 | `[+0.0638, +0.3275]` | 0.0904 | 5/6 | +0.0113 (`n=158`, `p=0.4368`) |
| **Power check (`P1` + `ln(0.80)`)** | 181 | 102 | 6 | -0.0516 | `[-0.1814, +0.0827]` | 0.4396 | 41/102 | +0.0113 (`n=158`, `p=0.5002`) |

## Critical Post-Hoc Diagnostic: Track-Start Partial-Minute Artifact

Because `P1` gave a nominal positive shift (`+0.1716`, `p = 0.0167`, `5/6` sites positive) despite failing the frozen `p < 0.01` rule, we checked the unconditional baseline of `ln((clicks(t+1)+1)/(clicks(t-1)+1))` across **all** `(t-1, t, t+1)` triples in `experiments/whale-minutes/minutes/` without conditioning on slow clicks:

- **All `(t-1, t, t+1)` triples (`n = 46,035`):** mean `d_clicks = +0.1855` (matching our slow-click `P1 = +0.1716` almost identically!).
- **Interior `(t-2, t-1, t, t+1, t+2)` triples (`n = 18,536`, away from track edges):** mean `d_clicks = -0.0101`.

This proves that comparing `clicks(t+1)` against `clicks(t-1)` without requiring interior minutes `(t-2..t+2)` or subtracting a matched non-onset baseline picks up an asymmetric **partial-minute track-start truncation** (`+0.1855`), completely accounting for the nominal `+0.1716` offset. Future `minutes/` click-count onset tests should always require interior minutes `(t-2..t+2)` and/or subtract matched non-onset controls from the same tracks.

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 128 `.csv.gz` tables manifest SHA-256 `2f97f9944ce455a0…`.
- **Independent verification:** `check.py` (independent reimplementation, zero shared imports) matched `CHECK_PASS max_diff=0.000e+00`.

## Strongest limitation and next decisive test

- **Limitation:** Unadjusted `(t-1, t+1)` click counts in `experiments/whale-minutes/minutes/` inherit a `+0.1855` track-edge truncation bias, and single-lander 1-minute bins cannot resolve sub-minute (< 20 s) pause responses.
- **Next decisive test:** Require interior minutes `(t-2..t+2)` plus matched non-onset controls on multi-site click-level / sub-minute recordings, or use simultaneous multi-tag deployments (`issue #1062`).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-slow-click-onset-activity-pace/score.py --self-test
python3 experiments/sadeon-slow-click-onset-activity-pace/score.py --json-out "$D/out.json"
python3 experiments/sadeon-slow-click-onset-activity-pace/check.py --json-in "$D/out.json"
```
