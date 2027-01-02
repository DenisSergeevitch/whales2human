"""Re-read raw files and compare via integer projections, without score.py."""
import csv
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
import hashlib
from math import sqrt
from pathlib import Path
import sys

from scipy.io import loadmat

HERE = Path(__file__).resolve().parent


def read(folder):
    pins = dict(s.split()[::-1] for s in (HERE.parent / "inputs.sha256").read_text().splitlines()
                if len(s.split()) == 2)

    def verify(name):
        p = folder / name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == pins[name]
        return p

    with verify("retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        calls = dict(enumerate(csv.DictReader(stream), 2))
    tags = [loadmat(verify("S06/sw15_091" + side + "prh10.mat"),
                    variable_names=["p"])["p"].flatten() for side in "ab"]
    return calls, tags


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


@lru_cache(None)
def basis(lo, hi, origin):
    ticks = range(lo, hi+1)
    n = len(ticks)
    u = [2*j-lo-hi for j in ticks]
    ss = dot(u, u)

    def remove_line(z):
        total, slope = sum(z), dot(u, z)
        return [ss*(n*a-total)-n*b*slope for a, b in zip(z, u)]

    terms = [("quad", remove_line([j*j for j in ticks]))]
    for h in range(-40, 61):
        terms.append((h, remove_line([max(j-h-origin, 0) for j in ticks])))
    return u, [(h, z, dot(z, z)) for h, z in terms]


def exact(values, lo=-50, hi=70, origin=0):
    # All readings are binary floats. Scale once to recover integers exactly.
    n = len(values)
    ratios = [float(v).as_integer_ratio() for v in values]
    scale = max(b for a, b in ratios)
    y = [a*(scale//b) for a, b in ratios]
    u, terms = basis(lo, hi, origin)
    line = (dot(y, y) - Fraction(sum(y)**2, n)
            - Fraction(dot(u, y)**2, dot(u, u)))
    candidates, others, hinges = [], [(line, "line")], []
    for h, z, norm in terms:
        cross = dot(z, y)
        rss = line - Fraction(cross*cross, norm)
        if h == "quad":
            others.append((rss, h))
            continue
        dv = Fraction(10*n*dot(u, u)*cross, scale*norm)
        hinges.append((rss, h, dv))
        group = candidates if cross > 0 and h >= 2 else others
        group.append((rss, f"{h/10:+.1f}"))

    def rms(rss):
        return sqrt(rss / (n*scale*scale))*1000

    err, tick, slope = min(hinges)
    other, name = min(others, key=lambda x: x[0])
    target, when = min(candidates, default=(None, "NA"), key=lambda x: x[0])
    margin = None if target is None else rms(other) - rms(target)
    return (int(margin is not None and margin > 1e-7), tick, float(slope),
            rms(err), when, name, margin)


def main(folder):
    calls, tags = read(folder)
    seen, groups = set(), {}
    print("B, original axis. Add first five / drop last five / move grid: rival, gap mm")
    for line in (HERE / "output.txt").read_text().splitlines()[1:]:
        if line.startswith("robust"):
            break
        block, case, role, shift, axis, hit, h, dv, rms, best, rival, gap = line.split()
        i = int(case)
        j = i + (91 if i < 2659 else 70)
        rows = [calls[i], calls[j]]
        assert [x["Tag"] for x in rows] == ["sw091a", "sw091b"]
        b = int(Decimal(rows[0]["Focal"]))
        tag = b if role.endswith("B") else 1-b
        clocks = [int(Decimal(x["TsTo"])*10) + int(shift)
                  - 80*role.startswith("early") for x in rows]
        depths = [sum(Fraction(float(p[start+int(axis)-q])) for q in range(10))
                  for start, p in zip(clocks, tags)]
        assert depths[0] != depths[1]
        sign = 1 if depths[tag] < depths[1-tag] else -1
        k = clocks[tag]
        y = tags[tag][k-55:k+71].astype(float)*sign
        valid, tick, slope, err, when, other, margin = exact(y[5:])
        assert (valid, tick, when, other) == (int(hit), round(10*float(h)), best, rival)
        assert abs(slope-float(dv)) <= .0000051 and abs(err-float(rms)) <= .00051
        assert (gap == "NA" if margin is None else abs(margin-float(gap)) < .000051)
        key = (i, role, shift, axis)
        assert key not in seen
        seen.add(key)
        groups.setdefault((i, role), []).append(valid)
        if role == "B" and shift == "0" and axis == "20" and i in (2616, 2659, 2687):
            for left in (0, 1):
                for right in (0, 1):
                    for grid in (0, 1):
                        lo, hi = -50-5*left, 70-5*right
                        name, gap = exact(y[55+lo:56+hi], lo, hi, -5*grid)[-2:]
                        print(i, left, right, grid, name, "NA" if gap is None else f"{gap:+.4f}")
    assert len(seen) == 216 and len(groups) == 36
    for role in ("B", "A", "earlyB", "earlyA"):
        print("all six", role, sorted(i for (i, r), v in groups.items() if r == role and all(v)))
    print("216 fits agree with integer projections.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
