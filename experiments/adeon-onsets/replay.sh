#!/bin/sh
# Run in experiments/adeon-onsets with an empty external directory.
set -eu
D=${1:?Supply an empty directory outside this checkout}
mkdir -p "$D"
D=$(cd "$D" && pwd)
case "$D/" in "$(cd ../.. && pwd)/"*) echo 'Use external storage' >&2; exit 1;; esac
if [ -n "$(ls -A "$D")" ]; then echo 'Use an empty directory' >&2; exit 1; fi
export PYTHONDONTWRITEBYTECODE=1
python3 inventory.py "$D"
for file in hours files metadata; do cmp "$file.csv" "$D/$file.csv"; done
python3 hardware.py "$D"
python3 legacy.py "$D"
python3 verify.py synthetic
python3 recheck.py --selftest
for split in train test; do
    python3 fetch.py "$split" "$D" > "$D/$split.sha256"
    python3 acoustic.py "$split" "$D" 2
    if [ "$split" = train ]; then
        python3 calibration.py "$D" "$D"
        cmp calibration.csv "$D/calibration.csv"
    fi
    python3 forecast.py "$D" "$split" "$D"
    python3 verify.py "$split" "$D" "$D"
    python3 recheck.py "$D" "$D/$split-examples.csv" > "$D/$split-audit.csv"
done
cat "$D/train.sha256" "$D/test.sha256" | cmp audio.sha256 -
python3 model.py "$D"
python3 -I independent.py "$D/decisions.csv" > "$D/check.json"
python3 summarize.py "$D"
python3 followup.py "$D"
python3 inject.py "$D"
python3 sensitivity.py "$D"
python3 validate.py "$D"
