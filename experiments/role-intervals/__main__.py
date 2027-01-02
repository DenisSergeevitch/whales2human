import sys
import analysis
import check

if not __debug__ or len(sys.argv) not in (2, 3):
    raise SystemExit('python3 -I -B experiments/role-intervals S19A.csv [tools/]')
check.tiny()
analysis.main(*sys.argv[1:])
