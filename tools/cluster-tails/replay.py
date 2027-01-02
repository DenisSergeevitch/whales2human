"""Offline check. Use Python with NumPy from the repository root."""
from pathlib import Path
import subprocess
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from horizons import compute, table
from compare import compare


if __name__ == '__main__':
    for name in ('test_exact.py', 'test_cli.py'):
        subprocess.run([sys.executable, '-IB', HERE / name], check=True)
    results = compute()
    if table(results) != (HERE / 'summary.txt').read_text():
        raise ValueError('exact table changed')
    compare(results)
    # Verify that the public CSV adapter and CLI agree with direct calculation.
    import json
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'sample.csv'
        with path.open('wb') as out:
            subprocess.run([sys.executable, '-IB', HERE / 'weeks.py', 'entrance', '35'],
                           check=True, stdout=out)
        data = json.loads(subprocess.check_output(
            [sys.executable, '-IB', HERE / 'audit.py', path, '--margin', '1/25', '--json']))
        if data['lower']['probability'] != str(results['entrance', 35].lower.probability):
            raise ValueError('CSV handoff changed')
    print('summary and command handoff agree')
