#!/bin/sh
set -eu
[ "$#" -eq 2 ] || { echo 'Usage: ./replay.sh ABSOLUTE_INPUT_DIRECTORY ABSOLUTE_OUTPUT_DIRECTORY' >&2; exit 2; }
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
I=$(CDPATH= cd -- "$1" && pwd)
mkdir -p "$2"
O=$(CDPATH= cd -- "$2" && pwd)
export OPENBLAS_NUM_THREADS=1
(cd "$I" && sha256sum -c "$HERE/inputs.sha256")
for mode in primary native; do
 python3 -B "$HERE/assay.py" "$I/Results.xlsx" "$I" "$mode" > "$O/assay-$mode.json"; test -s "$O/assay-$mode.json"
 python3 -B "$HERE/completion.py" "$I/Results.xlsx" "$I" "$mode" > "$O/completion-$mode.json"; test -s "$O/completion-$mode.json"
done
cmp "$O/assay-primary.json" "$O/assay-native.json"; cmp "$O/completion-primary.json" "$O/completion-native.json"
python3 -B "$HERE/independent.py" "$I/Results.xlsx" "$I" > "$O/independent.json"
python3 -B "$HERE/adverse.py" "$I/Results.xlsx" "$I" > "$O/adverse.json"
python3 -B "$HERE/check_result.py" "$O"
(cd "$O" && sha256sum -c "$HERE/expected.sha256")
python3 -B "$HERE/regional_rival.py" "$HERE" "$I/Results.xlsx" "$I" "$HERE/../regional_rhythm.py" > "$O/regional-rival.json"
python3 -B "$HERE/independent_rival.py" "$HERE" "$I" "$O/regional-rival.json"
(cd "$O" && sha256sum -c "$HERE/regional.sha256")
python3 -B "$HERE/tempo_exact.py" "$HERE" "$I" > "$O/tempo.json"
(cd "$O" && sha256sum -c "$HERE/tempo.sha256")
