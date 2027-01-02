"""Replay the tool tests and compare both calibration methods with the saved report."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def run(*argv):
    return subprocess.check_output([sys.executable, '-IB', *argv], cwd=HERE, text=True)


if __name__ == '__main__':
    run('test_order.py')
    run('test_cli.py')
    print(run('oracle.py').strip())
    for name, status in [('compatible', 'possible'), ('conflict', 'impossible')]:
        data = json.loads(run('order.py', name + '.json'))
        if data['joint'] != status or any(x['status'] != 'possible' for x in data['cases']):
            raise ValueError(f'{name} result changed')
    print('two examples matched')
    saved = (HERE / 'pairs.txt').read_text()
    for name in ('pairs.py', 'eliminate.py'):
        if run(name) != saved:
            raise ValueError(f'{name} report changed')
    print('both methods matched pairs.txt')
