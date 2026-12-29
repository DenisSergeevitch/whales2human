"""One vote per matched coda, with all controls and deletions recomputed."""
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction
from pathlib import Path
import math
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recurring-tracks"))
from records import load, send

Row = namedtuple("Row", "trial arm field early row status n b c joint witness lost all prior k w l i")
ARMS = ("uncut", "independent", "cue20", "field20", "field10", "blackout")
DROP = "1705-264"


def score(rows, omit=""):
    by_field = Counter()
    size = [0, 0]
    excess = [0, 0]
    independent = lost = 0
    contributions = Counter()
    # Sixtieths represent all denominators k and k*(k-1) exactly.
    for r in rows:
        if r.field == omit or r.status != "ok":
            continue
        change = 60*r.witness - (60//r.k)*r.w
        size[r.early] += 1
        excess[r.early] += change
        if not r.early:
            by_field[r.field] += 1
            contributions[r.field] += change
            independent += 60*r.witness - (60//(r.k*(r.k-1)))*r.i
            lost += 60*r.lost - (60//r.k)*r.l
    d = Fraction(excess[0], 60*size[0]) if size[0] else None
    if sum(n >= 5 for n in by_field.values()) < 3 or not size[1]:
        verdict = "unsupported"
    elif d < Fraction(1,20):
        verdict = "small"
    elif independent <= 0:
        verdict = "independent"
    elif max(contributions.values()) >= excess[0]:
        verdict = "deletion"
    elif 2*excess[1]*size[0] >= excess[0]*size[1]:
        verdict = "early"
    elif 2*lost >= excess[0]:
        verdict = "loss"
    else:
        verdict = "pass"
    return d, verdict


def rate(n):
    p, z = n/100, 1.96
    center = (p+z*z/200)/(1+z*z/100)
    width = z*math.sqrt(p*(1-p)/100+z*z/40000)/(1+z*z/100)
    return f"{n}/100 [{100*(center-width):.1f},{100*(center+width):.1f}]"


def show(rows):
    for early in (0,1):
        pool = [r for r in rows if r.early == early]
        assert sorted(r.row for r in pool) == list(range(1,845))
        print("early" if early else "actual", dict(Counter(r.status for r in pool)))
        matched = [r for r in pool if r.status == "ok"]
        print("matched sizes", sorted(Counter(r.n for r in matched).items()))
        print("field n B C underway joint W matched-W independent lost matched-lost all-paused")
        for field in sorted({r.field for r in matched}) + ["total"]:
            a = [r for r in matched if field in (r.field,"total")]
            print(field, len(a), *(sum(getattr(r,f) for r in a)
                                  for f in ("b","c","prior","joint","witness")),
                  f"{sum(r.w/r.k for r in a):.3f}", f"{sum(r.i/(r.k*(r.k-1)) for r in a):.3f}",
                  sum(r.lost for r in a), f"{sum(r.l/r.k for r in a):.3f}", sum(r.all for r in a))
        print("joint rows", [(r.row,r.n,r.status,r.witness) for r in pool if r.joint])
    for omit in [""] + sorted({r.field for r in rows if r.status=="ok"}):
        d, outcome = score(rows, omit)
        print("omit", omit or "none", f"{100*float(d):+.4f} pp", outcome)


def report(stream, folder):
    runs = defaultdict(list)
    cuts = defaultdict(Counter)
    for line in stream:
        if line.startswith("cut "):
            _, trial, arm, field, n = line.split()
            cuts[int(trial), int(arm)][field] += int(n)
            continue
        r = Row(*(s if j in (2,5) else int(s) for j,s in enumerate(line.split())))
        runs[r.trial,r.arm].append(r)
    assert set(cuts)=={(k,a) for k in range(100) for a in range(6)}
    real = runs[-1,0]
    show(real)
    with (folder/"cases.tsv").open("w") as f:
        print(*Row._fields[2:], file=f, sep="\t")
        for r in sorted(real, key=lambda a:(a.early,a.row)):
            if r.status in ("ok","unmatched"):
                print(*r[2:], file=f, sep="\t")
    with (folder/"trials.tsv").open("w") as f:
        print("omit","arm","trial","n","W","D","decision","fields_cut","marks_removed",file=f,sep="\t")
        for omit in ("",DROP):
            observed = score(real,omit)[0]
            print("omit",omit or "none","passes, unsupported, D <= observed (Wilson %), undefined, gates")
            for arm,name in enumerate(ARMS):
                decisions = Counter()
                low = missing = 0
                for k in range(100):
                    data = runs[k,arm]
                    d, gate = score(data,omit)
                    decisions[gate] += 1
                    if d is None:
                        missing += 1
                    elif d <= observed:
                        low += 1
                    a = [r for r in data if not r.early and r.field!=omit and r.status=="ok"]
                    removed = [n for field,n in cuts[k,arm].items() if field!=omit and n]
                    print(omit or "none",name,k,len(a),sum(r.witness for r in a),
                          d,gate,len(removed),sum(removed),file=f,sep="\t")
                print(name, rate(decisions["pass"]),rate(decisions["unsupported"]),
                      rate(low),missing,dict(decisions))


if __name__ == "__main__":
    executable = Path(sys.argv[1]).resolve()
    records, _ = load(Path.cwd())
    with tempfile.TemporaryFile() as raw, tempfile.TemporaryFile(mode="w+t") as output:
        send(raw,records)
        raw.seek(0)
        subprocess.run([executable],stdin=raw,stdout=output,check=True)
        output.seek(0)
        report(output,executable.parent)
