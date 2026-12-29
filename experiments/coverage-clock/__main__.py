"""Run with python3 -I -B experiments/coverage-clock S19A.csv clall.txt."""
import sys
from clock_study import main


if not __debug__:
    raise SystemExit('Do not disable assertions')
main(sys.argv[1:])
