"""Second, independent count, written by a fresh agent from the two plans (T-2637 and plan.md here) without depth_gate.py. Counts only.

    python3 second_count.py D        # D holds S19A/<table> and S06/*.mat

Only the four paths below were changed to put the program into this folder.
"""
import collections, csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import numpy as np
import s06

DATA = Path(sys.argv[1])
TABLE = DATA / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
MONTHS = {"מרץ": 3, "מאי": 5}
EPS = 1e-9


def day(text):
    d, m, y = text.strip().split("-")
    return f"{int(y):04d}-{MONTHS.get(m) or int(m):02d}-{int(d):02d}"


# inputs
bad = 0
lines = (HERE / "inputs.sha256").read_text().split("\n")
for line in filter(None, lines):
    h, name = line.split()
    f = TABLE if name.endswith(".csv") else DATA / "S06" / name
    bad += hashlib.sha256(f.read_bytes()).hexdigest() != h
print(f"inputs checked: {len(list(filter(None, lines)))}, mismatches: {bad}")

rows = []
with open(TABLE, newline="", encoding="utf-8-sig") as f:
    for i, r in enumerate(csv.DictReader(f)):
        start = float(r["TsTo"])
        ici = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
        flag = r["Focal"].strip()
        rows.append(dict(i=i, tag=r["Tag"].strip(), date=day(r["Date"]), start=start,
                         end=start + max(float(r["Duration"]), sum(ici)), n=int(float(r["nClicks"])), ici=np.array(ici),
                         wearer=flag != "" and float(flag) == 1, flagless=flag == "", type=r["guy_coda_type"].strip()))
print(f"rows: {len(rows)}, rows without caller flag: {sum(r['flagless'] for r in rows)}")

# credited to the wearers of two tags on one date
double = set()
groups = collections.defaultdict(list)
for r in rows:
    if r["wearer"]:
        groups[r["date"], r["n"]].append(r)
for g in groups.values():
    for x in g:
        for y in g:
            if x["tag"] != y["tag"] and np.all(np.abs(x["ici"] - y["ici"]) <= 0.002 + EPS):
                double.add(x["i"])
print(f"wearer codas credited to two wearers: {len(double)}")

bytag = collections.defaultdict(list)
for r in rows:
    bytag[r["tag"]].append(r)
pairs, excl = [], collections.Counter()
for tag in sorted(bytag):
    codas = sorted(bytag[tag], key=lambda r: (r["start"], r["i"]))
    if not any(c["wearer"] for c in codas):
        print(f"tag without wearer rows, left out: {tag} ({len(codas)} rows)")
        continue
    session, last_end = 0, None
    for c in codas:
        if last_end is not None and c["start"] - last_end >= 60:
            session += 1
        c["session"] = session
        last_end = c["end"] if last_end is None else max(last_end, c["end"])
    mine = [c for c in codas if c["wearer"]]
    for a, b in zip(mine, mine[1:]):
        if a["session"] != b["session"]:
            excl["(not a pair: different sessions)"] += 1
            continue
        gap = b["start"] - a["end"]
        if gap > 30:
            excl["more than 30 s apart"] += 1
        elif gap < 0:
            excl["b starts before a ends"] += 1
        elif a["i"] in double or b["i"] in double:
            excl["coda credited to two wearers"] += 1
        elif not a["type"] or not b["type"]:
            excl["without a type"] += 1
        elif any(c["flagless"] and a["start"] < c["start"] < b["start"] for c in codas):
            excl["row without caller flag between"] += 1
        else:
            ans = any(not c["wearer"] and a["start"] + 0.15 < c["start"] < b["start"] - 0.15 for c in codas)
            pairs.append(dict(tag=tag, date=a["date"], session=(tag, a["session"]), a=a, b=b, answered=ans,
                              repeat=a["type"] == b["type"]))

un = [p for p in pairs if not p["answered"]]
an = [p for p in pairs if p["answered"]]
print("\n== 1. Pairs of T-2637 ==")
print(f"pairs {len(pairs)}, unanswered {len(un)}, answered {len(an)}")
print(f"tags {len({p['tag'] for p in pairs})}, dates {len({p['date'] for p in pairs})}, sessions {len({p['session'] for p in pairs})}")
print("exclusions (applied in this order):")
for k in ["(not a pair: different sessions)", "more than 30 s apart", "b starts before a ends", "coda credited to two wearers",
          "without a type", "row without caller flag between"]:
    print(f"  {k}: {excl[k]}")
print("date        pairs unanswered answered")
for d in sorted({p["date"] for p in pairs}):
    s = [p for p in pairs if p["date"] == d]
    print(f"{d}  {len(s):5d} {sum(not p['answered'] for p in s):10d} {sum(p['answered'] for p in s):8d}")

# depth
with open(HERE.parents[0] / "behaviour-labels" / "deployments.csv", newline="") as f:
    on_whale = {r["tag"]: float(r["on_whale_s"]) for r in csv.DictReader(f)}
records = {}


def record(name):
    if name not in records:
        found = [f for s in ("prh10", "prh13") for f in (DATA / "S06").glob(f"{name}{s}.mat")]
        if not found:
            records[name] = None
        else:
            assert len(found) == 1
            m = s06.loadmat(found[0], variable_names=["p", "fs"])
            records[name] = (np.ravel(m["p"]).astype(float), float(np.ravel(m["fs"])[0]))
    return records[name]


for p in pairs:
    name = f"sw{p['date'][2:4]}_{p['tag'][2:]}"
    ta, tb = p["a"]["start"], p["b"]["start"]
    rec = record(name)
    if rec is None:
        band = "other: no depth file"
    elif ta < on_whale[name]:
        band = "other: before the tag was on the whale"
    elif int(tb * rec[1]) >= len(rec[0]):
        band = "other: after the end of the record"
    elif name == "sw15_078c" and tb > 16346:
        band = "other: 078c after 16,346 s"
    else:
        x = rec[0][int(ta * rec[1]):int(tb * rec[1]) + 1]
        if np.isnan(x).any():
            band = "other: depth is NaN"
        elif np.all((x >= 2) & (x <= 200)):
            band = "listed"
        elif np.all(x < 2):
            band = "surface"
        elif np.all(x > 200):
            band = "other: deeper than 200 m (whole stretch)"
        elif np.any(x > 200):
            band = "other: deeper than 200 m (stretch crosses 200 m)"
        else:
            band = "other: crosses the upper limit (2 m)"
    p["band"] = band

print("\n== 2. Pairs by band ==")
print(f"{'band / reason':52s} total unanswered answered")


def line(label, s):
    print(f"{label:52s} {len(s):5d} {sum(not p['answered'] for p in s):10d} {sum(p['answered'] for p in s):8d}")


for k in ["listed", "surface", "other: deeper than 200 m (whole stretch)", "other: deeper than 200 m (stretch crosses 200 m)",
          "other: crosses the upper limit (2 m)", "other: before the tag was on the whale", "other: after the end of the record",
          "other: 078c after 16,346 s", "other: no depth file", "other: depth is NaN"]:
    line(k, [p for p in pairs if p["band"] == k])
line("deeper than 200 m, both kinds together", [p for p in pairs if p["band"].startswith("other: deeper")])
line("all other", [p for p in pairs if p["band"].startswith("other")])
line("all", pairs)
listed = [p for p in pairs if p["band"] == "listed"]
ok = [d for d in {p["date"] for p in listed}
      if min(sum(p["date"] == d and p["answered"] == v for p in listed) for v in (False, True)) >= 5]
print(f"support: dates with >= 5 listed pairs of each kind: {len(ok)}")


def rr(s):
    return f"{sum(p['repeat'] for p in s)}/{len(s)}"


def split(s):
    return [p for p in s if not p["answered"]], [p for p in s if p["answered"]]


sets = {"all pairs": pairs, "listed": listed, "surface": [p for p in pairs if p["band"] == "surface"],
        "other": [p for p in pairs if p["band"].startswith("other")]}
print("\n== 3. Raw repeats / pairs ==")
print(f"{'set':12s} unanswered answered")
for k, s in sets.items():
    u, a = split(s)
    print(f"{k:12s} {rr(u):>10s} {rr(a):>8s}")
print("listed by date")
for d in sorted({p["date"] for p in pairs}):
    u, a = split([p for p in listed if p["date"] == d])
    print(f"{d}  {rr(u):>10s} {rr(a):>8s}")

print("\n== 4. Raw difference, unanswered minus answered, percentage points ==")
for k in ("all pairs", "listed"):
    u, a = split(sets[k])
    print(f"{k}: {100 * (sum(p['repeat'] for p in u) / len(u) - sum(p['repeat'] for p in a) / len(a)):+.4f}")

print("\n== Checks on readings ==")
print(f"pairs whose b ends after the record: {sum(record(f'sw{p['date'][2:4]}_{p['tag'][2:]}') is not None and int(p['b']['end'] * record(f'sw{p['date'][2:4]}_{p['tag'][2:]}')[1]) >= len(record(f'sw{p['date'][2:4]}_{p['tag'][2:]}')[0]) for p in pairs)}")
print(f"078c pairs with a before 16,346 s and b after: {sum(p['tag'] == 'sw078c' and p['a']['start'] <= 16346 < p['b']['start'] for p in pairs)}")
print(f"all repeats: {rr(pairs)}")
