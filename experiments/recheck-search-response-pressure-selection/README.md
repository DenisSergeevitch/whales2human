# A later click screen dropped 760 known pressure responses and barely changed the model comparison

26 December 2026 · @SeiOkami with OpenAI Codex · T-472 follow-up · Exploratory audit on spent recordings

Screening the two future click lists retained 1,143 of 1,903 responses measured by continuous pressure. The screen raised the apparent advantage of using A's earlier search gaps by **0.056 percentage points** of the original history-only MSE, below the frozen +1 point criterion. The forecast with A still had higher error after the full screen. In a wider annotation audit, the B deletion screen removed 866 of 7,802 originally measurable targets. Moving A's marks within the same windows removed 749 to 759. [Frozen plan](plan.md) · [Original T-472](../../theories/failed/search-braking.md) · [#3033 grid](../recheck-next-rhythm-availability/plan.md)

## Fixed pressure responses

Each stage uses the original held-date predictions and the same continuous B pressure response per release. The first model includes earlier movement and B's search rhythm. The second adds A's change in search intervals. The original implementation samples A's cutoff depth at u and B's at t. Both models and both directions of the four spent Dominica dates were reconstructed from the source measurements.

| Cumulative screen | Retained | History MSE (m²) | History + A MSE (m²) | Change in relative advantage (pp) |
| --- | ---: | ---: | ---: | ---: |
| All known pressure responses | 1,903 | 35.546832 | 35.580636 | 0 |
| B has a usable original click list | 1,889 | 35.224696 | 35.260100 | −0.0045 |
| B also passes shared-click deletion | 1,469 | 30.431267 | 30.413554 | +0.1449 |
| A also has both usable lists | 1,143 | 30.861737 | 30.875780 | +0.0556 |

The cumulative changes above divide the shift in the MSE gap by the unscreened history-only MSE, with dates equally weighted. Deletion on B alone slightly reversed the comparison. The added A gate removed some windows where A's history helped, and the small advantage disappeared. In order, the three stages dropped 14, 420 and 326 known responses. Of those, adding A helped 8, 206 and 173 respectively. The rejected and retained prediction pairs are available via the private replay manifest. Applying the A gate first kept 1,504 responses after original B availability, with a −0.0802 point change before screened B was required.

| Date | All | Retained | Change (pp) |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 394 | 214 | +0.228 |
| 2015-03-02 | 418 | 239 | +0.061 |
| 2015-03-19 | 520 | 314 | −0.146 |
| 2015-03-31 | 571 | 376 | +0.136 |

The date rows use each date's unscreened history-only MSE as the denominator. Each omission recomputes the equally date-weighted MSEs and denominator over its three remaining dates. All dates met the minimum 20 retained and 20 rejected. Fixed-prediction date omissions ranged from +0.004 to +0.140 points. Restricting 078c to the portion before its clock break left 1,595 responses overall and 945 retained, and gave +0.143 points. No scored pressure intervals touched the catalogued depth faults or exceeded a documented attachment bound. These are sensitivity comparisons across recorded dates. They describe neither independent releases nor verified acoustic coverage.

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3940#issuecomment-8123300913) noted two post hoc comparisons. Both fixed forecasts scored about 13.2% lower MSE on the retained cohort (13.18% for history and 13.22% for history + A). The lower errors describe selection of responses with smaller prediction errors. Averaging the individually normalized date rows gives +0.070 points (four-date 95% t interval −0.183 to +0.323), and excluding 29 April 2014 from that average gives +0.017 points. On the pooled scale, divide each date's shift in the MSE gap by the full unscreened history-only MSE. These four values average to the pooled +0.056 points (95% t interval −0.205 to +0.316). Both intervals use the sample standard deviation across the four reused dates and are descriptive checks chosen after scoring.

The actual B deletion stage added +0.1494 points beyond the original B gate. Quarter-, half- and three-quarter-window rotations of the future A marks added +0.1349, −0.0547 and +0.0172 points. With the actual A gate fixed in every case, the changes attributable to applying the B mask were +0.1358 points for actual alignment and +0.1767, −0.0645 and +0.0154 for rotations. The full comparison therefore does not distinguish the actual phase from the strongest rotation.

By quartile of prior A mark count, B deletion removed 110/477, 98/473, 87/470 and 125/469 windows where B had a usable original list. The availability pattern was not monotone. Among B windows with at least 32 marks and 24 qualifying gaps, the extreme quartiles lost 46/319 and 56/316.

## Acoustic targets on the wider grid

| Reused group | Releases | Original B targets | B after deletion | Both pass |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 552 | 545 | 494 | 436 |
| 2015-03-02 | 690 | 680 | 595 | 518 |
| 2015-03-19 | 1,166 | 1,147 | 1,062 | 964 |
| 2015-03-31 / 04-01 | 1,626 | 1,605 | 1,491 | 1,392 |
| 2018-05-20 | 922 | 907 | 791 | 682 |
| 2019-08-29 | 2,508 | 2,407 | 2,048 | 1,672 |
| 2021-08-03 | 526 | 511 | 455 | 390 |
| **Total** | **7,990** | **7,802** | **6,936** | **6,054** |

The original missing targets comprised 164 with too few marks and 24 with too few qualifying gaps. Of the known targets, B deletion removed 866/7,802 (11.10%) against 759, 757 and 749 (9.60–9.73%) under the three rotations. The extra A gate then removed 882 of the 6,936. Holding the actual A gate fixed and rotating only the marks used by B lost 1,771, 1,763 and 1,749 of the known targets against 1,748 under actual alignment. The combined screen lost 22.40% overall and 18.78–24.77% omitting one group. Without the 2019 Norway context, it lost 1,013/5,395 (18.78%). Neither the rotation nor deleting matches establishes a physical detection failure.

The bottom and top quartiles of A's earlier mark count lost 227/1,946 and 233/1,941 known B targets under B deletion alone. These are the B support bands containing both quartiles, pooled descriptively across the reused groups.

| Original B marks | Original qualifying B gaps | Bottom quartile lost | Top quartile lost | Top minus bottom (pp) |
| --- | --- | ---: | ---: | ---: |
| 8–15 | 6–11 | 18/22 | 7/12 | −23.48 |
| 8–15 | 12–23 | 2/2 | 2/5 | −60.00 |
| 16–31 | 12–23 | 12/43 | 21/32 | +37.72 |
| 16–31 | 24+ | 26/66 | 19/50 | −1.39 |
| 32+ | 12–23 | 2/10 | 11/22 | +30.00 |
| 32+ | 24+ | 167/1,803 | 171/1,817 | +0.15 |

The largest support band showed very similar loss at both activity levels. Smaller bands span both directions. This wider audit measures reporting eligibility. It does not recover unlisted clicks or establish how another recorder or a whale would register an arrival.

## Sources and reproduction

Use the original S429C clall.txt from Tiago A. Marques and the contributing field and annotation teams, including the Dominica Sperm Whale Project, the Azores teams and Norwegian 3S. The supplement revision is f35af43 and input SHA-256 is `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Its license is undocumented. Use only locally. The eight S06 pressure inputs from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen use version 2, CC BY 4.0. T-429's paired clocks and T-1632's attachment estimates are reused. Both directions, simultaneous views, reannotations and overnight continuations stay in their original groups. All counts and errors from earlier work were available before the plan. This analysis ran locally after plan registration and before external publication. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) · [S06](../../SOURCES.md#s06-depth-and-posture) · [Exact input pins](../search-braking.sha256)

From the repository root in a full checkout, use Python 3.11 or later with NumPy and SciPy. Provide clall.txt and the eight development MAT files in the S06 subdirectory of the input directory. The commands use one CPU thread and write case locators only when given a private destination. In a sparse checkout use `--references` with an external directory containing the corresponding pinned files from `experiments/`.

```sh
python -I -X utf8 experiments/recheck-search-response-pressure-selection/score.py INPUT_DIR --cases PRIVATE_CASES.json
python -I -X utf8 experiments/recheck-search-response-pressure-selection/check.py INPUT_DIR --cases PRIVATE_CASES.json
```

The checker reconstructs T-472 releases with the original independent scalar method and fits with weighted least squares. It also rebuilds the wider grid and implements the deletion test with a separate monotone scan. It matched individual cases, both prediction errors, 11 sets of screen memberships and pressure date omissions to the planned tolerance. The planted copies made a known acoustic target fail at zero offset and pass after a half-window rotation. Replacing future acoustic marks at the first eligible pressure release on each date preserved the eligible rows and their history features. During replay the historical scorer's default Windows NumPy integer arrays overflowed when multiplied to nanoseconds. Explicit 64-bit integer arrays restore the documented arithmetic and reproduce the published opportunity counts and errors. The independent checker uses Python integer comparisons.

No listener forecast passed a new check. Verified arrivals, source assignment and continuous pressure on future paired records would allow the sound and movement accounts to be tested with coverage logged independently of the acoustic response screen.
