"""Compare two depth changes on the minute grid of T-5073."""
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "clean-beginning-depth/cases.csv"
DEPTH = ROOT / "whale-minutes/minutes/BLE2018-384.csv.gz"


def require(test, msg):
    if not test:
        raise ValueError(msg)


def scores(a, b, c):
    return [abs(a)-abs(b), abs(b), abs(a)-2*abs(b), abs(a-2*b),
            None if c is None else abs(a)-abs(c)]


def load():
    require(hashlib.sha256(CASES.read_bytes()).hexdigest() ==
            "1df2fdb0170cd1738e570466fce6d17e605fb96bc25ba8c7a887a55bba2c02ef", CASES)
    require(hashlib.sha256(DEPTH.read_bytes()).hexdigest() ==
            "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377", DEPTH)
    depths = {}
    with gzip.open(DEPTH,"rt",newline="") as stream:
        for row in csv.DictReader(stream):
            k = row["recording"],row["whale"],int(row["minute"])
            require(k not in depths,k)
            depths[k] = F(row["depth"]) if row["depth"] else None
    rows, independent = [], defaultdict(list)
    with CASES.open(newline="") as stream:
        data = list(csv.DictReader(stream))
    for i,r in enumerate(data,2):
        file, day, arm = r["recording"], r["day"], r["arm"]
        m = F(r["begin"]) // 60
        require(day == file[:8],i)
        early, prior, before, after = [depths.get((file,r["whale"],m+j)) for j in (-3,-2,-1,1)]
        a = after-before
        require(abs(a-F(r["signed"])) < F(1,100000),i)
        require(abs(abs(a)-F(r["change"])) < F(1,100000),i)
        require((prior is None) == (r["excess"] == ""),i)
        if prior is None:
            continue
        b, c = before-prior, None if early is None else before-early
        values = scores(a,b,c)
        require(abs(values[0]-F(r["excess"])) < F(1,100000),i)
        independent[day,arm].append(2*F(r["excess"])-F(r["change"]))
        rows.append((day,arm,(file,r["begin"]),(file,r["whale"],m),values))
    counts = Counter(r[1] for r in rows)
    require(len(data)==69 and counts=={"clean":33,"faint":18},"cases")
    days = sorted({d for d,k in independent if k=="clean" and (d,"faint") in independent})
    second = mean(mean(independent[d,"clean"])-mean(independent[d,"faint"]) for d in days)
    print("confirmed", len(data), "rows", counts["clean"], counts["faint"], "with earlier step")
    print("scaled contrast from case file alone", second)
    return rows,second


def average(items):
    return [mean(column) if None not in column else None for column in zip(*items)]


def fmt(v):
    return " ".join("NA" if x is None else f"{float(x):+.6f}" for x in v)


def summarize(rows, per_beginning=False):
    groups = defaultdict(lambda:defaultdict(list))
    for day,arm,event,key,values in rows:
        groups[day,arm][event].append(values)
    days = sorted({d for d,k in groups if k == "clean" and (d,"faint") in groups})
    summary = {}
    for d in days:
        for arm in ("clean","faint"):
            pieces = groups[d,arm].values()
            summary[d,arm] = average([average(g) for g in pieces] if per_beginning else
                                     [v for g in pieces for v in g])
    print("per", "beginning" if per_beginning else "case", "paired days", len(days))
    for arm in ("clean","faint"):
        key = [r for r in rows if r[1]==arm]
        for label,sample in [("all",key),("paired",[r for r in key if r[0] in days])]:
            print(" ",arm,label,"cases",len(sample),"beginnings",len({r[2] for r in sample}),
                  "outcomes",len({r[3] for r in sample}))
    if not days:
        return None
    changes = {}
    print("   old_excess prior_abs scaled_excess continuation_error equal_spans")
    for d in days:
        a,b = (summary[d,arm] for arm in ("clean","faint"))
        diff = [x-y if None not in (x,y) else None for x,y in zip(a,b)]
        changes[d] = diff
        print("  ", d, "clean",len(groups[d,"clean"]), "faint",len(groups[d,"faint"]), fmt(diff))
    all_days = average(list(changes.values()))
    require(all_days[0]-all_days[2]==all_days[1],"decomposition")
    print("   mean",fmt(all_days))
    if len(days)>1:
        for day in days:
            print("   omit",day,fmt(average([v for d,v in changes.items() if d!=day])))
    return all_days


if __name__ == "__main__":
    for b in (F("1.5"), F("-1.5"), F(0)):
        require(scores(2*b,b,2*b)==[abs(b),abs(b),0,0,0],"constant movement")
    data, second = load()
    first = summarize(data)
    require(first[2]==second and abs(first[0]-F("40.217"))<F(".001"),"parent contrast")
    require(len({r[0] for r in data if r[1]=="clean"} & {r[0] for r in data if r[1]=="faint"})==4,
            "paired days")
    summarize(data, True)
    common = [r for r in data if r[4][-1] is not None]
    matched = summarize(common)
    summarize(common, True)
    if matched:
        print("support, span, total change",
              fmt([matched[0]-first[0],matched[4]-matched[0],matched[4]-first[0]]))
