# What changed when we restored the missing buzzes?

[T-442](../../theories/failed/buzz-layer.md) · @ormeilu with OpenAI Codex · 27 December 2026 · [#3698](https://github.com/DenisSergeevitch/whales2human/pull/3698) · [Exploratory plan](plan.md)

**Correcting the test records alone reverses the comparison with the recipient's own history.** Correcting only the training records does not. On earlier recordings where we could verify regular search clicking, the small advantage depended on one pair with only two starts. That falls below our minimum. T-442 remains retired.

The [plan](https://github.com/ormeilu/whales2human/commit/4e669dfaef4ceac308b7e58069caf1070266be4b) and [programs](https://github.com/ormeilu/whales2human/commit/c7cedf29fee2fe50a850a29c34107fc0de7c4452) were committed locally before scoring. The branch and draft went public after scoring.

## During search

A buzz is a burst of rapid clicks associated with pursuit. At each eligible minute boundary on tag B, predict a new buzz start in the next 60 seconds. A's latest eligible minute ended 32–88 seconds earlier on the recorded clocks. The update raises the probability when A started a buzz and lowers it otherwise, most at similar depths and when A's flag was unexpected given the two histories. B's own forecast H uses depth, movement, strokes and the pattern of starts over five minutes. C adds A's history, movement and the depth gap. F adds A's last flag to C. For the phase control, move the difference between A's flag and its estimated probability halfway around the eligible minutes in each joint hunt. This retrospective check preserves local activity but can assign a buzz at a different depth. [Full rules](plan.md#frozen-forecast).

Train on all four repaired 2019 pairs. Test on three earlier pairs in [Isojunno and the field teams' S148M](../../SOURCES.md#s148m-norwegian-minute-records). Require a full preceding minute of regular clicks on B with no time marked buzzing. [T-216 explains the time scale](../../theories/failed/regular-time.md). We cannot check this condition in the 2019 table. The other 404 earlier minutes had 79 starts, with error .217214 for F versus .209494 for H. No previous-minute activity values were missing among the 584.

| Date and tags | B starts after A start | B starts after A zero | H | C | F | Phase | A flags changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18–19 Jul 2005, 199a/b | 2/13 | 8/92 | .083296 | .095003 | .094506 | .095698 | 24 |
| 1–2 Jul 2017, 182a/b | 2/8 | 6/45 | .132767 | .140334 | .138830 | .140978 | 18 |
| 5–6 Jul 2017, 186a/b | 1/10 | 1/12 | .182178 | .164098 | .160563 | .159780 | 7 |
| Pooled counts, equal-pair error | 5/31 | 15/149 | .132747 | .133145 | .131300 | .132152 | 49 |

Errors are mean squared probability errors (Brier), lower is better. At 50%, H missed 24 times, C 27, F 26 and phase 28. Applying the same update directly to H gave .130778. The raw contrast was already present **before A's minute**. B started in its last complete minute before A's cue in 5/31 versus 12/149 cases. This uses the same selected windows and is a diagnostic only.

* **Insufficient support.** Pair 186 supplied 22 forecasts and two starts against at least 40 and five required. Only there did F beat H, and phase beat F there. Without it, F costs .008637 relative to H. Omit 199 or 182 instead and it saves .007776 or .005203. Even three independent positive signs would give only 1/8 under fair signs.
* With A shifted −15 seconds and the models refit, F scored .111324 against phase .111307 and H .128720 (21/181 starts). At +15 seconds F scored .136573 against phase .136727 and H .131066 (19/181). These are stress tests, not measured error bounds. After dropping affected training dives, F scored .126979 against H .132005 and phase .127952. Original training gave .102636 against H .107118. The two overview edits below gave .130919 against H .132768.
* **Post hoc** split of C's .001846 improvement with F, using all decisions per date as denominator. Only .000347 came from positive A marks. Explicit zeros supplied .001499. On 186a row 24067 a zero lowered 186b row 24826 from .736 to .691. B had no start. On 199a row 2084 a start raised 199b row 3559 from .730 to .746. B again had no start. Row IDs are the table's row names.

## What changed in 2019?

[Wensveen et al. and the 3S crews' S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) recorded zeros for 257 minutes with starts plotted by [Kvadsheim et al., S300F](../../SOURCES.md#s300f-norwegian-depth-plots). Apply [T-2964](../buzz-marks/README.md) using the ten pages in [T-175](../../theories/failed/paired-lull.md). [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375) found archived starts in all 257. Its two other disputed zeros are on 243a, outside these pairs. The overview variant changes two different boundary flags per T-175. Hold out each pair and train on the other three. A's minute ended 35–85 seconds earlier.

| Training | Test | B starts | H | C | F | H minus F |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | Original | 314/1,097 | .132976 | .140016 | .139118 | −.006142 |
| Filled | Original | 314/1,097 | .181439 | .187918 | .186880 | −.005441 |
| Original | Filled | 337/1,008 | .136087 | .135389 | .134363 | +.001724 |
| Filled | Filled | 337/1,008 | .123623 | .123720 | .122731 | +.000891 |
| Drop dives | Drop dives | 293/856 | .126979 | .127924 | .127138 | −.000158 |
| Overview | Overview | 338/1,009 | .123517 | .123433 | .122453 | +.001064 |

Average the change along each axis over the two versions of the other axis. The .007033 swing against H splits into **+.007099 from the test records and −.000066 from training**. The cue's gain over C changed only from .000898 to .000989, still below .001. The comparison between C and H drove most of the swing.

In a **post hoc** breakdown, first remove 89 decisions that no longer follow a zero on B (two had a recorded start). Next correct 25 B outcomes on retained decisions. Last update the test inputs, including 51 A cue flips. Averaging over the two training versions gives +.005314, +.003360 and −.001575 respectively toward the test contribution. This allocation depends on the order.

| Repaired pair | B starts | H | C | F | Phase |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 163/481 | .146524 | .153388 | .151981 | .152490 |
| 244a/245a | 58/171 | .127728 | .125887 | .125525 | .126013 |
| 255b/c | 55/216 | .082081 | .077699 | .077684 | .077591 |
| 259a/b | 61/140 | .138157 | .137907 | .135736 | .137052 |

Omit 255 and the advantage over H becomes −.000278. Omit 241, the pair with the strongest [proximity evidence](../../theories/failed/norway-pair-separation.md), and it rises to .003007. The phase control changes 444 flags and scores .123287. At −15 and +15 seconds the advantage over H becomes −.004626 and −.000103.

## Reproduce

Use Python 3.13 with numpy 2.5.5, scipy 1.17.1, pandas 3.1.2, rdata 1.1.0, xarray 2026.12.0 and PyMuPDF 2.3. Put Supplementary_data.Rdata, Manuscript_mtab_etab.Rd and the separate Appendix B as plots.pdf in INPUT_FOLDER outside Git. See [versions and links](plan.md#sources-and-split). The programs verify all three digests. No manual mark choices.

```sh
python3 -I experiments/buzz-search-state/score.py INPUT_FOLDER --ledger INPUT_FOLDER/rows.csv
python3 -I experiments/buzz-search-state/check.py INPUT_FOLDER --ledger INPUT_FOLDER/rows.csv
```

Omit both ledger options to have the checker generate its own temporary file. The ledger contains each outcome and probability. The scorer prints exclusions, per-pair results, misses and fixed-fit omissions. The checker uses [T-442's A-first reconstruction and Newton fits](../buzz-layer/check.py) and a separate phase calculation. All ten nominal comparisons agreed to within 0.000001 per forecast. It shares the plot reading and repair with the scorer and does not check the shifted clocks.

Of 8,774 repaired 2019 boundaries, 1,773 lacked B history, 4,435 failed B's depth or previous-zero rule and 1,555 lacked an eligible A minute. Three failed target coverage (two A starts, one zero). Of 6,123 earlier boundaries those counts were 2,496, 2,079, 963 and one (A zero). These exclusions are sequential. No unknown target remained inside the mask. Masks can include time after exposure.

See the [listener guide](../../theories/current/listener-summary.md). The same deployments have been studied repeatedly. We use field assignments and exclude double mounts. A listed start indicates a possible pursuit, never a confirmed catch. Minute marks cannot settle echoes, attachment throughout, transmission time, reception or the onset of a response within the buffer. Animals may hunt at similar depths far apart. The next test needs new synchronized pairs with independently verified arrivals, regular clicking on B and measured prey layers.
