"""Count distinct row targets and ask whether another role preempted a focal start."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from forecast import issues, micros, TAGS, T


def run(path):
    queries = list(issues(path))
    starts = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if r['Tag'][2:] not in TAGS:
                continue
            starts[r['Tag'][2:]].append((micros(r['TsTo']),i,int(float(r['Focal']))))
    print('tag queries cues other_first focal_first focal_any preempted')
    print('each outcome column counts decisions/cues/distinct_targets')
    for tag in TAGS+['all']:
        rows = [q for q in queries if tag in (q.tag,'all')]
        cells = [[] for _ in range(4)]
        for q in rows:
            window = sorted(e for e in starts[q.tag] if q.time < e[0] <= q.time+2*T)
            if not window:
                assert q.label == 2
                continue
            _, line, kind = window[0]
            assert q.label == kind
            cells[kind].append((q.line,line))
            own = next((e[1] for e in window if e[2]),None)
            if own is not None:
                cells[2].append((q.line,own))
                if kind == 0:
                    cells[3].append((q.line,own))
        print(tag,len(rows),len({q.line for q in rows}),
              *(f'{len(v)}/{len({a for a,b in v})}/{len({b for a,b in v})}' for v in cells))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
