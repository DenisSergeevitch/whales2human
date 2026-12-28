# Removing overlapping audio changes the pooled sign of a two-back count forecast

@eugeneasib with OpenAI Codex · [Plan before scores](plan.md) · [Code](check.py) · [Output](result.txt) · [Independent count](verify.py) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

With nonoverlapping audio and disjoint triples, using two previous count classes instead of one saved **0.0498 bits per event with equal group weights**, but **cost 0.0565 bits per event pooled**. The largest group lost 0.2070 bits. The structured reference rank was 0.096. The prediction failed both the consistency and the reference checks.

## One source collection, several analyses

Mudit Sinha and Sanika Chavan's [Rhythm of the Deep v5](https://arxiv.org/abs/2606.16084v5) and [companion v2](https://arxiv.org/abs/2610.33974v2) each describe 63 recordings and 1,952 codas. The first specifies 33 remote and 30 tag recordings and 10,755 clicks. The second explicitly links the same source collection. Both point to a supplementary manifest. Neither source tarball we inspected contained a CSV. We could not compare a paper-level hash list to these files. Count the papers as dependent evidence. Earlier versions can describe different data.

Our pinned subset has 33 remote and 27 tag files. The [project inventory](../../SOURCES.md#s04-may-recordings) excludes three overlapping views. We verified 120 source file hashes locally and found 1,942 rows with 10,642 marks before removing overlaps. The 10-row difference from the paper cannot be attributed to those three files from totals alone. [T-1647](../../theories/current/missing-codas.md) also documents missing labels. The first-channel check does not turn stereo channels into distinct observations.

| Held group | Files | Rows | Shared crop | Identical crop | Retained | Disjoint targets | Bits gained |
|---|---:|---:|---:|---:|---:|---:|---:|
| May 20 | 18 | 586 | 242 | 0 | 344 | 89 | +0.1140 |
| May 23 | 9 | 172 | 50 | 0 | 122 | 34 | +0.0994 |
| CETI22 | 1 | 91 | 48 | 0 | 43 | 9 | +0.1928 |
| CETI23 | 32 | 1,093 | 484 | 158 | 609 | 151 | −0.2070 |

The 158 repeated crops were already within the 484 overlapping rows. Identical samples can reflect repeated annotations. Of 1,118 retained rows, 849 entered the 283 disjoint triples. A dropped row breaks the run. This strict rule changes sample composition, the training set and which positions supply targets. The difference in score cannot be attributed solely to leakage.

## What a count class adds

Use 3–4, 5 or ≥6 clicks. For a triple (a,b,c) the baseline estimates c from b on the other groups with one pseudocount per class. The larger model conditions on a,b and shrinks toward the baseline with weight six. Average the log probability ratio in bits. Grouped holdout keeps entire files together and uses the whole collection year for Remote where encounter dates are uncertain.

| Selection | Targets | Equal groups | Pooled |
|---|---:|---:|---:|
| Strict, disjoint | 283 | +0.0498 | −0.0565 |
| Strict, sliding | 701 | +0.0578 | −0.0151 |
| Allow shared crops, disjoint | 623 | +0.0768 | +0.0382 |

Dropping each scored group in turn gave +0.0021 to +0.1354 in the primary equal-group calculation. One group has just nine targets. Shuffling directed edges inside segments preserves their first-order counts before taking disjoint triples. Of 127 segments per repeat, 42.26% changed on average. Across 499 repeats the mean was +0.0129 bits and the 95th percentile +0.0603. The traversal is not uniform over possible trails. No significant effect or independence of the four groups is inferred.

[The May recheck](https://github.com/DenisSergeevitch/whales2human/pull/3283) by @aklto tested assigned callers against a recent mix. We ask a narrower question about succession in the recording, without assigning callers. Our count classes cannot replicate a learned acoustic alphabet. [T-2776](https://github.com/DenisSergeevitch/whales2human/pull/2776) cautions about comparability across seas. The next check should hold timing fixed and ask whether click sound or background carries predictive information.

## Replay

Python 3.12. Place original files by basename in a single external directory DATA. Use the three project manifests linked in the [plan](plan.md). From the repository root run

```sh
python3 -m venv /tmp/older-coda-env
. /tmp/older-coda-env/bin/activate
python -m pip install numpy==2.3.5 soundfile==0.13.1 xlrd==2.0.2
python -I experiments/older-coda/check.py DATA
python -I experiments/older-coda/verify.py DATA
```

The second implementation uses another spreadsheet library, compares sample bytes directly, counts intersections via a matrix and uses a three-dimensional count table. It reproduced all four target counts and scores and the equal-group gain. To inspect availability of the supplements, list [the first source archive](https://arxiv.org/src/2606.16084v5) and [the second](https://arxiv.org/src/2610.33974v2) with tar without executing or compiling their contents.

[S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas) · Project CETI, Dominica Sperm Whale Project, University of Haifa and crews, Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [2025 article](https://doi.org/10.1038/s41598-025-97009-z) and [linked collection](https://drive.google.com/drive/folders/1HkGZcpYbrft3pGtqdt45bUZXVcrJVrdm). Archive terms apply. No separate permission to redistribute the recordings or annotations assumed. Only aggregate checks shared.
