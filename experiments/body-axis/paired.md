# No paired attitude reference in the audited files

Zero deployments meet the [planned calibration requirements](paired-plan.md). The two documented Norwegian double deployments in [#1514](../../theories/current/two-tags-one-lag.md) offer timing and depth checks. The available Dominica files offer motion and magnetic axes. Neither supplies a confirmed pair of rotations on one wearer with independent orientation truth.

| Norway deployment | Minute table rows | Click rows |
|---|---:|---:|
| 248a | 612 | 31,985 |
| 248b | 1,466 | 261,046 |
| 250a | 1,154 | 205,778 |
| 250b | 1,155 | 0 |

For Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), pyreadr lists a 21-column minute table including depth and two fit objects without listed columns. No sampled attitude stream appears in the table. Marques and the tag teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists elapsed time, tag and depth. Zero rows indicates missing coverage. [#3758](https://github.com/DenisSergeevitch/whales2human/pull/3758) found the known 248 partner in 611/2291 early groups and 0/1615 late groups. Shared timing alone cannot establish relative orientation.

For Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2, 11 verified local copies cover 10 distinct tags from the [21-tag panel](../dip-lag/run.py). All ten have 10 Hz A, M, Aw, Mw, head, pitch and roll. Two date codes repeat. [#1514](../../theories/current/two-tags-one-lag.md) reports no documented public Dominica same-whale pair. [#1888](../../theories/current/dip-lag.md) checked within-tag dip stability. Its zero-lag win on 21/21 tags cannot establish anatomical alignment. Eleven panel files were outside this local inspection.

A minimal check needs two synchronized calibrated triads on one documented wearer, known mount transforms and independent attitude observations across nonparallel turns. Include a clock reference, slip annotations and held-out turns for angular error. Relative agreement alone leaves common mounting bias unresolved.

Run `python -IB experiments/body-axis/paired.py Supplementary_data.Rdata clall.txt S06_DIR [OTHER_MAT_DIR ...]` with Python 3.11, pyreadr and SciPy. [The audit](paired.py) verifies [Norwegian](../two-tags-one-whale/inputs.sha256) and [Dominica](../inputs.sha256) hashes before inspecting schemas.
