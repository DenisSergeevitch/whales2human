"""Change only the generating tap spacing, never the estimator."""
import csv
from pathlib import Path
import sys
from types import FunctionType

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import align
from align import parent


def generate(donors,h):
    def synthesize(patch,weights):
        return sum(parent.shift(patch,i*h)*taps for i,taps in enumerate(weights.T))
    # Give the original scene generator a private namespace. Its random
    # sequence is identical, and the original filter remains in the scorer.
    fn = parent.paired_scenes
    source = FunctionType(fn.__code__,dict(fn.__globals__,filter_window=synthesize))
    panels = {'fixed':{},'drift':{}}
    for panel,a,b,case in source(donors):
        panels[panel][a,b] = align.evaluate(case)
    return panels


def main(directory,manifest):
    if align.hashlib.sha256(manifest.read_bytes()).hexdigest()!=align.MANIFEST:
        raise ValueError('manifest')
    donors,_,_ = parent.inventory(directory,manifest)
    original = generate(donors,6)
    rows = []
    for h in (6,5,7):
        panels = original if h==6 else generate(donors,h)
        for panel,scenes in panels.items():
            for row in align.summarize(panel,scenes,original['fixed']):
                rows.append(dict(spacing=h,**row))
    with (HERE/'taps.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
