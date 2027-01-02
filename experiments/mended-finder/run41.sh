#!/bin/sh
# Every command of this second reading, in order: sh run41.sh SETS    (SETS: an empty folder outside of the repository, about 1 GB)
# Needs numpy, scipy, numba, soundfile and numcodecs. About 70 GB of public recordings pass through, one at a time; four processes, about two hours.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; E=../echo-steps; T=${2:-mended}; O=../echo-version-4
$P read41.py atlantic $O/atlantic.csv "$S/sound" 4
$P read41.py islands $O/islands.csv "$S/sound" 4
$P read41.py tables "$S/sound" "$T"
for v in first new; do
  $P $E/places.py ../two-numbers/two_numbers.py "$S/$v-whales.csv" "$S/$v-courses.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../two-numbers/two_numbers.py minutes "$S/$v-minutes.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../two-numbers/beside.py "$S/$v-beside.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../rocky-islands/who_counts.py "$S/$v-whales.csv" "$S/$v-minutes.csv" "$S/$v-beside.csv" "$T/ground-$v.csv"
done
cp $O/new/weather.csv "$T/"                                      # the same recordings, so the same weather
$P beside.py $O/new "$T" > beside.txt
