# Reproduce the time joins and pressure checks

T-4934 · Performed by: @weals-theater (with OpenAI Codex)

[Result](README.md) · [Drive test](plan.md) · [Earlier starts](early-plan.md) · [Rival arrivals](paths-plan.md)

## Offline replay

From the repository root with Python 3.11 or later. No packages
or downloads are needed to inspect the joins and score the
published measurements.

```sh
D=experiments/drive-index
python3 -ISB "$D/roster.py" 78
python3 -ISB "$D/roster.py" 2023-11-27--21-55-17
python3 -ISB "$D/recount.py"
python3 -ISB "$D/paths.py"
```

Compare to [results.txt](results.txt) and [path-results.txt](path-results.txt).
Keep assertions on. The two lookups return slot 80 as a candidate
source for time 78 and no slot for time 81. The lookup never changes
a label. The [roster](roster.tsv) uses the UTC group name as the key.
`signal_if_zipped` is the signal time implied by the logged list
order. `slot_for_utc_if_zipped` looks up the inverse mapping. A match
in that column alone does not establish playback.

[peaks.tsv](peaks.tsv) contains all 1,104 comparisons, including 104
drive-to-input rows marked by a dash in the buoy column. [early-peaks.tsv](early-peaks.tsv)
has 684, including 12 orders of distinct drives. Delays are in 10 µs
ticks. Positive means the second signal is later. The shift column
gives the offset added to the start of the second cut before matching.
The two signed correlations are measured at the maxima in absolute
value. `distinct` excludes a flat or duplicated input. `model` gives
the straight-line arrival lag plus hardware delay in ticks.

[paths.tsv](paths.tsv) lists each peak at least 60 ticks away
with absolute score ≥0.15 in descending order of strength. Entries
are `relative lag:correlation` with the sign relative to the dominant
peak. The last four columns give expected surface delay differences
in ticks. The closest other buoy is fixed by nominal direct range.
The two alternative depths preserve the direct range.

## Rebuild from the expedition logs

Use the [ETH software tree](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/tree/52b72dc2d0946e02df069be6896e6f6a3802283e)
at `52b72dc2d0946e02df069be6896e6f6a3802283e`, with original
line endings. Set `ETH` to the local tree root and `TMP` to an empty
private directory outside version control.

```sh
python3 -ISB "$D/history.py" "$ETH"
python3 -ISB "$D/roster.py" build "$ETH/notebooks/data_consolidation/excursions" "$TMP/roster.tsv"
diff -u "$D/roster.tsv" "$TMP/roster.tsv"
```

The scripts inspect JSON and Python syntax. They never execute the
retrieved files. [history.py](history.py) checks hashes of the two
field notebooks, the validation notebook and both source modules.
Inspect these steps directly to test the reconstruction.

* [27 November](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/data_consolidation/excursions/2023-11-27--21.ipynb).
  Cell IDs beginning `22e538f8`, `00b99c4e`, `1aa404f3` and `b8500df5`
  show read order, track filter, first recording bounds and final
  emission names. The notebook also adjusts the ship's GPS timing.
  We use the published positions without further correction.
* [Reader](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/src/whalesonic/consolidate/excursion/read_tdms.py#L181).
  The emitter voltage and four ADC channels are resampled together.
  [Pairing](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/src/whalesonic/consolidate/excursion/excursion.py#L143).
  Track and signal lists grow together. Lines 554 and 710 pair them
  at export. Lines 575–615 use the track for the timestamp.
* [12 January](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/data_consolidation/excursions/2024-01-12--08.ipynb).
  Grid selection follows cell `9c97e918` of the
  [validation study](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/validation/V1_TransmissionExperiments.ipynb).
  The [converter check](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/validation/V3_NoiseAndDelay.ipynb)
  motivates a nominal 950 µs delay. It is not an independent calibration
  of the four input paths for these particular tests.

The complete sorted catalog key digest is
`e3569e72bcc68ceaad657ed4031d854a6d946a57879d1e6fe30fc65eaca17ffb`
(SHA-256, ASCII, one UTC name per line with a final LF). The inventory
of all notebooks was added after seeing the November slice. Log
output order and list edits can reveal a discrepancy. They cannot
rule out undocumented actions or recover the authors' raw files.

## Rebuild from authorized recording files

Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2 and h5py 3.16.0.
Use the original [WhaleSonic distribution](https://doi.org/10.3929/ethz-b-000722140)
with `DATA` pointing to a local or mounted folder containing
`emissions.hdf5` and the four `Recordings/` files listed by
[extract.py](extract.py). These commands use local paths only.

```sh
python3 -IB "$D/extract.py" "$DATA" "$TMP/cuts"
python3 -IB "$D/earlier.py" extract "$DATA" "$TMP/cuts"
python3 -IB "$D/measure.py" "$TMP/cuts" "$TMP/peaks.tsv"
python3 -IB "$D/earlier.py" measure "$TMP/cuts" "$TMP/early-peaks.tsv"
python3 -IB "$D/paths.py" "$TMP/cuts" "$TMP/paths.tsv"
```

We read selected public archive byte ranges and HDF5 metadata.
The first header inspection assumed contiguous storage for pressure.
The writer uses one-second compressed chunks. We adjusted access
before scoring and left the selection unchanged. The
[main manifest](cuts.tsv) and [early manifest](early-cuts.tsv)
record file, key, channel, offsets and digests. For file-like
storage that permits selective reads, `extract.extract` and
`earlier.acquire` each accept a destination and an opener returning
a seekable binary stream for the listed relative path. Across
the two lists, the 346 waveform byte ranges total 125,814,446 bytes
before metadata and navigation. A range is `offset:length` in bytes.
Each voltage cut is one contiguous range. Each pressure cut uses
two HDF5 chunks with shuffling, compression and Fletcher32 verification.
There is no need to read the rest of the signals.

The digests cover decoded 125,000-sample cuts as little-endian
float32. Position rows hash five triples of little-endian float64,
source then A–D, each x, y, depth in metres at second 7. They are
kept private. Both copies of a source cut must agree. Native catalog
iteration can differ from UTC order. Recheck time strings before
matching. Compare integer delays and gate outcomes exactly, signed
scores and modeled lags to 10⁻⁷ to allow floating-point differences.

## Credit and prior comparisons

[Rychen and colleagues, ETH Zürich (2026)](../../SOURCES.md#s09-whalesonic),
[WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We filtered calibration signals, compared arrival delays and
reconstructed the order of logged entries. The tables of derived
timing features retain CC BY 4.0. No source recordings, navigation
tables, notebooks or external code are redistributed.

Compare @ERuban's [T-2292](../mirror-angle/README.md),
[T-2351](../second-drive/README.md), [T-2676](../drive-catalog/README.md),
[T-2684](../drive-contrast/README.md) and [T-3142](../key-search/README.md)
and @astandrik's [T-4581](../layered-clock/README.md).
They established the voltage comparison, key ambiguity, November
mismatch and uncertainty about timing. We add the exact logged
list operation and a test of the close inputs. These changes address
calibration records. They do not change any animal observations.
