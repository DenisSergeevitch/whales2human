"""Reconstruct blocks and report exact path-cover bounds. Standard library."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from fractions import Fraction as F
import hashlib
from itertools import accumulate, combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paths import solve, graph, optimum

FILES = {
    "S19A": (None, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    "SRHGOM": ("gulf-mended/gulf-fast-start/whole.csv",
                "5a6cbf6ae995396a89d5a8328fa619812331eaf3fb02f393633aed58a8e1c864"),
    "SPIPAN200": ("deep-callers/mended/whole.csv",
                   "4955c26697d7bf5331fe4e9422822bde40b667540e210e0df35d23186ac6f9e3"),
}
TAGS = {"sw"+tag for tag in "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()}
TOL = F(2,1000)


def number(text):
    try:
        return F(text)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def row_info(src, group, start, record):
    if src == 'S19A':
        if record["Focal"] not in {"0.0","1.0"}:
            return "role"
        unit = "sw090a+091a" if group in {"sw090a", "sw091a"} else group
        chunk = record["REC"]
        offset = F(0)
    else:
        clock = number(record["clock"])
        if clock is None:
            return "clock"
        unit = (date(1970,1,1) + timedelta(days=clock//86400)).isoformat()
        if src == "SRHGOM" and "_s9" in group[0] and unit >= "2020-04-02":
            return "S9"
        chunk = start//75 if src == "SPIPAN200" else None
        offset = clock-start

    count = number(record["nClicks" if src == "S19A" else "clicks"])
    if count is None or count < 2 or count.denominator != 1:
        return "count"
    n = int(count)
    if src == "S19A":
        gaps = [number(record.get(f"ICI{k}")) for k in range(1, n)]
        if None in gaps:
            return "incomplete"
    else:
        gaps = [number(s) for s in record["gaps"].split()]
        gaps = [v/1000 if v is not None else None for v in gaps]
    if len(gaps) != n-1 or any(g is None or g < F(15,1000) for g in gaps):
        return "gap"
    marks = tuple(accumulate(gaps, initial=start))
    if src == "SPIPAN200" and marks[-1]//75 != chunk:
        return "crossing"
    return unit, chunk, offset, marks


def blocks(src, path, excluded=()):
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[src][1]:
        raise SystemExit(f"Wrong version for {src}")
    groups = defaultdict(list)
    drops, splits = Counter(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line,r in enumerate(csv.DictReader(stream),2):
            if src == "S19A":
                group = r["Tag"]
                if group not in TAGS:
                    drops["tag"] += 1
                    continue
                start = number(r["TsTo"])
            else:
                group = r["deployment"], r["file"]
                start = number(r["start"])
            groups[group].append((start,line,r))
    out = []
    for key, items in sorted(groups.items()):
        frequency = Counter(t for t,_,_ in items)
        if None in frequency:
            drops["missing"] += len(items)
            continue
        previous = None
        for start, idx, record in sorted(items):
            result = "tie" if frequency[start] > 1 else row_info(src,key,start,record)
            if idx in excluded:
                result = "echo"
            if isinstance(result,str):
                drops[result] += 1
                previous = None
                continue
            unit, chunk, offset, marks = result
            reason = None
            if previous is None:
                reason = "begin"
            elif previous[:2] != (unit,chunk):
                reason = "day_or_piece"
            elif abs(offset-previous[2]) > TOL:
                reason = "offset"
            elif start-previous[3] > 10:
                reason = "gap"
            if reason:
                splits[reason] += 1
                out.append((unit,[]))
            out[-1][1].append((idx,marks))
            previous = unit,chunk,offset,start
    assert line-1 == sum(drops.values()) + sum(len(part) for unit,part in out)
    print(src, "input", line-1, "drops", dict(drops), "blocks", dict(splits))
    return out


def screen(panel):
    out = []
    removed = 0
    for unit,part in panel:
        bad = set()
        for (i,x), (j,y) in combinations(part,2):
            if x[-1]+TOL < y[0]:
                continue
            if any(abs(t-s) <= TOL for s in x for t in y):
                bad.update((i,j))
        removed += len(bad)
        pending = []
        for i,x in part:
            if i in bad:
                if pending:
                    out.append((unit,pending))
                pending = []
            else:
                pending.append((i,x))
        if pending:
            out.append((unit,pending))
    print("removed near marks", removed)
    return out


def summarize(src, name, panel, show=False):
    counts = defaultdict(Counter)
    digest = hashlib.sha256()
    example = None
    eps = TOL if name == "relaxed" else None
    for unit,part in panel:
        rows = [(x[0],x[-1],len(x)) for _,x in part]
        n = len(rows)
        k, j, a, b = solve(rows, eps)
        digest.update(str(([idx for idx,_ in part], k, j, a, b)).encode("ascii"))
        counts[unit].update(rows=n, blocks=1, multi=int(k>1), peak=k, no_returns=j,
            links=n-k, charged=a, hit=int(a>0), gap=int(a>j-k), cut=j-k,
            spare_links=max(0,n-k-1), spare=b, spare_hit=int(b>0),
            spare_gap=int(b>max(0,j-k-1)), spare_cut=max(0,j-k-1))
        if b and (not example or n<example[0]):
            example = n, unit, part, rows, k,j,a,b
    summary = Counter()
    for unit,c in sorted(counts.items()):
        summary.update(c)
        print(src,name,unit,c["rows"],c["blocks"],c["multi"],c["links"],c["charged"],
              c["spare_links"],c["spare"],c["spare_hit"])
    print(src,name,"TOTAL",dict(summary))
    print(src,name,"signature",digest.hexdigest())
    for key in ("charged", "spare"):
        v = [c[key] for c in counts.values()]
        if v:
            print(key,"positive units",sum(x>0 for x in v),"/",len(v),
                  "omit range",summary[key]-max(v),summary[key]-min(v))
    if show and example:
        n,unit,part,rows,k,j,a,b = example
        _, paths = optimum(graph(rows,eps),k+1)
        print("shortest spare example",unit,"K J R(K) R(K+1)",k,j,a,b,
              "input header=1", [idx for idx,_ in part], "paths 0-based",paths)


def main(external):
    print("source panel unit rows blocks peak>1 links R(K) spare-links R(K+1) spare-positive-blocks")
    for src,(rel,_) in FILES.items():
        panel = blocks(src, Path(external) if rel is None else HERE.parent/rel)
        summarize(src,"main",panel,True)
        summarize(src,"screen",screen(panel),True)
        summarize(src,"relaxed",panel)


if __name__ == "__main__":
    main(sys.argv[1])
