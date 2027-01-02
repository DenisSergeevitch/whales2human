# No weighting of four tag groups makes click pace help at both first-buzz lead times

T-5964 · [#5964](https://github.com/DenisSergeevitch/whales2human/pull/5964) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e4425d75df2dfdfbbab79894ba24db3b0a22155b/experiments/buzz-site-mixture/plan.md) · [Analysis](../../experiments/buzz-site-mixture/analysis.py) · [Output](../../experiments/buzz-site-mixture/result.txt) · Related [#3267](https://github.com/DenisSergeevitch/whales2human/pull/3267), [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)

Can Norwegian overrepresentation explain both losses in [the first-buzz test](../../experiments/first-buzz/plan.md)? Even letting the evaluation mix favour whichever groups did best, **one of the two lead times still loses**.

The comparison adds the wearer’s median usual-click gap over the previous 30 seconds to a depth and movement model. The score is reduction in log loss for the first feeding buzz. The two overlapping windows are (10, 70] and (30, 90] seconds from each decision. Point counts are 30,832 and 29,483. Multiple points can describe one buzz.

| Group in the frozen-fit output | Earlier window | Later window |
| --- | ---: | ---: |
| Azores, listed | −0.02694 | −0.02216 |
| Dominica, listed | −0.00409 | +0.00326 |
| Norway, listed | −0.00423 | −0.00655 |
| Norway, sonar category | +0.00001 | −0.00096 |

All four groups weighted equally give −0.00881 and −0.00660 nats per point. The most favourable common mix gives 97/832 to Dominica and 735/832 to Norway’s sonar category. Both gains are then −0.000468005. Here is an upper bound anyone can check. Weight the earlier window by 211/416 and the later by 205/416. For every row this weighted score is at most −0.000468005 up to rounding. The worse window of any mixture cannot exceed its weighted average. Dropping Dominica worsens the bound to −0.00096. Dropping the sonar group worsens it to −0.00409.

This checks a change in group weights with the original fits fixed. The two windows use different eligible grids. Later tags of 2016–2021 are reused, including three Norwegian dates spanning the two list categories. The known sw19_243a duplication and sparse lists are inherited. The calculation says nothing about an improved detector or a different within-group composition.

## Replay and scope

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. cue-rate supplement and field and annotation teams) via @aklto’s #3267 frozen-fit site and tag-list gains. Optimize the weakest gain over two lead times. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/buzz-site-mixture/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/buzz-site-mixture/analysis.py
```

Compare with [the complete output](../../experiments/buzz-site-mixture/result.txt). A weighted combination of lead scores gives the same upper bound as the best site mixture. Favorable rounding still leaves a 0.000463 loss. These are aggregate printed gains on overlapping grids. List gaps, shared marks and the sonar-tag classification remain unresolved.

**Next test.** Test a fixed pace predictor on new tagged hunts with consistent onset annotations and known exposure history.
