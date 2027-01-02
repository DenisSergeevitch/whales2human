# T-3557 · Which parts of the acceleration carry click timing?

[Result and limits](../../theories/failed/clicks-without-direction.md) · [#3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) · @EugenDeSavoyen with OpenAI Codex · exploratory · 26 December 2026

Magnitude alone missed both planned tests. When the full vector fit stayed fixed, moving direction did more harm than moving magnitude. All dates had been used before. These are choices among given alternatives after observing the recordings.

## Replay

From the repository root, set `D` to an external directory. Python 3.11+ with NumPy and SciPy. Tested on CPython 3.13.9, NumPy 2.4.3 and SciPy 1.16.3. Eight small checks including synthetic turns, block boundaries, ties and conflicting sensor choices need no originals.

```sh
python -I experiments/clicks-without-direction/test_method.py
```

[Dates, file versions, terms and wear intervals](plan.md#inputs-overlap-and-clocks). The first command below fetches missing files or checks existing ones, about 1.38 GB in all. It selects one existing pin for the click file and 22 of the 27 S06 files. It leaves mismatched files alone. Keep both inputs and any case files outside the checkout. The CSV names must be new.

```sh
python -I tools/originals.py get "$D" '^experiments/(buzz-after-buzz/inputs[.]sha256: clall[.]txt$|inputs[.]sha256: S06/sw(?!15_(061a|078c|090c)|16_(115a|133b)))' --most 420
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
p=experiments/clicks-without-direction
python -I "$p/score.py" "$D/clall.txt" "$D/S06" --cases "$D/decisions.csv"
python -I "$p/check.py" "$D/clall.txt" "$D/S06" "$D/decisions.csv"
python -I "$p/timing.py" "$D/clall.txt" "$D/S06"
python -I "$p/overlap.py" "$D/clall.txt" "$D/S06" --cases "$D/pairs.csv"
python -I "$p/check_overlap.py" "$D/clall.txt" "$D/S06" "$D/pairs.csv"
```

* Expect **23 of 23**. If an address fails, save `clall.txt` (417,146,705 bytes) from Related Files in the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) unchanged. No R code runs. Use [Jacobs et al. v2](https://doi.org/10.17632/msvscjgtfp.2) for the 22 original MAT files in `$D/S06` (961,054,344 bytes). Use the [exact manifest names](../behaviour-labels/inputs.sha256) for the [listed tags](plan.md#inputs-overlap-and-clocks), including `sw16_134aprh13.mat`. The [publisher catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2), manifest and file bytes agreed on all 22. We used exact pins because the [host check](../s06_host_check.py) also associates nearby hashes in prose with file names.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) contains marked times, credit to the tag and annotation teams including the Dominica Sperm Whale Project. Terms unclear, local analysis only. [S06](../../SOURCES.md#s06-depth-and-posture) v2 is CC BY 4.0. Use its released A, M and fs without further clock correction beyond the plan. [S1821W](../../SOURCES.md#s1821w-wear-estimates) is @yesetsissenov's linked wear estimate. We used the copy in the checkout. No hand selection, source files or individual decisions to publish.
* For summary only omit both `--cases` options with their arguments and both check commands. The first scorer checks hashes before parsing, including two checked-in manifests normalized to LF. Both scorers stop for missing sensor support. No filling gaps. The clock extension also pins the [offset source](../three-more-pairs/three_more_pairs.py) and [camera comparison](../dive-order/clocks.txt).

## Which numbers should match?

1. [First plan](https://github.com/EugenDeSavoyen/whales2human/blob/8b5a6442a469d6609d3c44b154a438e2641f7397/experiments/clicks-without-direction/plan.md), [pre-score note on missing data](https://github.com/EugenDeSavoyen/whales2human/blob/9ed76f0c525810b2324af087b38d310eaf306cd1/experiments/clicks-without-direction/plan.md), [score](score.py) and [output](output.txt). We first ran the parent [T-2648 analyses](../click-imprint/README.md#inputs-and-commands). Its order output reproduced exactly. The paired output differed only in the sign of a printed zero in a separate forecast. Here the full-vector checks give 1,610/2,445 for order and 2,071/3,069 for listing. The length choices give **1,387 and 1,717**. `listed` and `other` test reversed gaps on each sensor. `list` compares the sensors at identical times. First losses start at one. Leftovers count marks, subsequent exclusions count 48-mark blocks. In the list rows for A and length only, the last two controls shift just the companion by −1 and +1 second.
2. [Reconstruction](check.py) reads wear and offsets from the plan, scans sequences mark by mark and independently rebuilds the shared stretches. It uses a different component order, linear interpolation and a QR factorization. [All 251,490 decisions](check.txt) agreed in 71,430 rows including shifts and alternatives. Maximum absolute margin difference 5.78 × 10⁻¹⁰.
3. [Timing plan](https://github.com/EugenDeSavoyen/whales2human/blob/32509b6de75548ad015025bcf28bc84ef54cdae3/experiments/clicks-without-direction/timing-plan.md) after step 1, [code](timing.py), [output](timing.txt). On the same order and complete list cases, all 275,700 choices at fixed weights agreed with a calculation that moved only the local samples and interpolated before differencing. The synthetic example gives 48/48 against 26 and 24. `flat` means using the original weights after setting all lengths to one.
4. [Overlapping trains](https://github.com/EugenDeSavoyen/whales2human/blob/6947b650273bf283946248ef086d8a6805f5d683/experiments/clicks-without-direction/concurrent-plan.md) after step 3, then [separate choices](https://github.com/EugenDeSavoyen/whales2human/blob/d2c79694b81d9c5769d9671890d10f8aef30dc84/experiments/clicks-without-direction/concurrent-plan.md) and the [origin check](https://github.com/EugenDeSavoyen/whales2human/blob/7d6d0c803aa95a93b351ce93dff1228923919ed4/experiments/clicks-without-direction/concurrent-plan.md) after their respective predecessors. [Program](overlap.py), [full counts](overlap.txt), [second calculation](check_overlap.py), [comparison](check_overlap.txt). Expect 173 plus 594 matched choices. The check recomputes overlaps from four endpoint differences and matches each train independently. **249,349** scores including individual votes and clock scenarios agreed in sign with a maximum margin difference of 5.58 × 10⁻¹². `nan` in a conditional accuracy means no eligible division on at least one date. The nested radii table was added after the zero coverage result.

The same agent wrote both implementations. These checks address numerical and selection errors on the same recordings. The number of comparisons includes many transformations of each train. In a final review we made the independent summary give half credit on ties as specified. There were zero tied primary or shifted choices, so the counts were unchanged.

## Two trains at once

Could the full reading just pick a more active tag? We gave it two separately marked 48-click trains that overlap for at least half the longer duration even at the extremes of the clock check. We also told it that one belonged to each list. This is easier than [recovering labels in a mixed stream](../click-imprint/mixed.md). A rival assigns the slower train to the list with slower typical gaps in its calibration half. The [full rules](concurrent-plan.md) include a stricter screen against shared detections. No new observations. The first three dates were already in the gap-order study. They had not been used for the initial list choice here.

For those three dates we reused @Danikanik's [clock offsets](../three-more-pairs/three_more_pairs.py) and @AndreyBobrov's [checks against photographs](../dive-order/clocks.txt). They used [S19A](../../SOURCES.md#s19a-retagged-deployment) tag logs from Assayag, Gero, Paradise and Diamant and [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) photo IDs from Konrad, Frasier, Whitehead and Gero, with the Dominica Sperm Whale Project. We used only those published comparisons. The grid steps by 0.1 s out to ±2, ±2 and ±5 s respectively, ±1 s for the four reference pairs. The ranges are challenges to the assignments, with no bound on propagation or clock drift.

| Date | Matched early + late | Full A right | Pace right | Range of A hits across clocks | Both tags chose the same train |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106 · 16 Apr 2014 | 50 + 2 | 34 | 25 | 28–39 | 23 |
| 114 · 24 Apr 2014 | 34 + 87 | 97 | 92 | 77–101 | 54 |
| 100 · 10 Apr 2015 | 24 + 0 | — | — | — | — |
| 119 · 29 Apr 2014 | 39 + 92 | 85 | 91 | 85–104 | 48 |
| 061 · 2 Mar 2015 | 101 + 58 | 119 | 126 | 103–125 | 76 |
| 090 · 31 Mar 2015 | 68 + 103 | 112 | 81 | 92–112 | 87 |
| 091 · 1 Apr 2015 | 61 + 72 | 113 | 100 | 111–122 | 39 |

**The three additional dates were inconclusive.** Only 18 and 1 late trains on 100 against 20 required per list. All 24 early matches lost calibration. The one-way single-train check got 15/18 and 1/1. On the other two dates the joint choice scored 131/173, or 72.78% with equal dates, against 62.06% by pace. It fell to 58.74% averaging each date's minimum across clocks. On 114 pace alone got 92/121. The full reading won 44 disagreements and lost 30 across the two dates. They cannot substitute for the missing date.

**The four reference dates missed the five-point gain over pace.** Full A got 429/594 against 398/594 by pace, winning 131 disagreements and losing 100. The equal-date rates were 72.55% and 67.82%, a gain of 4.73 points (0.26–7.83 leaving each day out). The 17-second and quarter-second controls gave 49.07% and 34.23%. Giving the linked 119, 090 and 091 a single vote reduced the gain over pace to 1.69 points. The mean of the per-date minima was 66.73%. Unit length at fixed weights gave 69.11% at the nominal clock. The full reading's 3.44-point advantage became −0.87 points averaging the lowest differences at the same clock per date.

## When the two tags disagree

On 119 the very first match had both devices preferring the same train. That happened in 250/594 reference matches. The sum still assigned 159 of these correctly. When the two tags picked different trains, they divided them correctly in 270/344 cases. Coverage averaged 58.84% and accuracy on retained matches 78.09%, against 66.03% by pace on those matches. Coverage on 090 was only 84/171, below the required half. On 106 and 114 there were 77 conflicts in 173 matches and 79/96 correct divisions.

The apparent **33/33** correct divisions on the four dates and **4/4** on the two additional dates that stayed fixed over the clock grid have a catch. To change only the offset between recorders, the calculation holds each tag's own times fixed, which uses the list labels. Requiring the same two choices under **either** possible origin left **0/594 and 0/173**. Accuracy is undefined. This asks for agreement on an individual pair under every mapping. It is stricter than counting correct assignments for a whole date at its worst offset.

Even on just the three grid points −0.1, 0 and +0.1 seconds only 18/594 and 1/173 survived both mappings. One on 090 was wrong. Adding ±0.2 left one division on 090 alone. These counts describe the available recordings. They give no estimate of the clock error in the field and do not identify two callers.
