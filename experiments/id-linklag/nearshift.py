"""Aggregate timing-only sensitivity to constant offset and raw A onset."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
import io
from pathlib import Path
import runpy
import sys

P = runpy.run_path(str(Path(__file__).resolve().parents[1]/"coda-sequence-links"/"panel.py"))
# #3643 support start, line intercept, ppm and constant offset
CLOCKS = {
    "sw119": "4692.779 1870.173133 -1.181 1870.173055",
    "sw090": "5987.938 1449.802221 -5.789 1449.799275",
    "sw091": "8222.427 2011.473146 -6.208 2011.428742",
}


def offers(path):
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig",newline="") as stream:
        for i,r in enumerate(csv.DictReader(stream),2):
            tag = r["REC"].strip()[:6]
            if tag not in P["parent"].TAG_DATE:
                continue
            try:
                n = int(r["nClicks"])
                if n not in (4,5,6):
                    continue
                start = D(r["TsTo"])
                gaps = [D(r[f"ICI{k}"]) for k in range(1,n)]
            except (ValueError,TypeError,InvalidOperation):
                continue
            if (start.is_finite() and all(x.is_finite() and x>0 for x in gaps)
                and not P["parent"].touches(tag,start,start+sum(gaps))):
                tags[tag][i] = start
    return tags


def main(path):
    with redirect_stdout(io.StringIO()):
        rows,refs,_,_ = P["rebuild"](path)
    tags = offers(path)
    assert all(tags[r.tag][i]==r.start for i,r in rows.items())
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(("date_ordinal model step query n reference rival multiple correct wrong absent "
                  "lost_ref gained_ref changed_rivals").split())
    for day,(prefix,params) in enumerate(CLOCKS.items(),1):
        t0,base,ppm,constant = map(D,params.split())
        roster = [(i,j) for i,j in refs if rows[i].tag==prefix+"a"]
        b = tags[prefix+"b"]
        benchmark = {}
        for step in (True,False):
            a = {i:x+(D("11.23") if step and prefix=="sw091" and x>6432 else 0)
                 for i,x in tags[prefix+"a"].items()}
            for model in ("line","constant"):
                pred = {i:x-(base+(x-t0)*ppm/D(1000000) if model=="line" else constant)
                        for i,x in a.items()}
                matches = defaultdict(set)
                for i,x in pred.items():
                    for j,y in b.items():
                        if abs(x-y)<=D(".100"):
                            matches[i].add(j)
                            matches[j].add(i)
                for side in (0,1):
                    stats = []
                    for edge in roster:
                        q,r = edge[side],edge[1-side]
                        hits = matches[q]
                        present, rivals = r in hits,hits-{r}
                        original, others = benchmark.setdefault(q,(present,rivals))
                        stats.append((1,present,bool(rivals),len(rivals)>1,hits=={r},
                                      not present and len(rivals)==1,len(rivals)==1,
                                      original and not present,present and not original,others!=rivals))
                    out.writerow([day,model,int(step),"AB"[side],*map(sum,zip(*stats))])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
