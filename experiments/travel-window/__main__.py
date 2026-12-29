"""Use python3 -I -B experiments/travel-window T4006_ROOT."""
import sys
import artificial
from audit import main


if not __debug__ or len(sys.argv) not in (2,3):
    raise SystemExit('Use python3 -I -B experiments/travel-window T4006_ROOT [NAVIGATION]')
artificial.run()
main(*sys.argv[1:])
