"""Independent sweep of raw interval endpoints in each requested window."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from gzip import open as gunzip
from hashlib import file_digest
from math import isfinite
from pathlib import Path
from statistics import median
from struct import unpack_from
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check
import marks
import score

S = 1_000_000
TOL = F(1, S)
PIN = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'


def vectors(path, keys):
    """Offsets as in T-2648. Use the original code for RC membership."""
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('Need the hash-pinned v1 supplementary file')
    start = 527381899
    with gunzip(path) as f:
        f.seek(start)
        buf = f.read(534988661 - start + 1024)
    assert unpack_from('>2I', buf) == (787, 17)

    def numeric(pos, code):
        size = unpack_from('>I', buf, pos-start+4)[0]
        assert size == 53567
        return unpack_from(f'>{size}{code}', buf, pos-start+8)

    def strings(pos):
        size = unpack_from('>I', buf, pos-start+4)[0]
        assert size in (17, 44, 53567)
        ptr = pos-start+8
        for _ in range(size):
            tag, length = unpack_from('>Ii',buf,ptr)
            assert tag & 255 == 9 and -1 <= length < 65536
            ptr += 8
            yield buf[ptr:ptr+max(0,length)]
            ptr += max(0,length)

    columns = list(strings(534988661))
    assert columns[:5] == [b'ind', b'sfromtot', b'GMTtime', b'duration', b'label']
    assert columns[8] == b'label_orig'
    level = buf.index(bytes.fromhex('000000100000002c'),16+4*53567,527596981-start)
    names = list(strings(start+level))
    match = {names.index(key.encode())+1:i for i,key in enumerate(keys[:2])}
    assert len(match) == 2
    frames = [[], []]
    reference = [[], []]
    for who, a, stamp, span, label, old in zip(
            numeric(527381907, 'i'), numeric(527596981, 'd'),
            numeric(528025525, 'd'), numeric(528454145, 'd'),
            strings(528882689), strings(531172005), strict=True):
        if who not in match:
            continue
        k = match[who]
        reference[k].append(F(stamp) - F(a))
        rc = old in (b'sc', b'soc', b'cs')
        assert rc == (label == b'RC')
        if (rc or label == b'BUZZ') and isfinite(span) and span > 0 and isfinite(a):
            frames[k].append((rc, F(a), F(a)+F(span)))
    origins = list(map(median, reference))
    for t, series in zip(origins, reference):
        assert max(abs(z-t) for z in series) <= 1
    assert abs(origins[1]-origins[0]-F(keys[2], S)) <= 1
    return frames


def covered(rows, rc, left, width=3):
    events = Counter()
    right = left + width
    for kind, a, b in rows:
        if rc == kind and a < right and b > left:
            events[max(left, a)] += 1
            events[min(right, b)] -= 1
    n = 0
    length = F(0)
    prev = left
    for x in sorted(events):
        if n > 0:
            length += x-prev
        n += events[x]
        prev = x
    assert n == 0 and 0 <= length <= width
    if length < TOL:
        return F(0)
    if width-length < TOL:
        return F(width)
    return length


def triple(ticks, start):
    w = ticks[bisect_right(ticks,start):bisect_right(ticks,start+3*S)]
    return any(max(b-a, c-b) <= S//4 for a,b,c in zip(w, w[1:], w[2:]))


def expected(path, args):
    keys = list(marks.pairs(args.clock).values())[6]
    frames = vectors(path, keys)
    pool = score.build(args)
    tests = [(int(t), j, hit) for d,t,j,joint,hit in check.pairs(pool) if d == 7 and joint]
    assert len(tests) == 47
    raw = [list(map(int, tag.raw)) for tag in pool[7][1][:2]]
    common = 0
    lines = []
    for tick in (0,-S//4,S//4):
        totals = [[], [], []]
        cross = [0]*4
        empty = outcomes = full = either = 0
        for t, j, hit in tests:
            anchor = t-3250000
            def window(index, begin, kind=True, width=3):
                local = F(begin-index*keys[2]-tick,S)
                return covered(frames[index], kind, local, width)
            a, b = window(1-j,anchor-700000), window(j,anchor)
            for acc, length in zip(totals, (a, b, window(j,t))):
                acc.append(length)
            full += a == b == 3
            if a == b == 0:
                empty += 1
                outcomes += int(hit)
            yes = False
            for index,begin in ((j,anchor),(1-j,anchor-700000)):
                rapid = triple(raw[index], begin)
                overlap = window(index,begin,False) > TOL
                cross[2*int(rapid)+int(overlap)] += 1
                yes = yes or overlap
            either += yes
            if tick == 0:
                common += any(window(k,anchor,True,F(23,10)) > 0 for k in (0,1))
        lines.append('Shift '+str(tick/S if tick else 0))
        for kind, vals in zip(('A', 'B', 'B outcome'), totals):
            lines.append(f'{kind} any/full/duration {47-vals.count(0)} {vals.count(3)} {float(sum(vals)):.4f}')
        lines.append(f'both uncovered, Y, both full {empty} {outcomes} {full}')
        cells = ' '.join(map(str,cross))
        lines.append(f'BUZZ overlap fast-no/yes (absent present) {cells} pairs {either}')
    lines.append(f'either list overlaps the common 2.3 seconds {common}')
    return lines


def fixture():
    rows = [(True,F(a),F(b)) for a,b in [(-2,1), (0,1), (1,2), (3,5)]]
    rows.append((False,F(1),F(4)))
    assert covered(rows,True,F(0)) == 2
    assert covered(rows,False,F(1)) == 3
    assert covered(rows,True,F(-1)) == 3
    assert covered(rows,True,F(5)-TOL/2) == 0
    assert covered(rows,True,F(5)-TOL) == TOL
    assert triple([0,5,120000,370000],0)
    assert not triple([0,5,120000,370001],0)


if __name__ == '__main__':
    fixture()
    archive = Path(sys.argv.pop(1))
    saved = Path(sys.argv.pop(1)).read_text(encoding='utf-8').splitlines()
    want = expected(archive, score.parse())
    got = saved[saved.index('Shift 0'):]
    assert len(got) == len(want)
    for a,b in zip(want, got):
        assert a == b, (a, b)
    print('Exact endpoint sweep and independent raw counts match',len(want),'lines')
