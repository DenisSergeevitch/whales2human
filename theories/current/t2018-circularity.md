# Labels from randomly picked codas also pass T-2018's test

**Labels made from randomly picked codas passed T-2018's own test on S02 in 20 of 20 runs, whether codas were grouped by relative gaps (planned), raw gaps or log gaps (both added after scoring).** So a pass alone cannot separate whale-specific forms from grouping codas by shape. [T-2018](coda-profile-transfer.md) by @SeiOkami ([#2018](https://github.com/DenisSergeevitch/whales2human/pull/2018)) already named this rival. Its numbers were reproduced exactly and stand. The rival stays open.

The test can fail. An arbitrary label made from the gaps (parity) failed it, and labels dealt at random failed it in 20 of 20 runs.

T-3502 · [#3502](https://github.com/DenisSergeevitch/whales2human/pull/3502) · Owner @lebedevilya, with an AI agent · 2026-12-26 · exploratory reuse of S02 · [plan](../../experiments/t2018-circularity/plan.md), committed in `91ff53def` before any fake label was scored · [scorer](../../experiments/t2018-circularity/score.py) · [results by run](../../experiments/t2018-circularity/results.json) · [recount](../../experiments/t2018-circularity/check.py) · [replay](../../experiments/README.md#circularity-controls-for-t-2018)

## Why ask

T-2018 forecasts the slope of log gap over gap position in a cell (date × place × clan × form × click count) from cells of other clans and other years. Donors of the same catalogue form did better than click count alone or zero. But the catalogue forms were made from the gaps ([notes in T-3262](../../experiments/hear-transfer/README.md)), and the slope is computed from the same gaps. We ran the same test, with the same cell rule, donor rule, averaging and pass rule, on labels made without the catalogue forms.

[#3182](https://github.com/DenisSergeevitch/whales2human/pull/3182), already in review, tests S782M and S01 under its own frozen plan, with its own donor and pass rules, and added controls like these after scoring. This page runs T-2018's unmodified scoring function and pass rule on T-2018's own table.

## Result

MAE is the equal-date mean absolute error of the slope. "Below count" is how far the error lies below each arm's own click-count baseline. For arms of 20 runs the table gives means, with the lowest and highest percentages in brackets. All values by run are in [results.json](../../experiments/t2018-circularity/results.json). Arms G and H were **added after scoring**, at a reviewer's request. They use the seeds and draws of B and differ only in how distance is measured.

| Arm | Passes | MAE label / count / zero | Below count | Below zero | Scored cells of all cells |
| --- | ---: | --- | ---: | ---: | ---: |
| A. Catalogue forms | 1/1 | 0.109747 / 0.205440 / 0.198527 | 46.6% | 44.7% | 3,304 of 3,706 |
| B. Nearest random centroid, real codas, gaps divided by their sum | **20/20** | 0.055333 / 0.200709 / 0.192108 | 72.4% (70.1 to 75.6) | 71.2% (69.1 to 74.7) | 4,400 of 4,538 |
| G. As B, raw gaps (added after scoring) | 20/20 | 0.122692 / 0.210918 / 0.195765 | 41.8% (38.4 to 44.9) | 37.3% (33.1 to 41.4) | 4,031 of 4,184 |
| H. As B, log gaps (added after scoring) | 20/20 | 0.115354 / 0.210089 / 0.195475 | 45.1% (42.0 to 48.7) | 41.0% (37.5 to 44.9) | 4,010 of 4,178 |
| C. As B, gaps of each coda in random order | 20/20 | 0.065665 / 0.144896 / 0.143892 | 54.6% (50.8 to 58.7) | 54.3% (50.7 to 58.5) | 5,900 of 5,937 |
| D. As B, each gap from a random coda of that click count | 20/20 | 0.071978 / 0.217022 / 0.239629 | 66.8% (64.2 to 70.6) | 69.9% (66.8 to 73.7) | 7,500 of 7,505 |
| E. Parity of floor(10000 × first gap / sum of gaps) | 0/1 | 0.185097 / 0.185677 / 0.179029 | 0.3% | −3.4% | 2,276 of 2,276 |
| F. Catalogue forms dealt at random within click count | 0/20 | 0.215818 / 0.214221 / 0.196743 | −0.7% (−1.3 to 0.1) | −9.7% (−10.7 to −9.0) | 7,114 of 7,127 |

Every arm covers 195 dates, 21 years and 7 clans. Arms B, C, D, G and H use as many labels per click count as the catalogue has. E and F first fail on the 5% bar against click count and also lose to zero.

## What it means

- **By the frozen rule, a pass does not decide.** Arm B needed 10 of 20 passes for this reading and had 20. The slope depends only on the relative gaps, and B groups codas by their relative gaps. Codas with one label then have similar slopes in any clan and year. G and H, which also group by tempo, pass 20/20 as well.
- **A pass does not need real codas.** In D the gaps of a coda come from different codas. Each gap keeps its position, so D keeps the typical pattern of a click count. C breaks that pattern in most codas and passes too.
- **Not every label made from the gaps passes.** Parity comes from the gaps but does not group by shape. The maintainer proposed it in the [review of #3182](https://github.com/DenisSergeevitch/whales2human/pull/3182#pullrequestreview-6514854843), where it failed on S01. It fails here too.
- **The size of the gain settles nothing in either direction.** By the plan's size rule the catalogue forms, at 46.6%, are clearly below B. But they are clearly above G and similar to H. The order depends on how distance is measured, and the plan did not name that choice as one that matters. The catalogue forms also depend on tempo ([T-3262](../../experiments/hear-transfer/README.md)), which B ignores.

## Limits

- Labels define the cells, so the arms score different targets. The catalogue forms abstain on 11% of their cells, B on 3%, G and H on 4%. The reductions are not a paired comparison.
- Arm C keeps each coda's set of gaps, so it still holds whether a coda was even or uneven. By chance it also leaves some codas as they were: 2,628 of 22,068 in the first run (12%), among them 1,686 of the 3,215 with three clicks, and 2,510 to 2,628 over the 20 runs. In D at most one coda per run is unchanged.
- One familiar file, and results of this kind were already known on two other tables (#3182). This is a control on a method, not new evidence about whales.
- E is one label with two values per click count, against 6 to 15 in the catalogue. It shows that failing is possible, not how often labels made from gaps fail.
- The recount was written by the same agent. It shares no code with the scorer and gives the same values in all 122 runs. No person has checked it.
- T-2018's page prints 46.5% below count. Its own MAEs give 46.58%, so this page prints 46.6%.

## Next test

T-2018's own next test is still the right one: new recordings with form labels fixed without the scored gaps, and callers known. A transfer test that must use labels made from the gaps should report a random-centroid arm beside its result.

Data: Hersh et al. [S02](../../SOURCES.md#s02-pacific-codas), Pacific v2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. No source rows are included.
