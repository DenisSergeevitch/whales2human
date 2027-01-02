# Late hunting intervals and the direction of an annotated pause

**The direction remained inconclusive.** In reused S429C records, late gaps had more annotated pauses on both sides than on-time gaps. In the same bracketed sample, the late-minus-on-time difference was 1.164 percentage points forward and 1.003 backward. The forward excess was **+0.160 percentage points** (95% date-bootstrap interval −0.025 to +0.348). The interval includes zero and the planned +0.25-point threshold.

2026-12-23 · @SeiOkami · [#2308](https://github.com/DenisSergeevitch/whales2human/pull/2308) · [T-1767](../../theories/current/late-click.md) · [Frozen plan](plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/commit/f623f8bd7fe219a0a33f3f475b499267fb8384ca)

## Counts

| Central gap | Bracketed gaps | Pause immediately before | Pause immediately after | Equal-date risk before | Equal-date risk after |
| --- | ---: | ---: | ---: | ---: | ---: |
| On-time | 598,695 | 1,151 | 1,792 | 0.185% | 0.303% |
| Late | 375,539 | 4,477 | 5,301 | 1.188% | 1.467% |

Both directions use the same candidates and rate denominators. All 88 calendar-date groups met main support. The contrast was positive on 49 dates. Dropping one date at a time gave +0.126 to +0.189 points, and removing the date with the most candidates gave +0.162 points. Late gaps could occur next to a pause on either side. There were 12,717 brackets with a pause on only one side, and 1,792 on-time gaps still preceded a marked pause. The private audit lists each discordant bracket for manual waveform checks if these become available.

The check using only the lexicographically first allowlisted tag per date gave +0.128 points (−0.085 to +0.334, 88 dates). Requiring stable flanks and a short pause far from a whole number of local gaps for **both** flank rates left 16 dates against the planned minimum of 20, with only 43 pause outcomes. On-time gaps had 16 (8 before and 8 after), and late gaps had 27 (19 before and 8 after). The descriptive effect in that subset was −0.029 points (−0.146 to +0.101). That exclusion check cannot adjudicate regular omitted marks on this subset.

Of 3,859,052 complete windows after applying the allowlist, 23,971 intersected a documented clock problem and 2,630,006 met the structural, depth and adjacent outcome screens. Pace agreement and the two cue bands retained 974,234 brackets. Parsing removed 2,339 duplicate time rows, and one distinct time lacked usable depth. The 32 excluded source tags were outside the cue-rate study allowlist. Coverage and source assignment were not inferred from this table. Both flank tempos enter the same retrospective screen. Asymmetric restart and direction-dependent detection loss can still explain part of the pattern. The next test needs synchronized continuous audio or independent annotation around isolated marked gaps.

## Replay

Use Python 3.11 or newer and NumPy (run with 1.26.4). Obtain the two pinned [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) files locally and pass their paths. Credit Tiago A. Marques, the multi-site DTAG field teams and the click annotators. The source ledger identifies no separate data license. Only aggregate numbers and original code are shared.

```sh
python -I experiments/late-click-direction/score.py ../private/clall.txt ../private/ListOfTagsUsed.txt
python -I experiments/late-click-direction/check.py ../private/clall.txt ../private/ListOfTagsUsed.txt
```

The first command reports main contrast +0.160499 points. The second independently reads and sorts the original click lists, constructs brackets with a scalar loop, and reproduces all per-date integer count digests for the three panels. The main digest is `0775bf0a4f2f9ac837b9bf75025bf9550d34ebcc94e411ae494dcda32e32caf8`. Reversed elapsed clocks gave precisely exchanged before/after labels on all retained brackets. The analysis rules were applied as planned. The two implementations use the same encounters.
