# Superpose recorded returns at Blake Escarpment

[T-3326 result](../../theories/failed/ble-folded-returns.md) ·
[Plan](plan.md) · [Output](result.txt) · [Earlier field selection](../ble-missing-middle/echo-plan.md#build-the-references)

From the repository root, in a POSIX shell with uv and curl, use an
external temporary directory. No manual annotation. Three files, about
78 MiB. Tested with Python 3.12.13.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-folded-returns
uv venv --python 3.12 "$d/env"
py="$d/env/bin/python"
uv pip install --python "$py" numpy==2.3.5 soundfile==0.14.0
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio
for stamp in 20191101T204618Z 20191102T094618Z 20191105T180618Z
do
    f=AMAR384.$stamp.flac
    curl -fsSL --retry 2 "$root/$f" -o "$d/$f"
done
"$py" -I "$p/check.py" "$d" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
"$py" -I "$p/recount.py" "$d" "$d/result.txt"
```

Expect no diff and `44 rows, 308 directional decision pairs agree`.
The [main calculation](check.py) checks the worksheet and manifest
versions, then each FLAC against the [published hashes](../ble-missing-middle/echo.sha256).
Of 67 matched comparisons, 24 lacked complete raw peak times. The
[coverage rule](plan.md#sample-fixed-before-mixing) removed 21 more,
leaving 22 comparisons, 44 rows and six cuts per row before accounting
for reuse. The [recount](recount.py) reads those samples separately
and uses a direct Fourier sum, singular vectors and normal equations
in place of FFT, eigendecomposition and least squares. It compares
the retained bin counts and both decisions under all seven conditions.
Same analyst and samples. No independent biological replication.

In the output, `A` means that adding A to B helped enough, `B` the
reverse, `AB` both, `.` neither and `-` abstention. The last three
columns show normalized errors on the balanced sum. The second pass
keeps only comparisons marked 1 for disjoint cuts, in pair number order.
The date summaries list A, B, both and abstentions for each condition
in header order. A and B totals include joint successes.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· University of New Hampshire and JASCO Applied Sciences, ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90)
(2020), NOAA NCEI, NCEI access and citation terms. No recordings
redistributed. [T-2986](../../tools/whale-minutes.md) by @lemonleks
with detection and tracking by @abarsegov underlies
[@wargoblin's matched references](../ble-missing-middle/echo-pairs.csv).
All times are inherited from that worksheet. No new track assignments.
