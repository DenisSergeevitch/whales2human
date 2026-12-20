#!/bin/sh
# Offline replay. First obtain S08, the IPI workbook, labels and decoded S09 slices as in README.md.
set -eu
umask 077
if [ "$#" -ne 2 ]; then
    echo "Usage: sh experiments/midpoint/replay.sh INPUT_DIRECTORY NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
inputs=$1
out=$2
python_bin=${PYTHON:-python3}
entry=experiments/midpoint
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir "$out"
run_midpoint() {
    logfile=$1
    shift
    echo "Running $logfile"
    "$python_bin" -I -u "$entry" "$inputs" "$@" >"$out/$logfile.log"
}

"$python_bin" -I -S "$entry/case78.py" >"$out/case78.log"
"$python_bin" -I "$entry/prepare.py" "$inputs" >"$out/input.log"
run_midpoint checks --checks
run_midpoint array --test --audit --reach --out "$out"
run_midpoint reverse --source array --test --audit --reverse --out "$out"
run_midpoint literal --source ipi --test --literal --out "$out/literal"
run_midpoint calibration --calibration
run_midpoint labels --labels
run_midpoint controls --controls
run_midpoint nominal --source buoy --test --audit --out "$out"
run_midpoint nominal-second --source buoy --second --test --audit --out "$out"
run_midpoint nominal-paired --paired --test --out "$out"
run_midpoint nominal-extension --source buoy --extension --audit --out "$out"
run_midpoint buoy --source buoy --test --audit --effective --out "$out"
run_midpoint second --source buoy --second --test --audit --effective --out "$out"
run_midpoint extension --source buoy --extension --audit --effective --out "$out"
run_midpoint paired --paired --test --effective --out "$out"
run_midpoint blind --blind --out "$out"
run_midpoint witness --witness --out "$out"
run_midpoint geometry --geometry
run_midpoint bearing --bearing
run_midpoint angles --angles --out "$out"
"$python_bin" -I "$entry/sensitivity.py" "$out" >"$out/sensitivity.log"
"$python_bin" -I -S "$entry/bounds.py" "$out" >"$out/bounds.log"
echo "Finished. See the log and case files in $out"
