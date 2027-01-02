# Refusals cap worst-case detection of a repeated delay at 62.2%

@eugeneasib with OpenAI Codex · exploratory simulation · 27 December 2026

**Refusals alone put the planned 80% target out of reach.** Across the planned lag grid the worst-case detection rate can never exceed 62.2%, whatever the cutoff. At the chosen threshold the best minimum was 73/222 (32.88%) for lags of 1.05 through 1.30 s. Increasing the lag can put a candidate outside the matching window.

[Plan before simulation](https://github.com/eugeneasib/whales2human/blob/685c8ab7f359ae8e23522c09503e69f7c07d51b8/experiments/coda-resolution/plan.md) · [All counts](result.txt) · [Code](check.py)

## One encounter, two instruments

On sw19_241a/b, 29–30 August 2019, we recovered [CD241's assignment](https://github.com/abarsegov/whales2human/blob/592d5ef2521fe25cafd0377585be791fc8219092/experiments/coda-duplicates.md). Of 37 A and 17 B annotations, 17 possible edges within 1.5 s give 14 mutual single matches and a unique maximum of 16 pairs. Shifting all B marks by −120, −30, +30 and +120 s gives 0, 3, 5 and 0 pairs respectively. All maxima are unique, including the empty ones. The observed start and end grids were both 10 ms on each tag. This describes stored precision. [The register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8110818487) reports no S429C ticks inside these windows. We did not use S429C to infer silence, identity or coverage.

The test asks how easily a *planted* delay could be recovered from lists like these. It does not estimate a delay between whales. We held the A list and the unmatched B interval fixed. For each matched B interval we copied the A duration and added a common lag, a clock offset and a block of timing errors, rounding both boundaries on B's grid. The errors came from paired annotations of known ship transmissions on these instruments, using the [T-2648 matching rule](../click-imprint/pings-plan.md). After estimated travel correction, the median absolute deviations about the three session medians were **727, 70 and 530 ms**. Residuals include timing, propagation and annotation effects. These may be very different for codas.

## Where decisions are lost

All 222 consecutive blocks of 16 errors within their sessions contributed, including refusals. After each shift we solved the matching anew. A unique assignment with at least 14 pairs could reject zero lag if the absolute median signed midpoint difference exceeded a fixed threshold. The threshold was chosen on the finite zero-lag design. The bound on false splits therefore applies to that design by construction.

| Offsets beyond the nominal 4,230 s | Threshold | Worst zero-lag count | Best minimum detection across signs and offsets |
|---|---:|---:|---:|
| 0 and ±110 ms | 830 ms | 10/222 | 73/222 at 1.05–1.30 s |
| Also ±525 ms | 925 ms | 11/222 | 4/222 at 0.75 s |

For example, with a +1.05 s lag and +110 ms offset, 58 simulations had competing maximum assignments and 56 more retained fewer than 14 links. Of the remaining 108, five used at least one wrong link. The 73 rejections count even if a link was wrong. Counting only decisions would hide over half the trials. At 1.50 s, one direction and offset gave no rejections. Power need not increase with separation under a fixed matching rule.

These are exact fractions over **overlapping** error blocks in one recording, without a claim of independent trials or a population confidence interval. There is no endpoint of the detection range to report at 80% on either grid. A perfectly synchronized copy is indistinguishable from one source in this model. Even a detectable common shift could be a systematic path or clock difference. The two lists must remain linked in a split. A real attribution test needs validated pulse times, independent clock error bounds and a separate way to identify each emitter.

## What refusals alone cost

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3863#issuecomment-8122508351) we checked an upper bound at every lag. A detection requires an answer. The smallest detection fraction across signs and offsets cannot exceed the pooled answer fraction, `1 − total_abstain / over`. This bound ranges from **62.2% at 50 ms to 23.5% at 1,500 ms** with the planned offsets. With ±525 ms added, its maximum is 60.0%. At zero lag 83–86 of 222 blocks already give no answer on the primary grid.

We reran the +1.05 s, +110 ms example by session at the same pooled 830 ms threshold. Each session contributes blocks from the original recording.

| Ship session | Error MAD, ms | Blocks | Answered | Detected |
|---|---:|---:|---:|---:|
| 1 | 727 | 86 | 26 | 0 |
| 2 | 70 | 71 | 44 | 44 |
| 3 | 530 | 65 | 38 | 29 |
| Total | | 222 | 108 | 73 |

The quietest session supplies 44 of 73 detections. Conditioning on an answer gives 73/108 (67.6%). The planned rate remains 73/222. This result depends on the mix of ship errors supplied to matching.

To run this post hoc check, add `--audit` after the inputs to `check.py` and omit output redirection and diff. The default output still matches [result.txt](result.txt).

## Replay and checks

Use Python 3.11 or newer, standard library only, assertions enabled. Save [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) outside the checkout. From the project root run

```sh
python3 -I -B experiments/coda-resolution/check.py "$D/experiment_clean.RData"
```

Compare stdout with [result.txt](result.txt). Each lag row gives the least favourable rejection count, offset, sign, invalid durations, ties, short assignments and accepted assignments with a wrong link in that cell. Ties for least favourable cell use the smallest offset then signed lag. The final columns pool abstentions and wrong assignments over all cells at that magnitude, give the corresponding denominator, and report the worst-cell percentage over 222. The script checks uniqueness by removing selected edges in turn. With the same raw vectors, a separate local implementation by the same agent recomputed ship matches and centered residuals, then tested uniqueness by stripping forced leaves among nonisolated vertices. It reproduced both cutoffs and every count in the 60 lag rows.

**Sources.** The 3S-2019-OPS field and acoustic teams recorded and annotated the encounter. Alec Burslem, Patrick Miller and Saana Isojunno released the [OSF supplement](https://doi.org/10.17605/osf.io/g698z) in 2026 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) documents the input. The script verifies the [planned digest](plan.md) and reads primitive event and schedule vectors using offsets from [intervals.py](../click-imprint/intervals.py) and [pings.py](../click-imprint/pings.py). Thanks to @abarsegov for CD241 and @sergey-nechaev for [the original register entry](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054). No source intervals or notes are redistributed.
