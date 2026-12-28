# A missing note can mimic a later fin-whale cadence change

The localized-note table left the convergence test undecided. On 96 complete matched comparisons, the receiver's late cycle moved 0.68 s per interval toward the other track's earlier cadence after a modelled arrival, versus 0.51 s in nearby control windows. The equal-block difference was **+0.17 s per interval** (95% block bootstrap −1.04 to +1.34). The calibration recovered almost all planted persistent shifts of 1 s per interval. It also produced an apparent late change of that size after deleting one mark in **51,833 of 73,142** trials that passed the same observation screen. The frozen limit was 10%.

26 December 2026 · @SeiOkami with Codex · Exploratory follow-up on previously scored T-2754 pair-days · Local analysis before public Draft. [Frozen plan](plan.md) at `6a36a791826cfe2f8bf99e9b2028aa7a20be017b`.

## Comparison

[T-2754](https://github.com/DenisSergeevitch/whales2human/pull/2754) tested where the next note fell relative to a rhythm estimated with notes on both sides. [T-3224](https://github.com/DenisSergeevitch/whales2human/pull/3224) checked the source assignments and order of a single later note. Here the later cadence comes from the second through fourth listed notes. It is compared with the recipient track's alternating prefix, in the direction of the sender track's prior cadence. An exposed window has exactly one qualifying modelled arrival before the cutoff. Each control is a nearby window from the same directed pair with comparable prior tempo, tempo difference, trend and separation and no qualifying arrival in the window.

The historical reconstruction recovered 9,803 directed cases in 9,217 intervals, on 133 receiving tracks in 104 pairs across 46 spent dates. The primary scenario evaluated 83,164 directed anchors in that scope. It left 508 exposed and 1,091 control opportunities. A further 1,038 had ambiguous arrival and 99 had a scoped competing sender. Earlier filters removed 34,340 for inadequate receiver history, 798 for a later receiver mark already reported by the cutoff, 41,252 for inadequate sender history, 3,517 for a small cadence contrast and 521 for range or source ambiguity.

Of the 508 exposures, 145 could be matched and 363 lacked a suitable control. Four qualifying notes were available on 112/145 exposed and 113/145 control anchors. The other anchors failed the gap rule (31 exposed and 30 control) or the first note could already have started by the cutoff (two in each arm). The 96 complete comparisons cover 20 connected date blocks. Their early-cycle contrast was −0.66 s per interval and their prior-trend contrast was +0.07 s per interval. The late contrast was +0.22 pooled and +0.19 after dropping the block with the most complete comparisons (16). Later modelled arrivals also overlapped follow-up in 104/112 scored exposed windows and 107/113 scored controls.

| Arrival scenario | Matched | Complete | Complete blocks | Late contrast, s/interval | 95% block interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main, 0.5 km position and 1 s clock allowances | 145 | 96 | 20 | +0.17 | −1.04 to +1.34 |
| 2 km position allowance | 25 | 15 | 9 | +0.13 | −1.60 to +2.10 |
| 2 s clock allowance | 53 | 37 | 15 | +2.07 | +0.09 to +4.93 |

Both sensitivity scenarios fell below the 40-comparison floor. The clock sensitivity used a different matched set with a pooled estimate of +0.83 s per interval. The main result's bounds over all 145 matches were −7.92 to +9.19 s per interval when otherwise targetable but missing cycles could be anywhere in the allowed 8–40 s range. The finite bounds depend on that range.

## Calibration

The broader replay evaluated 32,624 unique receiver anchors with a qualifying prefix, including anchors with no usable sender or match. Of these, 25,026 in 43 date blocks passed the four-note screen. Exclusions were 478 new reported marks by the cutoff, 212 sequences with fewer than four marks, 6,693 gap failures and 215 ambiguous first-note times.

| Planted change | Attempts | Retained | Late changes of at least 1 s/interval |
| --- | ---: | ---: | ---: |
| Move first note 1 s earlier | 25,026 | 24,621 | 0 |
| Move first note 1 s later | 25,026 | 24,928 | 0 |
| Move both late intervals 1 s shorter | 25,026 | 25,001 | 25,001, in planted direction |
| Move both late intervals 1 s longer | 25,026 | 24,861 | 24,861, in planted direction |
| Delete one of the four marks | 100,104 | 73,142 | 51,833 |
| Delete a mark in the possible recorder-coincidence subset | 24,833 | 17,393 | 12,803 |

The late measure separated a shifted first note from a persistent change on these artificial sequences. A surviving deletion produced an apparent late change in 70.9% of trials, or 51.8% of all deletion attempts. In the coincidence subset those fractions were 73.6% and 51.6%. Deleting the third or fourth mark changed every retained late cycle by at least 1 s per interval (18,338/18,338 and 18,326/18,326). The rates describe deliberate deletions from measured sequences. Real detector loss and the fraction of actual comparisons affected remain unknown.

### Post hoc review checks

The deletion test has a 50% floor for a song with equal gaps whenever its deletion trials pass the follow-up screen. Deleting B3 or B4 replaces B4 with B5 in the late estimate `(B4 − B2)/2`, adding half the B4–B5 gap. After deleting B3 that gap is screened directly and is at least 8 s. After deleting B4 only the combined B3–B5 gap is screened, though in an equal-gap song the original B4–B5 gap is also at least 8 s. Deleting B1 or B2 shifts both endpoints one mark later and leaves the equal-gap cycle unchanged. All four deletions end at B5 and double one gap each. The first marks all pass the cutoff, so the trials either pass or fail together. For example, 14 s gaps give two large changes in four retained trials. At 21 s all doubled gaps exceed 40 s and the retained denominator is empty. The frozen 10% ceiling therefore cannot pass for an equal-gap song with retained trials. In the real-note calibration, ranks 3 and 4 supplied 36,664 large changes in 73,142 retained trials (50.1% of the full retained denominator). Ranks 1 and 2 supplied 15,169 large changes in 36,478 retained trials (41.6% within those ranks). [Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3997#issuecomment-8123234559).

In the 96 complete main-scenario matches, the sender's prefix cadence `a` had longer intervals than the receiver's `b` in 71 (74.0%) and shorter intervals in 25 (26.0%). Both arms have the same sign within a match by design. Averaging the fractions across the 20 date blocks gives 81.7% with `a > b`. A deletion that lengthens the cycle counts as convergence in the more common direction. If those deletions are more frequent in exposed windows than controls, the sign imbalance can bias the contrast upward. This check does not estimate whether loss differed between arms or how much of the observed contrast it explains.

The calibration failure and the interval that includes +1 s per interval leave material convergence open. Date blocks group related records, with animal identity unknown across blocks. Direct paths, source identity throughout a track, audibility, continuous detection and the reason for a long gap remain unverified. Common conditions and further arrivals can affect both songs. Synchronized per-hydrophone signals or detection lists with independently checked localizations and missed-note coverage would permit the same test on better-supported cycles.

## Replay

The input is the pinned [S2754F](../../SOURCES.md#s2754f-fin-whale-notes-off-kauai) detections CSV by Regina A. Guazzo (2025), OBIS-SEAMAP v1.0, DOI [10.82144/bc1e1512](https://doi.org/10.82144/bc1e1512), CC BY-NC 4.0. Helble and colleagues describe collection and localization. SHA-256 `94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097`. The scripts use only an authorized local input and make no network calls. `score.py` needs Python 3.11 or later and NumPy (checked with 1.26.4). `check.py` independently reads the source and uses only Python's standard library. No manual classification is required.

```sh
python -I -X utf8 experiments/recheck-fin-duet-cadence-convergence/score.py NOTES.csv --cases PRIVATE_CASES.json
python -I -X utf8 experiments/recheck-fin-duet-cadence-convergence/check.py NOTES.csv --cases PRIVATE_CASES.json
```

Keep the optional case path outside the tracked tree. It contains original detection locators, rejected opportunities, unmatched exposures, follow-up outcomes and calibration misses. Both scripts print aggregate JSON, including each block's complete count and contrast without exact dates. The scorer reports `calibration-failed`. The recount independently reproduces the historical scope, opportunity funnel, matches, censoring, block estimates, confidence bounds and injection/deletion counts. When given the case file it verifies comparison locators and individual rejection reasons. The two arm means above are the means of the within-block means of completed exposed/control matches in that case file. No source or case rows are distributed.

Add `--review-diagnostics` to the recount command to print the post hoc sign balance and the two equal-gap deletion examples. The original estimates and decision rule are unchanged.
