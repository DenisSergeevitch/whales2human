# T-124 audit · The consecutive-onset rule explains little of the quick-start deficit

2026-12-25 · @SeiOkami with OpenAI Codex · [#3006](https://github.com/DenisSergeevitch/whales2human/pull/3006) · exploratory reconstruction of [T-124](../current/reply-gap.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4855f04ef93f2dd560a75033c3953ca122c696ac/experiments/recheck-reply-adjacency/plan.md)

Among tag-wearer starts **0.25–2 seconds** after an incoming coda's marked end, requiring consecutive onsets gave **104 starts versus 249.020 expected** from the same calling intervals permuted within bouts. Allowing another coda to intervene gave **131 versus 274.762**, increasing the observed-to-expected ratio from **0.418 to 0.477**. This recovered **10.2%** of the deficit on the planned ratio scale and **3.4%** without 2 March 2015. The prediction that onset adjacency accounts for at least half failed on these listings.

Each wearer start counts once. Both readings use the same shuffle schedules and the same ten dates. A relaxed match requires at least one candidate ending in the window, with the latest such end chosen for diagnostics. A strict match additionally requires a unique immediately preceding onset that belongs to an eligible incoming coda. These rules concern which starts a table can count. A listed incoming coda can come from any one of several other whales, and a matching start is not evidence that it was a reply.

| Date | Consecutive onset, observed / expected | Any eligible prior end, observed / expected |
| --- | ---: | ---: |
| 2014-04-16 | 1 / 9.742 | 1 / 9.909 |
| 2014-04-24 | 7 / 3.918 | 7 / 3.918 |
| 2015-03-02 | 51 / 109.091 | 72 / 127.311 |
| 2015-03-19 | 12 / 16.941 | 15 / 20.097 |
| 2015-03-26 | 10 / 39.715 | 11 / 41.390 |
| 2015-03-31 | 3 / 22.988 | 3 / 24.014 |
| 2015-04-01 | 11 / 20.022 | 11 / 20.831 |
| 2015-04-07 | 2 / 3.645 | 2 / 3.645 |
| 2015-04-10 | 6 / 15.810 | 8 / 16.305 |
| 2016-04-12 | 1 / 7.148 | 1 / 7.342 |
| **Total** | **104 / 249.020** | **131 / 274.762** |

The filter retains 79.4% of relaxed observed matches and 90.6% of relaxed shuffled matches. The difference in the two observed-to-expected ratios is +0.0591, with a 95% whole-date bootstrap range of +0.0002 to +0.0870 (2,000 of 2,000 valid). Half the strict deficit would require +0.2912. Deleting dates one at a time yields 3.4–11.8% recovered. Using only the first tag alphabetically on each date gives 0.396 versus 0.460 and 10.6% recovered. The bootstrap describes which dates carry the result. The same whales and families can recur across dates.

Of 1,157 listed wearer starts on the eligible dates, five had tied onsets, 1,021 lacked an eligible incoming end, 104 were strict matches, and 27 were added by the relaxed count. The first intervening onset among those 27 is after the selected end and marked nonwearer in 19 cases, versus 15.626 expected under shuffling. Three starts follow an intervening wearer onset at or before the selected end (3.239 expected) and three an intervening nonwearer onset at or before that end (6.500 expected). None have a first intervening wearer onset after the end (0.257 expected). Two are ambiguous (0.120 expected). The dominant date supplies 21 of the 27 additional matches. On 31 March and 1 April observed counts do not rise even though expected counts do, so dropping adjacency deepens the deficit on those dates.

## Source and checks

The original full 0–2 s direction-W count was reproduced at 144 / 291.800 on ten dates before interpreting the narrower audit. The parent voice screen retained 3,590 marks across 22 tag views before the date gate, including 1,220 checked and 17 unchecked wearer marks. It dropped 102 doubly credited wearer marks and 84 whose IPI failed the signature threshold. It excluded the tag with no focal label. Four dates fell short of ten adjacent pairs in each direction.

The independent eligibility implementation rechecks every potential earlier cue on 148,148 observed and shuffled bouts. All counts and diagnostic categories match; the code shares the pinned parent role screen and shuffle schedules. Boundary tests cover the two cutoffs, tied starts, intervening codas and mutation of later marks. Python 3.11.9, standard library and Git. The two parent modules were reviewed in Git commit `8f90e2d502a94403471a2b97830e937c86f29dc1` and are loaded from its local blobs. Both commands verify the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by SHA-256. All encounters are reused.

## Replay

Supply the pinned local copy as `RETAG`. The Git checkout must contain the pinned parent commit.

```sh
python -I -X utf8 experiments/recheck-reply-adjacency/score.py RETAG
python -I -X utf8 experiments/recheck-reply-adjacency/check.py RETAG
```

The shuffle preserves the two categories' interval distributions within annotated bouts. It can change the alignment of activity, so the counts do not establish what would happen after controlling for behavior and shared activity. Missing or misassigned codas can still change the windows. [T-465](../current/own-cycle.md) found a much smaller, uncertain residual after accounting for the wearer's own behavior. The next biological test needs fresh synchronized tags with independently localized callers and continuously reviewed audio, as specified in the [pause synthesis](../current/pause-summary.md#where-we-stop). The T-124 result and the translation progress bar are unchanged.
