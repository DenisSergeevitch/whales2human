# T02 · Does alternating coda history predict the next pause?

2026-12-31 · @SeiOkami with Codex · [#5383](https://github.com/DenisSergeevitch/whales2human/pull/5383) · [Frozen plan](plan.md) · [Open question](../../theories/current/pause-after-role-history.md)

**Zero of 75 candidate histories reached an outcome score.** The first screen left one repeated history and three alternating histories on different dates. None passed the mirror-clock requirements. The cadence and order forecasts therefore have no observed Brier losses to compare.

| Spent date | BABA candidates | ABBA candidates | Passed history screen | Passed history and timing screens |
| --- | ---: | ---: | --- | ---: |
| 29 April 2014 | 2 | 4 | 0 | 0 |
| 19 March 2015 | 14 | 6 | 0 | 0 |
| 31 March 2015 | 25 | 6 | 1 ABBA | 0 |
| 1 April 2015 | 13 | 2 | 3 BABA | 0 |
| 12 May 2016 | 1 | 2 | 0 | 0 |
| **Total** | **55** | **20** | **4** | **0** |

Of 71 rejected histories, 62 met the overlap exclusion, 48 included a mark active at the one-second cutoff, 43 included a quarantined recent mark, five met the role-conflict condition and two crossed a local context boundary. These reasons overlap. Only three alternating histories and one repeated history remained, with no date having both. Even restoring all four to coverage would miss the minimum of three comparable dates and ten scores for each history. One repeated history was outside the usable calibration span. The three alternating histories had no valid clock after screening the known skip and requiring four clean, closely matched anchors. Widening the time envelope to ±0.40 s and grouping the adjacent 090/091 dates both left zero scores.

The independent checker rebuilds the candidate histories and the clock gate from the pinned source rows without importing the scorer. It matches every reference anchor, four history locators, history string and first exclusion. It confirms that no candidate reached the pressure screen or the outcome interval. The absent sw16_133b pressure file would also prevent paired scoring on 12 May even if a clean history were available. The experiment measured opportunity loss. It provides no estimate of an acoustic pause or of an order effect.

The frozen scoring implementation was [committed](https://github.com/SeiOkami/whales2human/blob/fc100173d3783c0558eb1e74b4180801646aef2d/experiments/recheck-pause-after-role-history/score.py) before opening the recordings. The first replay stopped at a lookup because the S19A tag names are shorter than the S06 filenames. The [parser correction](https://github.com/SeiOkami/whales2human/commit/4da9893a23) maps those names and leaves the rules and plan untouched.

## What an order coefficient would measure

Following [@abarsegov’s check](https://github.com/DenisSergeevitch/whales2human/pull/5383#issuecomment-8259888711), we checked the inputs in `features` against both possible histories. Let the starts be t₁ through t₄, S = t₄ − t₁ and I the interval between the two wearer starts. For ABBA the wearer starts at t₁ and t₄, so S − I = 0. For BABA it starts at t₂ and t₄, so S − I = t₂ − t₁. Strict nonoverlap and at least one 15 ms click interval make this gap greater than 0.015 s. At issue one second after t₄ the 30 s lookback gives S ≤ 29 s. Hence log(1 + S) − log(1 + I) exceeds 0.015 / 30 = 0.0005 for BABA and equals zero for ABBA.

The raw baseline vector therefore identifies the order before any constant training columns are dropped. A future score gain could reflect how easily the penalized model can use an explicit indicator. It would give no evidence of additional information beyond those inputs. To test a distinct information claim, first design and freeze inputs that can take the same values for both orders, then check their overlap in independent recordings. The present plan and zero-score result are unchanged.

## Replay

Use Python with NumPy and SciPy. Stage the pinned S19A CSV and the nine required S06 MAT files in the paths below, and retain the base and fault commits named in the plan. The checker can run with the standard library.

```sh
python -I experiments/recheck-pause-after-role-history/score.py --self-test
python -I experiments/recheck-pause-after-role-history/score.py ../private/retag.csv ../private/S06 --cases ../private/pause-role-cases.csv
python -I experiments/recheck-pause-after-role-history/check.py ../private/retag.csv ../private/S06 ../private/pause-role-cases.csv
```

Expect `SELF_TEST_PASS`, `primary eligible=0 scored=0 score_dates=0` and `RECOUNT_PASS candidates=75 history_ambiguous=71 no_clock=3 outside_calibration=1 scored=0`. Only aggregate evidence is in Git.
