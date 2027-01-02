# Did the search train continue on the other tag?

**Two apparent pauses had a matching middle beat on the other tag.** Only three of 37 double gaps had a unique flank link and comparable shifts. Two of those three had a rhythmic middle on B. The third had a B mark at the wrong spacing. None of the 24 shifted interiors passed the bridge rule. Two cases fall short of the three required for the planned inference. The two catalogue examples remain useful evidence against treating every double interval as a physical pause.

2026-12-26 · @SeiOkami with Codex · [#3241](https://github.com/DenisSergeevitch/whales2human/pull/3241) · [T-1889](../../theories/current/double-jolt.md) · [Frozen plan](plan.md) · [Implementation](implementation.md)

## Real double gaps

The post hoc review expands the reporting of the same score on the five previously used dates. The [frozen plan](plan.md), masks, link criteria and decision thresholds are unchanged. All 37 candidates passed the A coverage mask. The three linked gaps all had eight usable shifts.

| Spent date | Double gaps on A | B coverage missing | Covered, no flank link | Unique flank link | Linked, empty B middle | Linked, off-pace B mark | Linked, bridge | Displaced hits / usable shifts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 0/0 |
| 2015-03-02 | 12 | 0 | 12 | 0 | 0 | 0 | 0 | 0/0 |
| 2015-03-19 | 4 | 2 | 2 | 0 | 0 | 0 | 0 | 0/0 |
| 2015-03-31 | 8 | 1 | 6 | 1 | 0 | 0 | 1 | 0/8 |
| 2015-04-01 | 10 | 2 | 6 | 2 | 0 | 1 | 1 | 0/16 |
| Total | 37 | 6 | 28 | 3 | 0 | 1 | 2 | 0/24 |

There were zero ambiguous flank links and zero duplicate real candidates. Only a unique pair of flank blocks defines the B interval in which an empty middle could be counted. None of the three linked real intervals had an empty B middle.

The matched average contrast was +75 percentage points when each contributing date counted alike. Leaving out either gave +50 or +100 points. Pooling the two neighbouring dates gave +66.7 points in a single group. The shifts reuse the same three opportunities. They do not supply 24 independent tests. The minimum of three real bridges was unmet, as was the 20-opportunity threshold for retiring the prediction. The broader prediction remains unresolved. The preregistered gate for measuring motion stayed closed and no acceleration outcome was read.

## Calibration before and after selecting known centres

The starting population is directional nine-mark windows with regular flanks and a marked A centre that splits the interval into two beats. Each row accounts for all starting windows with mutually exclusive losses through centre selection. A known centre requires a unique link and a paced B middle aligned with the A centre under the median flank delay. The stricter full delay envelope is applied when scoring recovery.

| Spent date | Starting windows | A mask failed | B mask failed after A passed | No link with both masks passed | Ambiguous links | Unique link without a labelable centre | Known centres | Recovered after A-only deletion | Recovered after both deletions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 29,403 | 217 | 4,615 | 23,777 | 0 | 0 | 794 | 794 | 0 |
| 2015-03-02 | 23,479 | 173 | 4,197 | 18,430 | 4 | 0 | 675 | 675 | 0 |
| 2015-03-19 | 19,991 | 9 | 11,015 | 8,967 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 25,381 | 0 | 3,815 | 20,771 | 0 | 1 | 794 | 794 | 0 |
| 2015-04-01 | 26,557 | 161 | 4,577 | 20,950 | 0 | 1 | 868 | 868 | 0 |
| Total | 124,811 | 560 | 28,219 | 92,895 | 4 | 2 | 3,131 | 3,131 | 0 |

Both masks passed for 96,032 windows. Only 3,133 had a unique flank link, and 3,131 had a known centre on both tags (2.51% of starting windows). In that selected panel, A-only deletion recovered 3,131/3,131, and deleting the B centre as well yielded 0/3,131 recoveries. All 3,131 retained the same linked flanks after double deletion. Every selected centre had at least four usable shifts. The displaced middles passed on 1,122/24,860 shifts, or 4.51% averaging within each centre first. Omitting any one contributing date left 100% single-view recovery, zero double-deletion recovery and 4.34–4.66% displaced positives. Pooling 31 March/1 April and omitting that group left 1,469 centres and 4.48% displaced positives.

A bridge supports continuity of a labelled train under the two-flank and clock assumptions. The unsuccessful gap on 1 April had a candidate middle outside the required beat spacing. The remainder are unobserved for this comparison. A different emitter, an echo or label artefacts may still mimic a middle, and the catalogue does not establish audibility or receipt by either animal. There is no estimate of how often all emitted search clicks were recovered. For a listener test, mark direct arrivals in synchronized waveforms independently of movement and establish the emitter before timing any response.

## Replay

Use Python 3.11 with NumPy and SciPy. Tested with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the root of a full checkout or this worktree, supply the original [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, the LF or CRLF version of the [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear table from #1632, and the ten original [S06](../../SOURCES.md#s06-depth-and-posture) files listed in [inputs.sha256](inputs.sha256). Pass the same directory twice if it contains all ten MATs. The scripts check all digests. Only pressure was read from the MATs because the motion gate did not pass. Credit Tiago A. Marques and the original tag and annotation teams for S429C, Ellen Jacobs et al. and the Dominica Sperm Whale Project for S06 v2 (CC BY 4.0), and @yesetsissenov and reviewers for attachment estimates. The S429C supplement has no identified separate licence. Keep the input files and optional case output private.

```sh
python -I -X utf8 experiments/recheck-shared-search-gap/score.py CLALL WEAR S06_DIR S06_SECOND_DIR --cases PRIVATE_CASES.json
python -I -X utf8 experiments/recheck-shared-search-gap/check.py CLALL WEAR S06_DIR S06_SECOND_DIR --compare PRIVATE_CASES.json
```

### Independent recount

Both commands were rerun for the review using the same pinned inputs. The [checker](check.py) shares input parsing and summary formatting with the [scorer](score.py). It independently rebuilds the full candidate list with scalar pace tests, checks the pressure samples directly and uses a separate flank walk. It compares coverage, links, middle decisions, deletion outcomes and shift votes for every case.

The expected checker message is `Independent case comparison matched.` The replay matched all 37 real rows and 124,811 directional calibration rows, including every preselection loss in the tables above. It reproduced two real bridges, one linked off-pace middle, zero linked empty middles and zero hits in 24 real shifts. The calibration passed within the known-centre panel and the planned direct gate stayed closed. The two programs check reproducibility on the same encounters. The private case list includes failures, ambiguous cases and uncovered candidates, located by zero-based sorted mark rank and direction. Only aggregate results and methods are published.
