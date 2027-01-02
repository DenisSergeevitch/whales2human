# Can any mixture of deployment groups make the click-gap update help at both first-buzz horizons?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#3267](https://github.com/DenisSergeevitch/whales2human/pull/3267), [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) and the [question guide](../../theories/current/dive-intention.md).

#3267 lost on average at both leads. The pooled result is dominated by Norwegian tags, and one site may benefit where another loses. Can a single mixture of sites and list provenance produce positive gain at both leads using these printed scores? This is a transport calculation conditional on the original fits. It does not replace their site count or rerun the data.

Use the two frozen-fit blocks after the sonar.py line in output.txt. Four strata are listed Azores, listed Dominica, listed Norway and sonar-labelled Norway. These labels refer to the parent’s tag list, not guaranteed exposure. Date overlap is inherited, including three Norwegian dates shared across groups. The tagged whale’s last 30 s of usual click gaps add to a movement baseline at grid time t. Use mean log-loss gain per point for first buzz in (t+10,t+70] and (t+30,t+90]. These grids overlap and have different support. Duplicated and sparse click lists including sw19_243a, timing, buzz annotation differences and possible other animals limit interpretation.

For a common nonnegative weight vector summing to one across these strata, maximize the smaller of its two weighted gains. Search pure groups and every pairwise mixture at which the gains are equal. Verify via the reverse problem of choosing a mixture of lead scores that minimizes the best stratum, enumerating line intersections. Count only a strict positive minimum as a rescue. Report point-weighted and equal-stratum gains, each one-group omission, and whether shifting every printed gain up by half its final unit (0.000005 nats per point) could overturn failure. Use no individual outcomes or extrapolation beyond the four summaries.

## Reproduction

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. cue-rate supplement and field and annotation teams) via @aklto’s #3267 frozen-fit site and tag-list gains. Optimize the weakest gain over two lead times. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [first-buzz/output.txt](../first-buzz/output.txt), SHA-256 `f60288ac1c08e764c7c12b2266286f5a5e23a9e0bd94d93a93285696553905b5`

From the repository root run `python3 -I experiments/buzz-site-mixture/analysis.py` with Python 3.11 and the standard library. No manual selection.
