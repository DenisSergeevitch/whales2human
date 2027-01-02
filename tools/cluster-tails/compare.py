"""Compare exact and independently reconstructed masses and earlier finite draws."""
import csv
from io import StringIO
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from weeks import PARENT


def compare(results):
    checker = Path(__file__).resolve().with_name('check_fft.py')
    other = subprocess.check_output([sys.executable, '-IB', checker], text=True)
    seen = set()
    for row in csv.DictReader(StringIO(other)):
        key = (row['panel'], int(row['seconds']))
        if key in seen:
            raise ValueError('duplicate FFT result')
        seen.add(key)
        r = results[key]
        for name in ('lower', 'upper'):
            exact = getattr(r, name)
            for suffix, num in [('', exact.inclusive), ('_equal', exact.equal)]:
                approx = float(row[name + suffix])
                if not abs(approx - num/exact.total) <= 1e-9:
                    raise ValueError(f'FFT comparison failed: {key} {name}{suffix}')
    if set(results) != seen:
        raise ValueError('incomplete second check')

    # The finite replay stored only the lower tail frequency.
    earlier = {}
    for line in (PARENT / 'precision.txt').read_text().splitlines():
        if line in ('entrance', 'interior'):
            panel = line
        elif len(line.split()) == 5 and line.split()[0].isdigit():
            t, _, _, _, value = line.split()
            earlier[panel, int(t)] = float(value)
    if set(results) != set(earlier):
        raise ValueError('incomplete historical comparison')
    delta = {k: abs(float(r.lower.probability) - earlier[k]) for k, r in results.items()}
    key = max(delta, key=delta.get)
    print('48 inclusive and 48 boundary masses matched within 1e-9')
    print('largest absolute difference from saved lower frequencies',
          *key, f'{delta[key]:.7f}')
