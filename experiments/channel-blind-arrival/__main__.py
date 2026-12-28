"""Run from the repository root. Only aggregate outputs are printed."""
import sys
from study import main

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("Use python3 -I -B experiments/channel-blind-arrival DATA")
main(sys.argv[1])
