# Do the seven measured delays help match the sounds?

**Exploratory appendix.** The [planned phase comparison](seven-repetition-plan.md) missed its thresholds. A short power spectrum looked promising afterward. This reuses the same seven positions on both recorders in one event on 20 May 2018, from the Dominica Sperm Whale Project and Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings).

Start 3 ms after each early (D) and late (L) peak. Take 240 samples at 60 kHz, apply a symmetric Hann window and keep bins 9–68 of a 256-point transform. Center log power across bins, scale to unit norm and average the two recorder vectors. Their dot product averages all four D-to-L comparisons.

* **Order.** Match the seven fixed L clips to the seven D clips. The observed mean ranks 2 of 5,040. Swapping the last two wins. Only one pair is mutually closest. Gain over the mean across orders is .03615716.
* **Timing.** Keep each position in its own recording context. Reassign the seven D-to-L delays, moving the two recorder delays together. Cut fresh L clips and recompute the gain each time. The measured delays rank first, .01641303 above the mean gain. Starting the L clips just 1 ms earlier or later gives ranks 3,818 and 4,936. Ties within 1e−12 count against the measured assignment.

**Can earlier sound alone do this?** Choose substitute peaks around a common delay after D by largest absolute deviation from the local mean. Search both recorders within ±2 ms, then B within ±12.5 ms with A within ±2 ms of either the common delay or B’s chosen delay. Sweep every whole-sample anchor that keeps searches after the D clip and all recuts within 49 ms of D, before the selected L peaks. Among 513 distinct sets, 46 match or beat order rank 2. Five reach timing rank 50 or better. The best timing rank is 14 and the largest excess .00944734.

Continuing sound can preserve order. Choosing peaks from the waveform can favor precise centering. Allowing every order its best common start among −21, −1, 3 and 24 ms gives eight orders as favorable as observed. Using every integer start from −21 through 24 gives 88. These dependent comparisons cannot establish an echo or a reply. A new encounter should test the same offset before examining other windows.

## Replay

Set `S04` to the directory holding the .xls and .flac files for sw140a_Coda_15 and sw140b_Coda_19 and `FLAC` to the decoder executable. Tested with Python 3.13, NumPy 2.5.5 and FLAC 1.5.0. The [script](seven_delay.py) checks the [reader](seven_repetition.py) and reuses its verified inputs and peak selection.

```sh
python3 -I -B experiments/seven_delay.py "$S04" --decoder "$FLAC"
```
