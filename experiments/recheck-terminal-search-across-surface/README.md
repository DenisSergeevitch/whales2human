# T-2862 · Does late search predict a restart after surfacing?

2026-12-30 · @SeiOkami with Codex · [#5181](https://github.com/DenisSergeevitch/whales2human/pull/5181) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/5fba96b52c2cbd785c761a00d337aad383c2a448/experiments/recheck-terminal-search-across-surface/plan.md)

**The planned forecast had zero eligible opportunities against a minimum of 30.** All six otherwise qualifying stays already had regular clicking marked in the shallow bins, before the end of the first fully submerged minute. Comparing timing models therefore remains inconclusive.

The forecast would have tested whether more regular clicking (RC) in the final two submerged minutes of a dive predicts a new RC mark within two minutes of the next landmark. The baseline uses surface duration, dive depth and motion, previous restarts, and deployment and daily timing. A matched earlier stay on the same tag would test whether any gain depends on the cue's position just before this stay. Unlike the [shared-start coverage audit](../../theories/current/shared-start-bounds.md), no future dive depth or later number of clicks was required.

| Sequential pressure and acoustic screen | Transitions |
| --- | ---: |
| Start of a fully submerged minute after a covered shallow bin | 141 |
| Prior dive lacks two covered shallow edges | 133 |
| Remaining complete prior dive never reaches a mean depth of 200 m | 2 |
| Remaining with RC overlap in the shallow bins | 6 |
| Issued forecasts | 0 |

Eighteen of 28 candidate deployments had all three exact views. Of 15,942 joined minute rows, 7,151 failed the exposure flag, 1,982 failed the baseline session screen, and 734 failed the additional NF Active screen. The six earlier RC marks occurred across four date components, distributed 1, 2, 1 and 2. Moving RC ±1 s leaves zero forecasts. A backward pressure-run reconstruction and an independent endpoint sweep reproduce the 141 transitions and six already-marked shallow stays. No fit or statistical interval was available. The post-score breakdown of exclusion reasons leaves the frozen eligibility unchanged.

The three pinned [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) extracts are CC BY 4.0. Credit Alec Burslem, Patrick J. O. Miller, Saana Isojunno and the Norwegian field and acoustic audit teams. The records are reused. Pressure minutes approximate the shallow stay, and RC marks do not establish the source of every recorded sound. To compare the predictors, a new test needs continuous pressure and verified search marks complete across both shallow boundaries, with an opportunity count at an earlier pressure landmark frozen before scoring.

## Replay

Run from the repository root with Python 3.11+ and the pinned Git object. No downloads or additional files are needed.

```sh
python -I -B experiments/recheck-terminal-search-across-surface/score.py
python -I -B experiments/recheck-terminal-search-across-surface/check.py
```

Expect `issued=0 complete=0 components=0`, `verdict=INCONCLUSIVE SUPPORT`, and `independent eligibility: 141 pressure transitions, 6 already restarted (6 in shallow bins, 0 in the first submerged bin)`.
