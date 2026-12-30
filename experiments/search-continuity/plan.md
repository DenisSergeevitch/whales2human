# T-2472 · Does continuous regular clicking predict the next marked mode?

2026-12-29 · @SeiOkami with Codex · exploratory reuse

At a tag-minute boundary, does the longest regular-click span in the completed minute help forecast the wearer's next annotated BUZZ, RC, or neither start within one minute? A sustained search or approach phase can leave predictive information in how search time is arranged. The competing account needs only total search time, bout count, recency, buzz history and depth. [T-2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) used acceleration between clicks within one S299R train. [#3056](https://github.com/DenisSergeevitch/whales2human/pull/3056) found little warning time after S299R train completion. Here there is no listener and no supposed click rate within an interval.

## Inputs and groups

Use Burslem, Miller and Isojunno's S2648R OSF g698z v1, CC BY 4.0, credited to the 3S field and audit teams. From Git revision `4e9ffafd35d65e3a3d4099c6acf13de3d583d1b1`, use the [#3107 extracts](../dc-blackfish-audit/extract/README.md) and verify SHA-256:

- `s2648r_audit_rc_buzz.csv.gz`: `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`
- `s2648r_mtabs_c2b.csv.gz`: `e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77`

Reuse [#3649](https://github.com/DenisSergeevitch/whales2human/pull/3649) groups: sw05_199a/b/c, sw17_182a/b, sw17_186a/b, sw19_241a/b, sw19_244a/245a, sw19_255b/c and sw19_259a/b. Each specified encounter stays together across midnight. Join exact tag names on native elapsed time. No merged tags, fitted offsets or inferred attachment clocks. Report missing tags. Use all sessions because baseline can contain sonar. Prior published results and input metadata were reviewed.

## Issues and outcomes

Round elapsed starts and durations independently to nearest milliseconds, ties to even. Discard invalid starts and nonpositive or nonfinite durations. Collapse exact same-tag, start, duration and label copies. Union touching or overlapping intervals within each label. Half-open units throughout. Take each unique minute start t with single rows at t−120 and t−60, each with finite nonnegative depth, latest at least 200 m. Skip duplicate minute keys. In [t−60,t), clip prior intervals at both edges, including marks already running, and require at least two disjoint RC spans. Features use only the history available before t. A retrospective coverage check censors t unless a single minute row exists at t. The outcome is the earliest union onset in [t,t+60), with ties between labels unresolved. Neither is absence of an onset in these lists.

## Comparison and decision

Leave one whole encounter out. Fit no transformations. The baseline uses Manhattan distance on these features divided respectively by 100 m, 25 m, 60 s, 4, 15 s and 2: latest depth, latest minus earlier depth, total RC time, RC span count, time since latest clipped RC endpoint, and BUZZ union starts in the history minute. Add longest clipped RC span divided by 20 s. The stale control adds the longest span from [t−120,t−60), zero if absent, on the same scale. Use 50 nearest resolved training rows, breaking ties by tag then start. Abstain if fewer. Each class probability is (class count + 1)/53.

Report exclusions and classes by encounter, summed three-class Brier loss averaged by row within encounter then equally by encounter, and per-encounter differences. Require five scored groups with at least 30 rows each. With support, require gain ≥0.005 over baseline, gain over stale, positive baseline gain in at least five groups and after each single-group deletion. Refit after excluding issues whose first onset is within 1 s of the other label's interval end; require positive gain over baseline with the same support. Otherwise the rule is unsupported or unresolved by coverage. Observe annotation only. Replay with `python -I experiments/search-continuity/score.py` and `python -I experiments/search-continuity/check.py`. Independently reconstruct intervals, classes, neighbors and losses.
