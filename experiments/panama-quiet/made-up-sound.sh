#!/bin/sh
# Trial of the listening on invented clips, 20 sets of each case. Writes the lines of made-up-sound.txt.
#   sh made-up-sound.sh FOLDER SCRATCH      SCRATCH: a folder that does not exist yet; about 60 subfolders are made in it
# Set PY to the Python that has numpy and scipy. Takes about 20 minutes on one core.
PY=${PY:-python3}
here=$(cd "$(dirname "$0")" && pwd)
mkdir "$2" || exit 1
for n in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  for c in complete lost quiet; do
    "$PY" -I "$here/fake.py" "$1" "$2/$c-$n" "$c" "$n" > /dev/null
    echo "$c $n | $("$PY" -I "$here/sound.py" score "$2/$c-$n" 2>&1 | grep -E '^(5 to 30|0 to 5)' | sed -E 's/.*due ([0-9.]+).*listed: ([0-9]+), .*: ([0-9]+)$/due \1 unlisted \2 from there \3/' | tr '\n' ';')"
    rm -f "$2/$c-$n"/clips/2015_01_29_*.mat
  done
done
