"""T-789. Necessary annotation changes in fixed S19A links. No pair is added."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from runpy import run_path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

pairs = run_path(str(Path(__file__).with_name("quietjoin_pairs.py")))
SEC, MS = pairs["SEC"], pairs["MS"]


def verify(raw, quartet, edits, margin):
    # Check endpoints in unrounded decimal seconds. Independently count
    # votes for the two possible assignments. Missing flags vote for neither.
    records = [raw[r.row] for r in quartet]
    start = [Decimal(r["TsTo"]) for r in records]
    end = [s + sum(Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
           for s, r in zip(start, records)]
    overlap = min(min(end[i:i+2]) - max(start[i:i+2]) for i in (0, 2))
    assert abs(overlap + Decimal(margin)/SEC) < Decimal(".00000001")
    votes = Counter()
    for i, r in enumerate(records):
        if r["Focal"]:
            votes[(i in (0, 3)) == bool(int(float(r["Focal"])))] += 1
    assert 4 - max(votes[True], votes[False]) == edits


def run(path):
    rows = list(pairs["catalogue"](path, "S19A"))
    with path.open(encoding="utf-8-sig") as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    by_tag = defaultdict(list)
    for c in rows:
        by_tag[c.tag].append(c)
    pools, conflicts = pairs["pair_sets"](rows, "S19A")
    links = 0
    output = []
    for tags, pool in pools.items():
        peak = Counter(round((b.times[0]-a.times[0])/SEC) for a,b,_ in pool).most_common()
        if not peak or peak[0][1] < 5 or (len(peak)>1 and peak[1][1]==peak[0][1]):
            continue
        matched = [(a,b) for a,b,_ in pool
                   if abs(b.times[0]-a.times[0]-peak[0][0]*SEC) <= 1.5*SEC]
        n = Counter(c for pair in matched for c in pair)
        unique = [(a,b) for a,b in matched if n[a]==n[b]==1]
        links += len(unique)
        for (x,y),(u,v) in combinations(unique,2):
            if x.rec != u.rec or y.rec != v.rec:
                continue
            views = ((x,u), (y,v))
            if min(abs(j.times[0]-k.times[0]) for j,k in views) > 2*SEC:
                continue
            four = (x,u,y,v)
            flags = [r.own for r in four]
            cost = min(sum(f != t for f,t in zip(flags, (h,not h,not h,h)))
                       for h in (True,False))
            gap = max(max(j.times[0],k.times[0])-min(j.times[-1],k.times[-1])
                      for j,k in views)
            verify(raw, four, cost, gap)
            reasons = set()
            if any("_" not in r.rec for r in four):
                reasons.add("REC")
            if conflicts.intersection(four):
                reasons.add("credit")
            for j,k in views:
                lo,hi = min(j.times[0],k.times[0]),max(j.times[-1],k.times[-1])
                if hi-lo > 2*SEC:
                    reasons.add("span")
                for r in by_tag[j.tag]:
                    if r not in (j,k) and r.times[0]<=hi and r.times[-1]>=lo:
                        reasons.add(f"third-{r.row}")
                    for t in (j,k):
                        if r in (j,k) and r.row <= t.row:
                            continue
                        delta = min(abs(a-b) for a,b in product(t.times,r.times))
                        if delta <= 2*MS:
                            reasons.add(f"near-{t.row}/{r.row}@{delta/MS:.4f}")
            ids = tuple(r.row for r in four)
            print(tags[0][:5], *ids, "".join("?" if f is None else str(int(f)) for f in flags),
                  cost, f"{gap/MS:+.4f}", *sorted(reasons))
            if cost == 1 and gap < 0 and not reasons:
                targets = [(True,False,False,True),(False,True,True,False)]
                changes = [[r for r,w in zip(four,tar) if r.own!=w] for tar in targets]
                changed, = min(changes,key=len)
                print("one-field candidate",changed.tag,changed.row,"IDN",changed.ident)
            output.append((tags[0][:5],cost,gap,not reasons,ids))
    print("deployment names", sorted({(c.tag,raw[c.row]["Name"]) for c in rows
                                        if c.tag.startswith("sw090")}))
    print("unique links, close, overlapping, reciprocal overlaps", links,len(output),
          sum(g<0 for d,e,g,q,i in output),sum(e==0 and g<0 for d,e,g,q,i in output))
    for clean in (False,True):
        sub = [(d,e,g,i) for d,e,g,q,i in output if q or not clean]
        print("fixed vetoes applied", clean)
        for day in sorted({r[0] for r in output}):
            a = [(e,g,i) for d,e,g,i in sub if day==d]
            overlaps = [(e,i) for e,g,i in a if g<0]
            misses = [(g/MS,i) for e,g,i in a if not e and g>=0]
            print(day,len(a),len(overlaps),min(overlaps,default=None),
                  len(misses),min(misses,default=None))
        for edits, limit in [(0,0),(1,0),(0,2*MS),(1,2*MS)]:
            candidates = [(d,i) for d,e,g,i in sub if e<=edits and g<limit]
            print("at most",edits,"edits, gap below",limit/MS,"ms",
                  len(candidates),"pairs, other dates",
                  sorted({d for d,i in candidates}-{"sw091","sw119"}))


def archive(path, known):
    if sha256(path.read_bytes()).hexdigest() != '0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8':
        raise ValueError("Expected S28V v1")
    with ZipFile(path) as f:
        names = [s.get("name") for s in ET.fromstring(f.read("xl/workbook.xml")).findall(".//{*}sheet")]
        index = names.index("FULL") + 1
        text = ["".join(x.itertext()) for x in ET.fromstring(f.read("xl/sharedStrings.xml"))]
        tags = Counter()
        total = 0
        for _,r in ET.iterparse(f.open(f"xl/worksheets/sheet{index}.xml")):
            if not r.tag.endswith("}row"):
                continue
            if r.get("r")=="1":
                print("FULL columns",*[text[int(x.findtext("{*}v"))] for x in r])
            elif r.findtext("{*}c/{*}v"):
                total += 1
                for x in r:
                    if x.get("r")=="B"+r.get("r") and x.get("t")=="s":
                        rec = text[int(x.findtext("{*}v"))]
                        if rec.lower().startswith("sw"):
                            tags[rec[:6]] += 1
            r.clear()
        print("FULL rows",total,"sw prefixes",sorted(tags.items()))
        print("prefixes absent from S19A",sorted(set(tags)-known))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
    if len(sys.argv)>2:
        archive(Path(sys.argv[2]), {r.tag for r in pairs["catalogue"](Path(sys.argv[1]),"S19A")})
