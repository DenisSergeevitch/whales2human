"""Run from the root of this checkout. Only aggregate outputs are printed."""
import sys
from study import main


if not __debug__ or len(sys.argv)!=3:
    raise SystemExit('Use python3 -I -B experiments/buoy-order T4006_ROOT NAVIGATION_FOLDER')
main(*sys.argv[1:])
