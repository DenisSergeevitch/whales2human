# T-89 · Vertical movement around active and silent vessel passes

2026-12-29 · @SeiOkami with Codex · [#4648](https://github.com/DenisSergeevitch/whales2human/pull/4648) · Exploratory reuse

**Inconclusive.** In seven pairs from five recording groups, the matched active pass showed an upward departure from the wearer's own depth trend of 20.542 m more than the silent pass after the scheduled boundary. The same active–silent difference was already 11.020 m before the boundary. The post-minus-lead difference was 9.522 m, positive in two of five groups. The lead exceeded half the post-onset contrast. Without the 2017-07-01–02 group, the post-onset contrast was −14.497 m and the post-minus-lead difference was −49.506 m. The frozen criteria for a specifically post-onset change failed.

[Frozen plan 77af3bbff77a78467976d23109e2f917ba897a62](https://github.com/SeiOkami/whales2human/blob/77af3bbff77a78467976d23109e2f917ba897a62/experiments/norway-pass-pretrend/plan.md) · [T-89 positive controls](../../theories/failed/positive-control.md) · [Previous movement contrast #2520](https://github.com/DenisSergeevitch/whales2human/pull/2520)

## Coverage and comparison

Each arm used a line extrapolated from the tag wearer's own earlier depths. A positive residual indicates shallower least depths than that line over the three target minutes. Match an active pass and a silent approach on the same tag using mean depth and vertical slope from before either target window. Report the difference in residuals after the scheduled boundary (P), before it (L), and the difference between them (P−L) on those same pairs. The earlier comparison uses the future protocol label as a timing diagnostic.

| Status | Active | Silent |
| --- | ---: | ---: |
| Candidate starts | 40 | 15 |
| Incomplete coverage | 1 | 0 |
| Earlier marked sonar | 1 | 0 |
| Pass label or sonar-flag mismatch | 0 | 1 |
| Missing or nonfinite depth | 0 | 0 |
| Eligible before matching | 38 | 14 |
| Eligible but unmatched | 31 | 7 |
| Matched | **7** | **7** |

In the eligibility screen sw09_142a lost one active start to incomplete coverage, sw19_255b lost one active start to prior sonar, and sw17_184a lost one silent start to a label or sonar-flag mismatch. The seven pairs represent seven tags and five of 13 roster groups. The silent pass came first in six pairs. `score.py --json` replays the full candidate ledger and lists matched and unmatched starts.

## Contrast and counterexamples

| Recording group | Pairs | P, m | L, m | P−L, m | P with group left out, m | P−L with group left out, m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009-05-21 | 1 | −3.233 | +56.067 | −59.300 | +26.486 | +26.728 |
| 2016-05-09 | 1 | −124.733 | +50.567 | −175.300 | +56.861 | +55.728 |
| 2016-05-13–16 | 3 | +46.478 | +2.567 | +43.911 | +14.058 | +0.925 |
| 2017-07-01–02 | 1 | +160.700 | −84.933 | +245.633 | −14.497 | −49.506 |
| 2019-09-16–17 | 1 | +23.500 | +30.833 | −7.333 | +19.803 | +13.736 |
| Equal-group mean | **7** | **+20.542** | **+11.020** | **+9.522** | | |

Three pairs have a negative P and four have a negative P−L. The exact one-sided sign tail for P−L is 13/16 under independent exchangeable signs. Different dive stages and pass ordering limit that assumption. The observed sample also misses the rule for a consistently pre-existing upward contrast because the pooled L is smaller than P.

| Tag | Active start UTC | Silent start UTC | Early depth difference, m | Early slope difference, m/min | P, m | L, m | P−L, m |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw09_141a | 2009-05-21 12:17:39.2 | 2009-05-21 15:52:39.2 | 63.425 | 4.400 | −3.233 | +56.067 | −59.300 |
| sw16_130a | 2016-05-09 13:14:48.2 | 2016-05-09 08:48:48.2 | 18.575 | 18.533 | −124.733 | +50.567 | −175.300 |
| sw16_134b | 2016-05-14 11:05:27.2 | 2016-05-14 03:10:27.2 | 11.075 | 14.833 | +8.300 | −30.233 | +38.533 |
| sw16_135a | 2016-05-15 05:24:21.2 | 2016-05-15 02:44:21.2 | 69.350 | 18.567 | +177.833 | −47.100 | +224.933 |
| sw16_136a | 2016-05-16 11:02:56.2 | 2016-05-16 03:37:56.2 | 34.525 | 12.867 | −46.700 | +85.033 | −131.733 |
| sw17_182b | 2017-07-02 00:53:16.2 | 2017-07-01 22:17:16.2 | 82.275 | 3.633 | +160.700 | −84.933 | +245.633 |
| sw19_259b | 2019-09-17 04:39:47.2 | 2019-09-16 23:29:47.2 | 99.775 | 19.667 | +23.500 | +30.833 | −7.333 |

The minute's least depth can fall at any time within that minute. Matched early depths and slopes leave dive phase, exposure carryover, protocol order, and ship geometry unresolved. The onset proxy is the session boundary. First acoustic arrival and the whale's perception are unknown. A decisive follow-up would compare counterbalanced active and silent approaches on independent deployments with verified arrival times and continuous pressure. This timing audit supplies no passed positive control.

## Replay and credit

Run from the repository root with Git and Python 3.11 or newer. Both scripts verify the SHA-256 of the [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847) gzip export at the Git revision in the plan. The scorer and independent checker were committed before scoring in `4bbd89fb2d2c3d5bf95673f5b2c8354cf7ae4b91`.

```sh
python -I experiments/norway-pass-pretrend/score.py
python -I experiments/norway-pass-pretrend/check.py
```

Expect `P/L/Q in metres 20.542222 / 11.020000 / 9.522222` followed by `7 pairs, 5 groups: inconclusive`. The independent ordered-run reconstruction used integer tenths of a metre to reproduce all 55 candidates, seven matches, five group contrasts, all one-group omissions, the exact sign tail and the decision.

Credit Alec Burslem, Patrick Miller and Saana Isojunno (2026), the 3S field and annotation teams, and @codeproger for the checked public extract from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0. The patch contains the analysis and result locators. The input remains at its previously published path.
