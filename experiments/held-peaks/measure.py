"""Guided checks of catalogue peaks on two recorders. Python 3.12."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from hashlib import file_digest, sha256
from pathlib import Path

import numpy as np
import soundfile as sf


INPUTS = {
    "echo-pairs.csv": "7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d",
    "audio.sha256": "4df0ae3af9c768fe311ff57bdf5f966c067bd6a6730aed525d3e2d2d1bbcbfc9",
    "echo.sha256": "5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db",
}


def load(folder, full=False):
    for name, digest in INPUTS.items():
        raw = (folder/name).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == digest
    pins = {}
    for name in ("audio.sha256", "echo.sha256"):
        for line in (folder/name).read_text().splitlines():
            key, f = line.strip().split()
            pins[f] = key
    with (folder/"echo-pairs.csv").open(newline="") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: (int(r["pair"]), r["reference"]!="E"))
    fields = [k for k in rows[0] if k.startswith("file")]
    assert len(fields) == 2

    def key(r):
        return tuple("AMAR"+k[4:]+"."+r[k]+".flac" for k in fields)

    used = set()
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        assert a["pair"] == b["pair"] and key(a) == key(b)
        assert (a["reference"], b["reference"]) == ("E", "D")
        if all(v for r in (a, b) for k, v in r.items() if k.startswith("raw_")):
            used.add(key(a))
    assert len(rows)==134 and len(used)==13 and sum(key(r) in used for r in rows)==122
    return pins, [(key(r),r) for r in rows if full or key(r) in used]


def path(r, k, source="table"):
    return tuple(int(r[f"{source}_{k}_{i}"] or -1) for i in range(3))


def project(x, y, j):
    l, m = [k for k in range(3) if k != j]
    scale = F(x[m]-x[l], y[m]-y[l])
    p = x[l]+scale*(y[j]-y[l])
    alias = p+(1 if j<2 else -1)*scale*(y[2]-y[0])/2
    return round(p), round(alias), scale


def reader(f, factor=16):
    @lru_cache(None)
    def peaks(t):
        if t<384 or t+384>=f.frames:
            return (-1,)*4
        start = max(0, t-390)
        f.seek(start)
        sample = f.read(t+390-start, dtype="float32", always_2d=True)
        k = t-start
        out = []
        for x in sample.T:
            dx = np.diff(x, prepend=0.)
            energy = np.convolve(dx*dx, np.ones(8), mode="same")
            p = k - 32 + int(np.argmax(energy[k-32:k+33]))
            noise = np.median(np.r_[energy[k-384:k-128],energy[k+128:k+384]])
            passed = (np.max(abs(x[k-32:k+33]))<0.999 and noise>0 and energy[p]>=factor*noise)
            out.append(p+start if passed else -1)
        return tuple(out)
    return peaks


@dataclass(frozen=True)
class Query:
    first: bool
    hit: bool
    trigger: bool
    at_true: bool
    close2: bool
    reachable: bool
    close5: bool
    error: int
    shifted: tuple
    alias: tuple
    masked: tuple
    day: str
    station: int
    reference: str
    part: int
    middle: bool
    backwards: bool


def score(peaks, r, station, part, j):
    k = station*2+part
    x = path(r, "abcd"[k])
    y = path(r, "cdab"[k])
    loc, ghost, scale = project(x, y, j)
    target = x[j]
    sides = [x[i] for i in range(3) if i != j]

    def votes(at):
        p, q, _, s = peaks(at)
        return [u for u in (p,q,s) if u>=0]

    def true(found):
        return sum(abs(u-target)<=32 for u in found)>=2

    def flank(u):
        return any(abs(u-v)<=32 for v in sides)

    def sham(at):
        if abs(at-target)<=64:
            return False,False,False,False
        found = votes(at)
        return (True,len(found)>=2,any(sum(abs(u-v)<=32 for u in found)>=2 for v in sides),
                sum(not flank(u) for u in found)>=2)

    found = votes(loc)
    clean = [u for u in found if not flank(u)]
    distance = abs(loc-target)
    assert not true(found) or distance<=64
    return Query(peaks(target)[2]>=0, true(found), len(found)>=2, len(votes(target))>=2,
                 distance<=32, distance<=64, distance<=80, loc-target, sham(loc+800), sham(ghost),
                 (len(clean)>=2, true(clean)), r["day"], station, r["reference"], part,
                 j==1, scale<=0)


def assemble(folder, files, full=False):
    pins, examples = load(folder, full)
    tasks = defaultdict(list)
    for i, (names, r) in enumerate(examples):
        for s, name in enumerate(names):
            tasks[name].append((i,r,s))
    assert len(tasks)==(30 if full else 26)
    records, passed = [], defaultdict(list)
    for file, todo in tasks.items():
        with (files/file).open("rb") as h:
            assert file_digest(h, "sha256").hexdigest() == pins[file]
        with sf.SoundFile(files/file) as f:
            assert f.samplerate==16000 and f.channels==4
            peaks = reader(f)
            for i, r, s in todo:
                for b in (0, 1):
                    key = "abcd"[2*s+b]
                    x = path(r, key)
                    actual = tuple(peaks(t)[2] for t in x)
                    expected = path(r, key, "raw")
                    assert (actual if min(actual)>=0 else (-1,)*3) == expected
                    passed[r["pair"]].append(min(actual)>=0)
                    for j, t in enumerate(x):
                        q = score(peaks,r,s,b,j)
                        if r["pair"]=="49" and r["reference"]=="E" and key=="b":
                            print("49 E B", j, "error", q.error, "pass", q.first,
                                  "recovered", q.hit, "centered", q.at_true)
                        records.append(((i,s,b,j), (file,t), q))
    complete = sum(all(p) for p in passed.values())
    assert len(passed)==(67 if full else 61) and all(len(p)==8 for p in passed.values()) and complete==43
    print("Verified channel 3:", len(passed)*8, "triplets,", complete,
          "complete comparisons in", len(passed))
    original = {name for names,r in examples if all(passed[r["pair"]]) for name in names}
    assert len(original)==26
    unique = {}
    for _, k, q in sorted(records, key=lambda row: row[0]):
        unique.setdefault(k, q)
    extra = [q for (file,_),q in unique.items() if file not in original]
    return list(unique.values()), [q for _, _, q in records], extra


def group(qs):
    stats = []
    for kind in (True,False):
        x = [q for q in qs if q.first == kind]
        stats.append(tuple(sum(getattr(q, col) for q in x)
                           for col in ("hit","trigger","at_true","close2","reachable","close5"))+(len(x),))
    a,b = stats
    gap = F(a[0],a[-1])-F(b[0],b[-1]) if a[-1]*b[-1] else None
    return a,b,gap


def line(label, x):
    a,b,d = group(x)
    print(f"{label:18}", a, b, "D", f"{float(d):+.6f}" if d is not None else "undefined")


def mean_gaps(x):
    vals = [group([q for q in x if q.day==d])[-1] for d in sorted({q.day for q in x})]
    use = [v for v in vals if v is not None]
    return len(use), sum(use,F(0))/len(use) if use else None


def report(label,x):
    print("\n"+label, len(x), "nonpositive scales", sum(q.backwards for q in x))
    print("(recovered, trigger, centered, within 2 ms, 4 ms, 5 ms, n) on passes then failures")
    line("all", x)
    for name, test in (("lander one", lambda r:r.station==0), ("lander two",lambda r:r.station==1),
                       ("E",lambda r:r.reference=="E"), ("D",lambda r:r.reference=="D"),
                       ("first path",lambda r:r.part==0), ("second path",lambda r:r.part==1),
                       ("E second",lambda r:r.reference=="E" and r.part==1),
                       ("middle",lambda r:r.middle), ("end",lambda r:not r.middle)):
        line(name, [q for q in x if test(q)])
    sub = [q for q in x if q.reference=="E" and q.part==1]
    for label, z in (("all", x), ("E second", sub)):
        n,d = mean_gaps(z)
        print(label, "paired dates", n, "equal-date mean D", d, f"{float(d):+.6f}" if n else "")
    for day in sorted({q.day for q in x}):
        line(day, [q for q in x if q.day==day])
        n,d = mean_gaps([q for q in x if q.day!=day])
        print("omit", day, "paired dates", n, "mean D", f"{float(d):+.6f}" if n else "undefined")
    for name in ("shifted","alias"):
        counts = tuple(map(sum,zip(*(getattr(q,name) for q in x))))
        print(name, "eligible, triggered, on a retained flank, surviving mask:", counts)
    print("primary with flank mask, triggers, hits:", tuple(map(sum,zip(*(q.masked for q in x)))))
    for name, panel in (("all",x), ("E second",sub)):
        near = [q for q in panel if q.reachable]
        line(name+" in reach", near)
        line(name+" outside", [q for q in panel if not q.reachable])
        dates = sorted({q.day for q in near if q.first} & {q.day for q in near if not q.first})
        print(name, "dates with both in reach", *dates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tables", type=Path)
    parser.add_argument("sound", type=Path)
    parser.add_argument("--full", action="store_true", help="Include the two extra file pairs")
    args = parser.parse_args()
    unique, repeated, extra = assemble(args.tables, args.sound, args.full)
    if args.full:
        report("additional unique", extra)
        print("\nCombined panel")
    report("unique", unique)
    report("all occurrences", repeated)
