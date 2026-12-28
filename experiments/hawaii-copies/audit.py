"""Rebuild survey pairs and compare the two independent exact optimizers."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
import hashlib
from pathlib import Path
import random
import subprocess
import sys


def survey():
    root = Path(__file__).resolve().parents[1] / "head-and-direction"
    for name, digest in (
        ("groups.csv.gz", "c9ebd0b4ce106396a4be7139221bd4157808939212054ee4925f482fbcee0bfb"),
        ("whale_clicks.csv.gz", "a97aa999d5619a015a1c04a75a5b40d24bd2be7bd5a6a76bc86c15604986c8c3"),
    ):
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected input: {name}")
    files = defaultdict(dict)
    with gzip.open(root/"whale_clicks.csv.gz", "rt") as src:
        for r in csv.DictReader(src):
            a = files[r["minute"]].setdefault(int(r["line"]), [])
            a.append(round(1e6*float(r["t_s"])))
    g = defaultdict(list)
    with gzip.open(root/"groups.csv.gz", "rt") as src:
        for r in csv.DictReader(src):
            g[r["minute"], int(r["line"])].append(round(1e4*float(r["direction"])))
    for f, lines in sorted(files.items()):
        ok = {}
        for i,T in lines.items():
            if len(T)<16 or T[7]>=27000000 or T[-8]<33000000:
                continue
            w = sorted(g[f, i])
            ok[i] = w[len(w)//2]+w[(len(w)-1)//2]
        for j,v in ok.items():
            for i,u in ok.items():
                if i<j and abs(u-v)>=500:
                    yield f[:13], lines[i], lines[j]


def toys():
    rng = random.Random(3800)
    for k in range(240):
        # Include exact 5 ms residuals, endpoint, slope and zero ties.
        dt = rng.choice([12000, 12001, 20000, 1000000])
        a = [t + j*dt for t in (0,33000000) for j in range(10)]
        offset = rng.choice([12000, 100000, 5900000, 700000])
        slope = rng.choice([-3,0,3])
        b = []
        for x in a:
            y = x + offset + round(slope*x/250) + rng.choice([-5000,0,5000])
            if y<60000000 and (not b or y-b[-1]>=12000):
                b.append(y)
        if k%2:
            a,b = b,a
        yield "toy", a,b


def parse(program, text):
    output = subprocess.check_output([program], input=text, text=True)
    for row in output.splitlines():
        v = list(map(int, row.split()))
        assert len(v)==11
        pack = lambda k: (v[k], Fraction(v[k+1],v[k+3]),Fraction(v[k+2],v[k+3]))
        yield pack(0), pack(4), v[8:]


if __name__ == "__main__":
    examples = list(survey()) + list(toys())
    data = "".join(" ".join(map(str,[len(a),len(b),*a,*b]))+"\n"
                   for day,a,b in examples)
    counts = defaultdict(Counter)
    for (day,a,b),v,w in zip(examples,parse(sys.argv[1],data),parse(sys.argv[2],data),strict=True):
        assert v==w, (day, v, w)
        train, fixed, flags = v
        quota = max(7,(min(sum(x<27000000 for x in a),sum(y<27000000 for y in b))+1)//2)
        counts[day].update(dict(zip(('pairs','train','any50','any30','any15'),
                                   (1, int(train[0]>=quota),*flags))))
    for day,c in sorted(counts.items()):
        print(day, *c.values())
    print("Both exact solvers agree on moving and fixed training fits and three ceilings",len(examples))
