"""Cross-check selected measurements without NumPy or panel.py."""
from datetime import datetime
import hashlib
import re
import sys
import pymupdf


def verify(path):
    with open(path, 'rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == (
            '4b8d12eae09b0be836691af8e34000b7db79871c0efce575f491691fb43db461')
    with pymupdf.open(path) as doc:
        ref, = (v[0] for v in doc[14].get_images() if v[2:4] == (2187, 925))
        data = pymupdf.Pixmap(doc, ref).samples
    assert len(data) == 2187*925*3

    def depth(x, start, stop):
        total = 0
        for row in range(start, stop):
            i = (row*2187+x)*3
            r, g, b = data[i:i+3]
            total += b >= max(r+24, g+12)
        return total

    line = [min(depth(x, 68, 224), depth(x, 340, 500)) for x in range(2141)]
    for a, b, expected in [(350, 365, 359.5), (996, 1014, 1004)]:
        tallest = max(line[a:b+1])
        positions = [x for x in range(a, b+1) if line[x] == tallest]
        assert (min(positions)+max(positions))/2 == expected
    for cutoff, count, gap in [(6, 8, .537), (12, 8, .537), (24, 7, .896)]:
        flags = ''.join('1' if v >= cutoff else '0' for v in line)
        runs = re.compile('1(?:0{0,2}1)*').finditer(flags, 186)
        centers = [(m.start()+m.end()-1)/2 for m in runs]
        times = [(x-1004)*27/2035 for x in centers if 1020 < x <= 1004+4*2035/27]
        assert len(times) == count
        spans = [b-a for a, b in zip([0]+times, times+[4])]
        assert round(max(spans), 3) == gap

    # Read departure cycles above p. 17 strips, subtract following surface stays.
    for cycle, start, end in [(54, '16:31', '16:43'), (53, '17:25', '17:36'),
                              (51, '18:18', '18:27')]:
        stay = datetime.strptime(end, '%H:%M') - datetime.strptime(start, '%H:%M')
        assert cycle*60 - stay.total_seconds() == 42*60
    print('Anchors, counts, gaps and durations agree.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    verify(sys.argv[1])
