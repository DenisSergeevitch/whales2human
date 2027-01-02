"""Independent reconstruction via integer-index arithmetic and strided energy."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf


def even_round(num, den):
    a, b = divmod(num, den)
    return a + int(2*b>den or (2*b==den and a%2==1))


def queries(x, y, j):
    a, b = [(1,2), (0,2), (0,1)][j]
    num = (y[b]-y[j])*x[a] + (y[j]-y[a])*x[b]
    den = y[b]-y[a]
    shift = (x[b]-x[a])*(y[2]-y[0])*(-1 if j==2 else 1)
    assert den>0
    return even_round(num,den), even_round(2*num+shift, 2*den)


def exposure(f, pos):
    assert 400 <= pos <= f.frames-400
    f.seek(pos-400)
    values = f.read(800, dtype="int32").astype(float)/2147483648
    power = (values[1:]-values[:-1])**2
    # First differences at 396..403 for center 400 are power rows 395..402.
    grid = np.lib.stride_tricks.sliding_window_view(power,8,axis=0).sum(axis=2)
    area = grid[395-32:395+33]
    noise = np.vstack([grid[395-384:395-128],grid[395+128:395+384]])
    order = np.partition(noise, (255,256), axis=0)
    floor = (order[255]+order[256])/2
    clipped = np.any(abs(values[368:433])>=.999,axis=0)
    passed = (np.amax(area,axis=0)>=floor*16) & (floor>0) & ~clipped
    return [pos-32+int(i) if ok else None
            for i,ok in zip(np.argmax(area,axis=0),passed)]


def replay(roster, audio, full):
    hashes = {}
    for item, expected in (
        ("echo-pairs.csv","7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d"),
        ("audio.sha256","4df0ae3af9c768fe311ff57bdf5f966c067bd6a6730aed525d3e2d2d1bbcbfc9"),
        ("echo.sha256","5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db"),
    ):
        content = (roster/item).read_bytes().replace(b"\r\n",b"\n")
        assert sha256(content).hexdigest() == expected
        if item.endswith(".sha256"):
            for line in content.decode().splitlines():
                digest, name = line.split()
                hashes[name] = digest
    with (roster/"echo-pairs.csv").open() as f:
        data = list(csv.DictReader(f))
    keys = [k for k in data[0] if k.startswith("file")]
    usable = set()
    for e, d in zip(data[::2],data[1::2]):
        if all(row[key] for row in (e,d) for key in row if key.startswith("raw")):
            usable.update(e[k] for k in keys)
    tasks = defaultdict(dict)
    for row in data:
        for key, x, y in zip(keys,"ac","ca"):
            if not full and row[key] not in usable:
                continue
            for a, b in ((x,y),(chr(ord(x)+1),chr(ord(y)+1))):
                xx, yy = [[int(row[f"table_{k}_{i}"]) for i in range(3)] for k in (a,b)]
                for j, t in enumerate(xx):
                    p, g = queries(xx, yy, j)
                    tasks[row[key]].setdefault(t,(p,g,row["day"],a in "bd" and row["reference"]=="E",
                                                 [u for u in xx if u!=t]))
    assert len(tasks)==(30 if full else 26)
    totals, aliases, dates = Counter(), Counter(), defaultdict(Counter)
    by_day = defaultdict(Counter)
    for stamp, cases in tasks.items():
        name, = audio.glob("*."+stamp+".flac")
        with name.open("rb") as stream:
            assert file_digest(stream,"sha256").hexdigest()==hashes[name.name]
        with sf.SoundFile(name) as f:
            assert f.samplerate==16000 and f.channels==4
            for t, (p, g, day, echo, flanks) in cases.items():
                center = exposure(f,t)
                label = center[2] is not None
                assert label or echo or stamp not in usable

                def votes(loc):
                    a, b, _, d = exposure(f,loc)
                    return [x for x in (a,b,d) if x is not None]

                def good(x, marks):
                    return sum(abs(v-x)<=32 for v in marks)>=2

                mark = votes(p)
                hit = good(t,mark)
                totals[label,hit] += 1
                dates[day][label,hit] += 1
                centered = len(votes(t))>=2
                aliases["center",label] += centered
                reachable = max(t-32,p-32) <= min(t+32,p+32)
                assert reachable or not hit
                by_day[day,label].update(dict(n=1,reach=int(reachable),hit=int(hit),
                                               centered=int(centered),far=int(centered and not reachable)))
                assert abs(p+800-t)>64 and abs(g-t)>64
                off = votes(p+800)
                aliases["sham"] += len(off)>=2
                ghost = votes(g)
                aliases["alias"] += len(ghost)>=2
                aliases["flank"] += any(good(x,ghost) for x in flanks)
                clean = lambda marks: [v for v in marks if min(abs(v-x) for x in flanks)>32]
                aliases["masked"] += len(clean(ghost))>=2
                aliases["proper"] += good(t,clean(mark))
    print("Reconstructed pass hits / misses, fail hits / misses:",
          *(totals[i,j] for i in (1,0) for j in (1,0)))
    expected = [1261,144,4,25] if full else [1138,138,2,20]
    assert [totals[i,j] for i in (1,0) for j in (1,0)] == expected
    print("Centered hits, shifted, alias, retained flank, masked alias, masked correct:",
          aliases["center",1], aliases["center",0],
          *(aliases[key] for key in ("sham","alias","flank","masked","proper")))
    assert [aliases["center",1], aliases["center",0]] == ([1395,7] if full else [1266,5])
    controls = [142,383,264,116,1265] if full else [123,338,232,103,1140]
    assert [aliases[k] for k in ("sham","alias","flank","masked","proper")] == controls

    print("n / in reach / recovered / centered / centered outside reach, pass then fail")
    for day in sorted(dates):
        print(day, *(tuple(by_day[day,b][field] for field in ("n","reach","hit","centered","far"))
                     for b in (1,0)))

    def rate(t,k):
        return t[k,1]/(t[k,1]+t[k,0])
    gaps = [rate(t,1)-rate(t,0) for t in dates.values() if t[0,1]+t[0,0]]
    print("Dates", len(gaps), "mean gap", f"{mean(gaps):.6f}")


if __name__ == "__main__":
    # Verify exact projections with non-integer maps on a small grid.
    tested = 0
    for base in combinations(range(9),3):
        for s in range(1,8):
            x = [7+s*t for t in base]
            for divisor in (1,2,3):
                y = [1+divisor*u for u in base]
                for j in range(3):
                    primary, alias = queries(x, y, j)
                    assert primary == x[j]
                    if x[0]+x[2]==2*x[1]:
                        assert alias == (x[1] if j!=1 else x[2])
                    tested += 1
    print("Affine-map tests including exact aliases:",tested)
    parser = argparse.ArgumentParser()
    parser.add_argument("tables", type=Path)
    parser.add_argument("sound", type=Path)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    replay(args.tables, args.sound, args.full)
