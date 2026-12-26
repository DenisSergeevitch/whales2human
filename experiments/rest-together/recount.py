"""A second program: no arrays, own reading of the depth file, breaths found one by one. python recount.py DIR"""
import csv
import io
import random
import sys
import zipfile
from datetime import datetime, timezone

WHO = ("4400837", "4405841", "4405963")
z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip")
name = [n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n][0]
end = datetime(2007, 3, 30, 12, tzinfo=timezone.utc).timestamp()
rest, now = {w: [] for w in WHO}, {}
top = {w: [] for w in WHO}                                               # last hour of readings, for the level of the surface
for row in csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8")):
    w = row["individual-local-identifier"]
    if w not in WHO or row["timestamp"] >= "2007-03-30 12":
        continue
    t, d = datetime.fromisoformat(row["timestamp"][:19]).replace(tzinfo=timezone.utc).timestamp(), -float(row["bar:barometric-depth"])
    q = top[w]
    q.append(d)
    if len(q) > 3600:
        del q[:600]
    if len(q) % 60 == 1:
        now.setdefault(w, {"a": None, "max": 0})["zero"] = sorted(q)[len(q) // 50]
    s = now[w]
    d -= s["zero"]
    if d >= 4:
        if s["a"] is None:
            s["a"], s["max"] = t, d
        s["max"] = max(s["max"], d)
    elif s["a"] is not None:
        if t - s["a"] >= 480 and s["max"] <= 60:
            rest[w].append(s["a"])
        s["a"] = None
print({w: len(v) for w, v in rest.items()}, "rests to 30 March noon")
lo = datetime(2007, 3, 27, 19, tzinfo=timezone.utc).timestamp()
pairs = [(a, b) for a in WHO for b in WHO if a != b]


def count(move, window):
    n = 0
    for a, b in pairs:
        k = move[a, b]
        n += sum(any(abs(t - u - k) <= window for u in rest[b]) for t in rest[a] if t > lo)
    return n


random.seed(4)
for window in (30, 120):
    real = count(dict.fromkeys(pairs, 0), window)
    null = []
    for _ in range(2000):
        m = {}
        for a, b in pairs:
            if a < b:
                m[a, b] = random.choice((-1, 1)) * random.uniform(600, 2400)
                m[b, a] = -m[a, b]
        null.append(count(m, window))
    print(f"within {window} s: {real} of {sum(len([t for t in v if t > lo]) for v in rest.values()) * 2}, chance {sum(null) / 2000:.1f}, p {(1 + sum(x >= real for x in null)) / 2001:.4f}")
