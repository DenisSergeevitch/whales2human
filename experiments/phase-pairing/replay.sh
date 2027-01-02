#!/usr/bin/env bash
set -euo pipefail
set -o noclobber
here=$(cd "$(dirname "$0")" && pwd)
base=https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/audio
for audio in SHRU_2018_0707_065929.flac SHRU_2018_0819_085057.flac; do
    if [[ ! -f "$audio" ]]; then
        curl --fail --location --silent --show-error --retry 3 --max-time 900 "$base/$audio" >"$audio.part"
        mv "$audio.part" "$audio"
    fi
done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_CACHE_DIR="$PWD/compiled"
py=(uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3
    --with soundfile==0.13.1 --with numba==0.61.2 python -IBW error)
for test in choice subsample; do
    "${py[@]}" "$here/$test.py" . >"$test.txt"
    cmp "$here/$test.txt" "$test.txt"
    echo "$test matches"
done
