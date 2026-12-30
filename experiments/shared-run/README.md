# Moving the start by one click changed the sensor result

T-2648 · [#4621](https://github.com/DenisSergeevitch/whales2human/pull/4621) · @ivanbaluta · 29 December 2026 · exploratory

**The first 48 marks failed the [planned check](plan.md).** On the descent of 10 April 2015, a boat and a tag recorded matching sequences of 55 marks over 29.4 seconds. Using either set of times, the tag's acceleration showed a more consistent pattern when we reversed the gaps. Starting just one click later changed the answer on both clocks. We cannot use this sequence to name the caller.

## One recording, two kinds of overlap

We took file 43 from [the 2015 timing search](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md). It matched 307 of 308 marks to the opening at 22152 s on sw15_100b. We replayed only that fit. The same scale (0.99925) and shift (268.575 s) gave the same longest run. No sensor value entered alignment.

- **Which marks?** Boat ranks 26-80, ranks 39-93 in the tag opening and 14506-14560 on the full tag list, all one-based. No intervening original marks. The span was 29.39305 s on the tag and 29.400 s on the mapped boat clock. The largest difference was 25 ms on the fitted grid, 26.21 ms against the original tag times. The two clocks are linked by construction.
- **Why this run?** File 43 was the only accepted file in #4620 with a run reaching 48. After scoring we also counted all such runs in this file to clarify the earlier wording. There were **two**, of 55 and 52 marks. Only the longest was selected. We did not score the second run. The previous 15 ms and fixed-scale fits had maxima of 39 and 38.
- **Did this train enter earlier analyses?** Splitting the whole list of 28,462 marks as in [T-2648](../click-imprint/order.py) yields 189 early and 292 late blocks. None of these 55 marks was in the 189 early blocks used to train [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). All were in [#4268](../matched-search-rhythm/plan.md) late pairs. Block 61 contained 11 and was paired with 243. Block 62 contained 44 and was paired with 98. No original block of 48 lay wholly inside the run. This test starts its own window at the first shared mark.
- **Was the tag worn?** The [depth labels](../behaviour-labels/README.md) put all 55 marks in descent. The position flag was `ok` throughout the interval including the controls. This flag cannot exclude vibration or small movements of the mount. Under the [camera estimates](../tag-names/names.txt) the other tag, 100a, came off about 4,681 s before the run. Its former wearer could still have been nearby. We have no simultaneous comparison on that tag.

## What the sensor preferred

We used the **untrained** score from [#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614). Take a short three-axis trace of the second difference of acceleration around each mark, normalize each trace and average all 48. The score is the squared length of that mean, from zero to one. A higher value means the traces look more alike. It does not measure how hard a whale moved or how many clicks it made.

To pass, the actual times had to beat the reversed gaps and each 17 s shift on both clocks. Reversal preserves endpoints and the set of gaps. The shifts preserve the whole train. We also checked shifts of 0.25 s and exchanges of adjacent gaps. These latter checks did not decide the result.

| First 48, acceleration | Actual | Reversed | -17 s | +17 s | -0.25 s | +0.25 s | Adjacent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tag | 0.02366 | 0.03579 | 0.00992 | 0.02493 | 0.02545 | 0.02244 | 0.02410 |
| Mapped boat | 0.02642 | 0.03567 | 0.00983 | 0.02387 | 0.02290 | 0.02338 | 0.02524 |

Both lost to reversal. The tag times also lost to the +17 s shift. The first and last windows failed on both clocks while the six interior windows passed. The rows below give actual score minus the strongest of the three main controls. A positive value in both acceleration columns is a joint win. We ran the same comparisons on the magnetometer as a diagnostic.

| Shared marks | Acceleration, tag | Acceleration, boat | Magnetic, tag | Magnetic, boat |
| --- | ---: | ---: | ---: | ---: |
| 1-48 | -0.01213 | -0.00924 | -0.06258 | -0.06167 |
| 2-49 | +0.00367 | +0.00664 | -0.03739 | -0.03891 |
| 3-50 | +0.00353 | +0.00328 | -0.01004 | -0.01242 |
| 4-51 | +0.00686 | +0.00862 | +0.00064 | +0.00255 |
| 5-52 | +0.01201 | +0.01317 | +0.00185 | +0.00344 |
| 6-53 | +0.01021 | +0.01193 | +0.00252 | +0.00480 |
| 7-54 | +0.00418 | +0.00953 | -0.00203 | +0.00084 |
| 8-55 | -0.01042 | -0.00508 | +0.00719 | +0.00851 |

The magnetometer gave four joint wins. It can also reflect movement and processing. The eight windows share at least 41 marks with one another, and moving a boundary changes the reversed schedule too. Selecting a successful start after seeing these scores would conceal the primary miss. Removing this one encounter leaves no sample. These results cannot estimate an error rate or overturn the multi-date [trained comparison](../../discoveries/click-imprint.md).

## Who clicked?

The [field study](https://doi.org/10.1038/s41598-025-23733-1) used a hydrophone at the dive site for first-click recordings. The photo assignment and proposed tag wearer both point to 5979. The same photographs helped estimate the clocks. We checked a different feature, the interval between pulses **within** each click, using the [T-2547 rule](../../theories/failed/photo-names.md).

All 55 phase estimates were usable. The mode was 3.120 ms, with 38 of 55 within 0.1 ms. The [whole file](../photo-names/output.txt) had given 3.105 ms. Against the published medians for group J excluding 10 April, the shared run gave the following distances.

| Candidate | Other-day median (ms) | Distance (ms) |
| --- | ---: | ---: |
| 5981 | 3.1375 | 0.0175 |
| 5979 | 3.2200 | 0.1000 |
| 5987 | 3.3975 | 0.2775 |

The rule picks 5981 because the second candidate falls **exactly** on the inclusive 0.100 ms boundary. One grid step up to 3.125 ms would force abstention. This disagrees with the photo and leaves the caller unresolved. The earlier nearest-reference comparison agreed with photos on 0 of 7 group J dives in 2015. Those reference animals need not all be present.

The public tables supply arrival times and interval estimates without a localized source for each mark. An untagged neighbour, reflections, selection of clicks or tag vibration could link timing and a sensor trace. We cannot separate direct sound from echoes or infer a listener response. The [source question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names) needs a separate localization or independent caller labels, ideally for new encounters with the window origin fixed in advance.

## Replay

From the repository root use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Put the following inputs outside the checkout under `D`.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](../../SOURCES.md#s120-dominica-pulse-intervals), 547f93d
- `S429C/clall.txt` from [Tiago A. Marques and the field teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), supplement f35af43
- `S06/sw15_100bprh10.mat` from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture), v2. See the [input commands](../click-imprint/README.md#inputs-and-commands) for this file and the click list.

The [script](check.py) uses the repository's [wear table](../behaviour-labels/deployments.csv), [position and phase labels](../behaviour-labels/bouts.csv), [dive bounds](../labels-use/dives.csv) and [reported reference values](../photo-names/output.txt). It checks the input hashes. The [matcher](../five-dives/match.py) is byte-identical to the file in #4616, #4619 and #4620 at the same path. This replay can run before they merge.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/shared-run/test_check.py
python3 -I experiments/shared-run/check.py "$D"
```

Expect seven tests, run lengths `[55 52]` at 48 or above, zero complete prior blocks, `Decision: miss`, six joint wins for A and four for M. A separate implementation read the inputs, searched timing by FFT, rebuilt the block and pulse comparisons and checked all 224 sensor values (two sensors, two schedules, eight starts, seven comparisons). All agreed within 1e-10. This checks reproducibility on the same encounter.
