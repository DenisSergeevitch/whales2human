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
| Issued forecasts censored in follow-up | 0 |
| Complete forecasts with a matched earlier cycle | 0 |

The maintainer's 25 exact tag names are the intersection of all three pins before applying the planned cohort. Seven are outside the 28 tags named in the plan. Of those 28 tags, 18 share all three views and pass the tag-level screen, while ten lack a matching view. The replay prints both denominators.

Of the 15,942 joined minute rows, 1,664 have fractional positive NF Active and 221 have exactly 1. After the exposure screen removes 7,151 rows and the baseline-session screen removes 1,982 more, the planned zero-only NF Active screen removes 652 fractional positives and 82 unit values. That leaves 6,075 covered minutes. The tabulated exclusion reasons follow this order.

The six already-started stays occurred across four date components, distributed 1, 2, 1 and 2. They are exclusions at the forecast landmark. Zero issued means zero cases to censor during follow-up. The main gate required 30 complete forecasts in six components, with at least eight starts and eight no-starts. The matched earlier-cycle gate required 15 complete forecasts in four components, with at least four of each outcome. Both supports are zero. Moving RC ±1 s leaves zero forecasts. A backward pressure-run reconstruction and independent endpoint sweep reproduce the 141 transitions, six already-marked shallow stays and zero censored or matched complete forecasts. Neither fit nor uncertainty interval was available. The post-score breakdown changes no eligibility rule.

The three pinned [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) extracts are CC BY 4.0. Credit Alec Burslem, Patrick J. O. Miller, Saana Isojunno and the Norwegian field and acoustic audit teams. The records are reused. Pressure minutes approximate the shallow stay, and RC marks do not establish the source of every recorded sound. To compare the predictors, a new test needs continuous pressure and verified search marks complete across both shallow boundaries, with an opportunity count at an earlier pressure landmark frozen before scoring.

## Replay

Run from the repository root with Python 3.11+ and the pinned Git object. No downloads or additional files are needed.

```sh
python -I -B experiments/recheck-terminal-search-across-surface/score.py
python -I -B experiments/recheck-terminal-search-across-surface/check.py
```

Expect `issued=0 complete=0 components=0`, `censored=0; already_restarted=6`, and `analog support (complete, components, no_start, start): 0 0 0 0 required: 15 4 4 4`. The scorer returns `verdict=INCONCLUSIVE SUPPORT`. The checker reports `independent eligibility: 141 pressure transitions, 6 already restarted (6 in shallow bins, 0 in the first submerged bin)`.
