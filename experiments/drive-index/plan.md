# What happened to the four Norway test signals?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**What we already know.** [T-3142](../key-search/README.md) found a
two-entry discrepancy on 27 November 2023. Buoy pressure at starts
78 and 79 matched drive voltages under 80 and 81. Neither of the
last two starts matched any of the 180 references. [T-4581](../layered-clock/README.md)
recovered the discrepancy and found three unmatched file endings
on 12 January 2024. We know both results. We have inspected archive
headers, schedules, a sample of positions and the public code and
notebooks. We have not inspected any new waveform values for this test.

## A mechanism in the released processing record

These are retrospective findings. At [ETH revision 52b72dc](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/tree/52b72dc2d0946e02df069be6896e6f6a3802283e)
the [November notebook](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/data_consolidation/excursions/2023-11-27--21.ipynb)
logs six signals. The first two precede the four field times. The
notebook drops the first two tracks without the corresponding cut
to the signal list. Both [writers](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/src/whalesonic/consolidate/excursion/excursion.py)
zip signals and tracks, dating signals by track. Replay that list
operation on the logged times. Verify the joins in both writers,
including the possibility of a different order or a second filter.
The [January validation](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/validation/V1_TransmissionExperiments.ipynb)
uses the first 16 grid transmissions at each site and identifies
the last as a bucket synchronization on the boat.

## A prospective test with signals close to the speaker

The [reader](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/src/whalesonic/consolidate/excursion/read_tdms.py)
describes four hydrophones about a metre from the speaker. Do the
**input** voltages under 80 and 81 contain a delayed response that
also matches the **remote pressure** at 78 and 79? All five source
channels share the export step. Agreement with the drive alone
cannot identify a broadcast or establish a path through water.

Use [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
Rychen et al., ETH Zürich, CC BY 4.0. Index the 180 emissions in
zero-based UTC order, preserving key strings. Inspect 78–81 and
the first, sixteenth and last slots of each January grid file
(129, 144, 145, 146, 161, 162, 163, 178, 179). The six grid
positions are positive controls. The three bucket events are
controls for coupling to the remote buoys, even if the near
inputs received sound. Dates and positions are reused. Check
the local recording copy against emissions.hdf5 for all five
voltages. Stop on disagreement. Report flat, repeated and
missing channels, without replacing slots. Use every Top pressure
channel on A, B, C and D. Exclude no buoy by looking at its score.

* Read seconds [7,8.25) of each signal, 100 kHz, filter each cut
  separately with fourth-order Butterworth 3–22 kHz SOS and default
  zero-phase filtering in double precision. Follow T-4581 in using
  absolute normalized correlation after subtracting each window
  mean, first maximum on ties. A flat signal fails. Use two
  templates [7.03,7.13) and [7.20,7.30) at the transmitter.
* Match each drive to each same-slot input at integer lags
  −20…400 samples. A useful input has both peaks ≥0.15,
  lag 120…235 in both and lag change ≤10. This bracket allows
  0.37–2.06 m beyond the nominal 95-sample converter delay.
  Test for instantaneous copies and converter-only paths by
  retaining the full search. Reject exact waveform duplicates
  of the drive. Count exact duplicates among inputs only once.
  A control at +137 ms must fail the same two-window test.
* Match every November input directly to every November Top cut
  and each January input to its own scheduled Top cuts. Compare
  drive-to-Top too. Use no range score to choose the peak. Search
  −10…650 ms in each window and require both maxima ≥0.15.
  For an input add its drive-to-input lag to the measured
  input-to-Top lag. Require each resulting delay within 8 ms
  of the scheduled straight-line time (speaker and buoy x, y,
  depth at second 7, 1469.1 m/s, plus 950 µs). Test +137 ms by
  translating the search and the expected time together.
* A remote match requires the **same two or more useful inputs**
  supporting each of at least three buoys. Also require each
  contributing input's two corrected delays within 1 ms of the
  two matched drive-to-Top delays on those buoys. Report input-only
  matches without this last demand separately. The primary test
  requires a matched drive on the same buoys. List raw remote
  matches before the geometry gate to retain competing assignments.

**Prediction.** At least four of six positive controls pass, covering
all three grids. Neither temporal nor bucket controls pass. Exactly
two cells pass in the four-by-four November input-slot by receiver-time
table, 80→78 and 81→79. Report the other cells, removing each buoy
and relaxing proximity to one useful input as descriptive checks.
Failure of coverage or a positive or negative control leaves the
acoustic interpretation unresolved. A different table with working
controls refutes the pattern. A failure of the new input test does
not erase the earlier voltage results.

Two analysts or implementations must check the list operation,
delay peaks and outcome counts. Preserve digests of decoded cuts
and instructions for local replay. No claim of recovering the
unpublished raw files, no changes to released labels or biological
conclusions. Neither coincidence nor a close-channel signal alone
establishes physical transmission. The traces cannot rule out
electronic coupling, repeated playback or a different build.
