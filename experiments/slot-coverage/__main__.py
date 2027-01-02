"""Run from the repository root with python3 -I -B experiments/slot-coverage."""
import runpy
import sys


if len(sys.argv) not in (3, 4):
    raise SystemExit('python3 -I -B experiments/slot-coverage S19A.csv S01.csv [tools/]')
if not __debug__:
    raise SystemExit('Do not disable assertions')
for module in ('check', 'bridge_check', 'audit', 'across'):
    runpy.run_module(module, run_name='__main__')
