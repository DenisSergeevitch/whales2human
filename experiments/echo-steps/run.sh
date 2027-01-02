#!/bin/sh
# Every command of this test, in order: sh run.sh SETS    (SETS: an empty folder outside of the repository, some 5 GB)
# Needs numpy, scipy, numba, soundfile and numcodecs. About 100 GB of public recordings pass through, one at a time; four processes, two hours.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1

# before the plan was public: which sound, by older tables alone
# $P choose.py hours hours.csv; $P choose.py calls stretches.csv; $P choose.py lot lot.csv
# and the rehearsal on known sound
# $P read_steps.py hours known_recordings.csv ... (the rows with "rehearsal"), then the steps below, known.txt and power.txt:  $P power_steps.py known 120

# after it
$P read_steps.py hours hours.csv "$S/new" 4
$P read_steps.py calls stretches.csv "$S/new" 4
# these stretches held no call, so there is a second list (plan.md, note of 27 December):  $P choose_calls.py stretches2.csv
$P read_steps.py calls stretches2.csv "$S/new" 4
$P read_steps.py hours lot.csv "$S/lot" 4
$P read_steps.py tables "$S/new" new
$P read_steps.py tables "$S/lot" lot
$P places.py ../two-numbers/two_numbers.py new/whales.csv new/courses.csv "$S"/new/p_*.pkl
$P places.py ../two-numbers/two_numbers.py minutes new/ground_minutes.csv "$S"/new/p_*.pkl
$P places.py ../two-numbers/beside.py new/beside.csv "$S"/new/p_*.pkl
$P places.py ../rocky-islands/who_counts.py new/whales.csv new/ground_minutes.csv new/beside.csv new/counted.csv

# the weather only after the tables above are public
$P ../echo-and-waves/weather.py new/weather_in.csv new/weather.csv
$P count_steps.py new new/counted.csv > count.txt
$P recount_steps.py new new/counted.csv > recount.txt
$P count_steps.py lot lot > lot.txt
