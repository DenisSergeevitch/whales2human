# The posture restriction fails all 16 series omissions

The [independent replay](proof-plan.md) reconstructs the fixed tracks from all 226 paired marks. The constant world-axis control passes all 70 positive marks with worst discrepancy 1.481523 m. Neither pitch convention reaches the 1.605 m allowance for all marks under any shared rotation.

| Vertical sign | Minimum worst error (m) | Maximum inside | Minimum worst error after one omission (m) | Maximum inside after one omission |
|---|---:|---:|---:|---:|
| − | 4.181743 | 39/70 | 3.933149–4.181743 | 34–39 |
| + | 3.695334 | 40/70 | 3.577341–3.695334 | 35–40 |

Each deletion leaves 65–67 marks. Each column optimizes its own rotation over 3600 values. This rules out the tested posture proxy for one fixed construction on one reused day. Other tracks and the actual emission axis remain open.

Run `python -IB experiments/body-axis/proof.py INPUT_DIR` with the [four pinned inputs](../attached-source/plan.md) from DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture). [The script](proof.py) uses the [original audit](../attached-source/audit.py) for exact matching and Decimal spline evaluation. It then uses double precision for the angular sweep via squared distances. Omission zero denotes all marks.
