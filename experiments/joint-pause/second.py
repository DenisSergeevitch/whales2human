"""Use only primitive vectors of the hash-pinned S2648R public file.

Table offsets and field interpretation follow T-2648. No R objects
are loaded, executed or deserialised. No rows are saved.
"""
import gzip
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score
import numpy as np
from marks import T, pairs
from annotation import intervals as tag_windows, raw_occupancy

EXPECTED = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'


def intervals(path, mapping):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != EXPECTED:
            raise ValueError('Need the specified v1 supplement')
    offset, n = 527381899, 53567
    with gzip.open(path) as f:
        f.seek(offset)
        data = f.read(534988661-offset+1024)
    if struct.unpack_from('>2I',data,0) != (787,17):
        raise ValueError('Unrecognised table')

    def numeric(start, fmt):
        assert struct.unpack_from('>I',data,start-offset+4)[0] == n
        return np.frombuffer(data,dtype=fmt,count=n,offset=start-offset+8)

    def strings(index, amount):
        values = []
        for _ in range(amount):
            flag, length = struct.unpack_from('>Ii',data,index)
            assert flag & 255 == 9 and -1 <= length < 65536
            left = index+8
            index = left+max(0,length)
            values.append(data[left:index])
        return values

    fields = strings(534988661-offset+8,17)
    assert fields[:5] == [b'ind',b'sfromtot',b'GMTtime',b'duration',b'label']
    assert fields[8] == b'label_orig'
    marker = struct.pack('>II',16,44)
    names = strings(data.index(marker,16+4*n,527596981-offset)+8,44)
    record = numeric(527381907, '>i4')
    start = numeric(527596981, '>f8')
    utc = numeric(528025525, '>f8')
    dur = numeric(528454145, '>f8')
    category = strings(528882689-offset+8,n)
    rc = np.array([s == b'RC' for s in category])
    buzz = np.array([s == b'BUZZ' for s in category])
    original = np.array([s in (b'soc', b'cs', b'sc') for s in strings(531172005-offset+8,n)])
    runs, bursts, origins = [], [], []
    for i, key in enumerate(mapping[:2]):
        mask = record == names.index(key.encode())+1
        assert np.array_equal(rc[mask], original[mask])
        zero = utc[mask]-start[mask]
        origins.append(np.median(zero))
        assert max(abs(zero-origins[-1])) <= 1
        delta = i*mapping[2]/T
        for label, selection, target in [('RC',rc,runs),('BUZZ',buzz,bursts)]:
            take = mask & selection & np.isfinite(dur) & (dur>0) & np.isfinite(start)
            union = []
            for s, d in sorted(zip(start[take]+delta,dur[take])):
                if union and union[-1][1] >= s:
                    union[-1][1] = max(union[-1][1], s+d)
                else:
                    union.append([s,s+d])
            print(label, 'positive, union spans', take.sum(), len(union))
            target.append(np.array(union).reshape(-1,2))
    assert abs(origins[1]-origins[0]-mapping[2]/T) <= 1
    return runs, bursts


def length(runs, begin, shift, duration=3):
    left = begin/T-shift
    parts = np.minimum(runs[:,1], left+duration)-np.maximum(runs[:,0],left)
    amount = np.maximum(0,parts).sum()
    if amount < .000001:
        return 0.
    if abs(amount-duration) < .000001:
        return duration
    return amount


def main(args, path):
    runs, bursts = intervals(path, list(pairs(args.clock).values())[6])
    pool = score.build(args)
    windows = [v for v in score.sample(pool)[0] if v.day == 7 and v.exposure]
    for shift in (0,-.25,.25):
        report = []
        print('Shift', shift)
        for v in windows:
            a, b = runs[1-v.direction], runs[v.direction]
            report.append((length(a,v.t-3950000,shift), length(b,v.t-3250000,shift),
                           length(b,v.t,shift)))
        y = np.array([v.y for v in windows])
        tab = np.array(report)
        for kind, col in zip(('A','B','B outcome'),tab.T):
            print(kind, 'any/full/duration', (col>0).sum(), (col==3).sum(), f'{col.sum():.4f}')
        both = (tab[:,:2]==0).all(1)
        print('both uncovered, Y, both full', both.sum(), y[both].sum(),
              (tab[:,:2]==3).all(1).sum())
        cross = np.zeros((2,2),dtype=int)
        together = 0
        for v in windows:
            hit = []
            for j, (marks,t) in zip((1-v.direction,v.direction), tag_windows(pool,v)):
                fast = raw_occupancy(marks,t)[2]
                overlap = length(bursts[j], t, shift) > .000001
                hit.append(overlap)
                cross[int(fast),int(overlap)] += 1
            together += int(any(hit))
        print('BUZZ overlap fast-no/yes (absent present)', *cross.ravel(), 'pairs', together)
    print('either list overlaps the common 2.3 seconds',
          sum(any(length(r,v.t-3250000,0,2.3)>0 for r in runs) for v in windows))


if __name__ == '__main__':
    archive = Path(sys.argv.pop(1))
    main(score.parse(), archive)
