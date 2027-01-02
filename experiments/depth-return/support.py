"""Post hoc check of the two proposed sample times, using the offsets in turn.txt.

At f3593cc7, whale-minutes/listen.py::whales keeps clicks from first-STEP
through last+STEP. adeon/far.py has STEP=30 s. See tools/whale-minutes.md
and whale-minutes/tables.py::one for the minute and file conventions.
Available time alone cannot tell when either summary was measured.
"""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import choose, load, rows


def main():
    tracks = load()  # also checks the 98 input digests
    selected = {key: pick[:2] for key, data in tracks.items() if (pick := choose(data))}
    limits = {}
    for rec in sorted({key[0] for key in selected}):
        seconds = {r['recording']: int(r['seconds']) for r in rows(f'recordings/{rec}.csv.gz')}
        for r in rows(f'whales/{rec}.csv.gz'):
            key = rec, r['recording'], int(r['whale'])
            if key in selected:
                limits[key] = (int(r['first'])-30, min(int(r['last'])+30, seconds[key[1]]))

    for cap, h in [(None, 33.3838990), (150, 38.7865563), (300, 34.3554602)]:
        spans = Counter()
        narrow, impossible, centered = set(), set(), set()
        for key, (i, j) in selected.items():
            z = tracks[key]
            if cap and any(abs(z[t+1][0]-z[t][0]) > cap for t in range(i, j+1)):
                continue
            begin, end = limits[key]
            for t in (i, i+1, j, j+1):
                left, right = max(begin, 60*t), min(end, 60*t+60)
                span = right-left
                spans[span] += 1
                if span <= 30:
                    narrow.add(key)
                if span < h:
                    impossible.add(key)
                center = 60*t+30
                if center-h/2 < left or center+h/2 > right:
                    centered.add(key)
        print('Cap', cap, 'offset', h, 'returns', sum(spans.values())//4,
              'seconds:bins', sorted(spans.items()), 'minimum', min(spans))
        print('Bins <=30 s', sum(n for t, n in spans.items() if t <= 30),
              'returns with such a bin', len(narrow), 'too short for offset', len(impossible),
              'fail centered times', len(centered))


if __name__ == '__main__':
    main()
