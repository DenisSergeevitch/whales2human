# T-2877 audit and reproduction

Rychen and colleagues, ETH Zurich, [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), CC BY 4.0. The seven-channel detector in [protocol.py](protocol.py) adapts @gulldan's [T-2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) to retain all aligned cuts and both delays. No third-party tracks or identities enter the calculation. The snapshot was chosen after seeing outcomes.

## Quick audit

Run `python3 -I check.py` here with Python 3.11 or later. This checks the published numbers, file keys and the presence and timing of the late segments. It does not read audio.

* [files.csv](files.csv) lists 119 files in processing order with SHA-256 from the archive's SHA256SUMS.txt. The ten entries with geometry 0 lacked delay tables in the frozen run. Their candidate trains enter the screen but do not enter the matched set. Replaying the historical analysis discards geometry newly extracted for those files.
* [margins.csv](margins.csv) names each pair by FLAC and two zero-based train indices within its extraction. The key is pair plus axis. The array is A or B. Axis 0 is receiver 2 minus 1, axis 1 is 3 minus 1 within that array. Epoch is the Unix time in seconds of the minute centre. Add mid_s for the fitted crossing or control centre, then decision_s for the chosen short decision. The 174 unresolved decisions were eligible for late evidence. Only 144 received it. There are 724 distinct pairs across 75 files and 141 updated pairs across 46 files.
* [crossings.csv](crossings.csv) contains both tracks for each fitted comparison and all accepted late segments, including unused matches. Branch 0 means train i and branch 1 means j. Phase track gives the full source train. Numeric phases identify 30-second windows starting 30, 60 or 90 seconds after the comparison centre. Each click has its own source file, zero-based train and click indices, corrected arrival time (epoch plus offset_s) and delays d0_ms and d1_ms. Times use archive clock corrections. The earlier template uses relative times from -24 inclusive to -1 exclusive. The short continuation uses times greater than 1 through the chosen decision, capped at 24.
* [windows.csv](windows.csv) includes empty bins. Applied means the decision was unresolved and at least one branch contributed. Count distinct comparisons, not votes.
* [curves.csv](curves.csv) gives the two source segments for each separate training or testing link, with the bin start measured from the last earlier click. dt_s is the mean horizon of selected later clicks. File and train identifiers are local to this extraction.

## Rebuild from sound

Use a fresh cache and results directory outside the repository. The archive inputs are BottomHydrophones/bottom_hydrophones.yaml and the listed files under BottomHydrophones/flac. Set CACHE, RESULTS, META and FLAC_DIR in your shell. Run the extraction in batches if storage is limited. Each call checks the input digests. Replay needs all 119 extracted arrays. The detector stores only derived data in the persistent cache.

```sh
while IFS=, read -r file digest geometry; do
    [ "$file" = file ] && continue
    python3 -I -B extract.py "$CACHE" "$META" "$FLAC_DIR/$file" || exit 1
done < files.csv
python3 -I -B replay.py "$CACHE" "$RESULTS"
for name in curves margins windows crossings; do
    diff -q "$name.csv" "$RESULTS/$name.csv"
done
```

Tested on CPU, Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.16.0, SoundFile 0.14.0, PyYAML 6.0.5. Floating-point results may differ on other builds. [extract.py](extract.py) and protocol.py detect and align the clicks. [replay.py](replay.py) selects pairs, refits the three risk models, computes candidate links and trains both curve networks on the other dates. It reads no published scores. It reports 2,297 trains, 2,287 with delays, 2,085 candidate pairs, 1,209 tested axes, 174 unresolved decisions and 1,249 curve links with 4,636 views.

For this revision we reran selection and training from the frozen 119 sets of acoustic features and their available geometry. Every original score and flag matched at the published precision. We also repeated extraction from nine raw recordings in 2023 (UTC file starts on 26 November at 11:30, 11:40 and 12:20, 27 November at 21:40 and 21:50, 21 December at 12:00 and 28 December at 17:10, 17:40 and 18:00). All nine feature archives and the three available delay tables matched byte for byte. None of these nine files supplied a fitted crossing. We did not re-extract the other 110 files. All 119 digests are archive references.

## Refit without downloading WhaleSonic

From this directory run `python3 -I -B refit.py` with NumPy and CPU PyTorch as above. No sound, cache, external host or model weights are needed. [network.py](network.py) contains the unchanged training rule shared with the full replay. The tables are our derived numerical summaries of S09, Rychen et al., ETH Zurich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The transformation averages normalized lag profiles from short blocks of aligned clicks. It retains neither waveforms nor phases.

* The 12 bank CSVs contain 6,175 distinct vectors. Each id indexes 109 consecutive lag bins in the order used in [replay.py](replay.py). Values are printed to nine significant digits for float32 round trips. Repeated vectors share one id.
* [training.csv](training.csv) lists 4,636 views in training order. The zero-based link indexes a data row of curves.csv for the file, train, array, time and bin. Input columns are the 109 values of prior, then axis, receiver (0 for reference, 1 for the other receiver), site (1 for B), median delay in ms divided by 180, slope in ms/s times 10 clipped to [-3,3], residual standard deviation capped at 3 ms, span in seconds divided by 30 and mean horizon in seconds divided by 120. Target indexes the opposite receiver's late vector.
* [updates.csv](updates.csv) gives 401 accepted branch links for the 144 updated (pair, axis) keys in margins.csv. Each row names the late file and train and carries four earlier views. Suffixes are earlier branch and receiver. Both targets are in opposite-receiver scoring order. The horizon is shared across the four views. For each receiver take the dot product of the difference of the two predicted profiles with its target. Average receivers, halve and reverse sign for branch 1. Sum branch votes within each nonempty start_s window and average those windows before adding the short margin.

The refit holds out whole dates. It uses the published short margins and fixed late links, so it checks the contribution of the learned update conditional on selection. Learned scores are used only for comparison after fitting. The full replay from sound remains the check on selection and linking. On our CPU the largest absolute margin difference was below 9e-9. Both networks disagreed with the guard axis on 21 of 144 updated rows with zero sign changes. The executable allows 1e-5 absolute error for floating-point differences.

The full replay command above also regenerates training.csv, updates.csv and bank-*.csv. Compare these with the same names under RESULTS.
