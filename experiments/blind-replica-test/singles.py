"""After opening the key: distinguish substitution and splitting on singles."""
import json
from pathlib import Path
import sys

pred = json.loads(Path(sys.argv[1]).read_bytes())
key = json.loads(Path(sys.argv[2]).read_bytes())
for name, v in key.items():
    if v['panel'] != 'single':
        continue
    a,b = pred[name]['filtered']
    t, peaks = v['direct'][0], pred[name]['keep']
    complete = len(t)==len(peaks) and all(abs(i-j)<=240 for i,j in zip(t,peaks))
    print(name, 'complete' if complete else 'other', 'AB' if a and b else
          'A' if a else 'B' if b else 'none')
