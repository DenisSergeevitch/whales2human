#!/bin/sh
# Every command of this test, in order: sh run.sh SETS    (SETS: an empty folder outside of the repository, about 1 GB)
# Needs numpy, scipy, numba, soundfile and numcodecs. About 70 GB of public recordings pass through, one at a time; four processes, about three hours.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; E=../echo-steps; T=${2:-new}

# before the plan was public: which sound, by older tables and lists of files alone
# $P choose4.py atlantic atlantic.csv; $P choose4.py islands islands.csv

# after it
$P read4.py atlantic ${A:-atlantic.csv} "$S/sound" 4
$P read4.py islands ${I:-islands.csv} "$S/sound" 4
$P read4.py tables "$S/sound" "$T"
for v in first new; do                                      # the two numbers of the ground, by the programs of T-3821 and T-3987
  $P $E/places.py ../two-numbers/two_numbers.py "$S/$v-whales.csv" "$S/$v-courses.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../two-numbers/two_numbers.py minutes "$S/$v-minutes.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../two-numbers/beside.py "$S/$v-beside.csv" "$S/sound/ground-$v"/p_*.pkl
  $P $E/places.py ../rocky-islands/who_counts.py "$S/$v-whales.csv" "$S/$v-minutes.csv" "$S/$v-beside.csv" "$T/ground-$v.csv"
done

# the weather only after the tables above are public
if [ -n "$WEATHER" ]; then
  $P ../echo-and-waves/weather.py "$T/weather_in.csv" "$T/weather.csv"
  $P count4.py "$T" > "$T/count.txt"
  $P recount4.py "$T" > "$T/recount.txt"
fi
