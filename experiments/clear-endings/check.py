"""Independent match search by SQL join and absolute mark arrays."""
import csv
import hashlib
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = (HERE / "plan.md").read_text()


def read(path):
    content = path.read_bytes()
    assert f"| {path.name} | {hashlib.sha256(content).hexdigest()} |" in DOC
    return csv.DictReader(content.decode().splitlines())


def array(start, gaps):
    # Compute each offset by summing the prefix in ms, rounded to tenths.
    return [round((1000*float(start)+sum(gaps[:i]))*10) for i in range(len(gaps)+1)]


db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE earlier(id, sea, rec, file, t);
CREATE TABLE cat(id, sea, rec, file, t);
""")
primary, partners, short = {}, {}, {}
parent = HERE.parent / "own-clicks"
for n in (1, 2):
    for i, row in enumerate(read(parent / f"calls-{n}.csv"), 2):
        label = f"{n}:{i}"
        ts = array(row["start"], [float(x) for x in row["gaps_ms"].split()])
        db.execute("INSERT INTO earlier VALUES(?,?,?,?,?)",
                   (label, row["sea"], row["deployment"], row["file"], ts[0]))
        primary[label] = ts
        key = (row["file"], ts[0])
        assert key not in partners
        partners[key] = label
secondary = {}
for n in (1, 2):
    for row in read(parent / f"others-{n}.csv"):
        ts = array(row["start"], list(map(float, row["second_gaps_ms"].split())))
        secondary[partners.pop((row["file"], ts[0]))] = ts
assert not partners

for sea in ("gulf", "pacific"):
    for row in read(Path(sys.argv[1]) / f"codas-{sea}.csv"):
        if row["grade"] == "clear" and int(row["nClicks"]) >= 5:
            x = array(row["start_s"], [1000*float(row["ICI"+str(i)]) for i in range(
                1, int(row["nClicks"]))])
            short[row["coda"]] = x
            db.execute("INSERT INTO cat VALUES(?,?,?,?,?)",
                       (row["coda"], sea, row["recorder"], row["recording"], x[0]))
    # Validate omitted-file pins too, since the first program reports their grades.
    read(Path(sys.argv[1]) / f"left-out-{sea}.csv")

log = (HERE / "result.txt").read_text().splitlines()
for sea in ("gulf", "pacific"):
    cases = defaultdict(list)
    for c, x in db.execute("""
        SELECT cat.id, earlier.id FROM cat JOIN earlier USING(sea, rec, file)
        WHERE cat.sea=? AND ABS(cat.t-earlier.t) < 40
    """, (sea,)):
        k = len(short[c])
        if min(len(primary[x]), len(secondary[x])) >= k:
            err = max(abs(a-b) for times in (primary[x], secondary[x])
                      for a, b in zip(short[c], times))
            if err < 40:
                cases[c].append((x, err))
    near = [s for s in log if s.startswith("clear ")][int(sea == "pacific")]
    assert sum(len(v) == 1 for v in cases.values()) == int(near.split()[5])
    events = []
    for cid, choices in cases.items():
        if len(choices) != 1:
            continue
        key, err = choices[0]
        k = len(short[cid])
        both = 0
        for a, b in zip(primary[key], secondary[key]):
            if abs(a-b) >= 40:
                break
            both += 1
        if both >= 10 and both-k >= 3:
            events.append(cid)
            assert any(line.startswith(f"{cid} {key} ") for line in log)
            print(cid, key, "max catalogue difference ms", err/10, "readers agree through", both)
    assert len(events) == int(near.split()[7])
    print(sea, "verified", len(events))
