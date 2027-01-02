# Reproduce the approaching-beat test

[Study](../../theories/failed/beat-collision.md) · [Initial plan](PLAN.md) · [Added waveform plan](AUDIO.md)

**Source.** Jörg Rychen and colleagues, ETH Zürich, [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [S09 credits](../../SOURCES.md#s09-whalesonic). Use @rskvazh's [T-2110 tables](../s09-wideband-rows/README.md) and @Serouce's [T-4664](../third-buoy/README.md) byte-range reader, slice map and earlier gap list. We reanalyzed dates, samples, directions, levels, buoy positions and partner peaks, then filtered 32 seconds of four-channel sound. No recordings are included.

## Replay

Python 3.12.3, NumPy 2.6.0 and SciPy 1.17.1. From the repository root set D to an empty writable directory outside the repository. The first three calculations run offline. The fourth reads ranges from two public ETH HDF5 objects. Omit --fetch to use an existing cache. No manual matching.

```sh
set -e
d=experiments/beat-collision
sha256sum -c "$d/inputs.sha256"
sha256sum -c "$d/replay.sha256"
for name in forecast other recount
do
  python3 -I "$d/$name.py" > "$D/$name.txt"
  diff -u "$d/$name.txt" "$D/$name.txt"
done
python3 -I "$d/audio.py" "$D" --fetch > "$D/log.txt"
tail -n +5 "$D/log.txt" > "$D/audio.txt"
diff -u "$d/audio.txt" "$D/audio.txt"
python3 -I "$d/verify_audio.py" "$D" > "$D/verify_audio.txt"
diff -u "$d/verify_audio.txt" "$D/verify_audio.txt"
```

With a cache and no --fetch, compare log.txt directly to audio.txt. Expect empty diffs apart from possible last-place floating point differences. The archive SHA-256 values in slices.csv agree with the [provider catalog](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/SHA256SUMS.txt) (SHA-256 d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699). Only the needed ranges were fetched. The reader checks the HDF5 chunks. [Block hashes](blocks.sha256) pin exactly the decoded samples used. A downloaded fragment cannot verify the entire archive hash.

## Outputs

- [forecast](forecast.txt) gives the original 19-date screen and seven test dates. B_times counts distinct decisions. A_late refers to the first A mark after the decision. End counts last B marks.
- [other](other.txt) counts distinct B gaps. The number after a buoy letter is the number of eligible four-point matches, followed for a unique match by midpoint, early and late hit indicators. The named A track need not be buoy A.
- [audio](audio.txt) shows planned controls and timing. Window lengths, shifts, lags from A and nearest listed mark distances are in samples. Tau and direction distances are in ms. The printed anchor error is a sample count.
- [recount](recount.txt) and [verify_audio](verify_audio.txt) are separate implementations by the same agent. Instead of the event scan and BFGS, the first enumerates ordered tracks and fits by Newton steps. The second reconstructs the four transfers, checks direction using FFT correlation against the direct calculation, and checks prior overlap at 16 kHz. A failed assertion stops replay. The per-date constant model, omission of track ends, phase of additional peaks in the intervals, local energy peak audit and wider control scan were added after scoring. No new encounter is claimed.
