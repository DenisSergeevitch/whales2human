"""Independent counts and loss arithmetic for T-243. Read --details from stdin."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from scipy.io import loadmat


def checked(name, expected):
    data = (Path(sys.argv[1]) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(name)
    return zipfile.ZipFile(io.BytesIO(data))


def recount(clicks):
    # One vote per intact triple. Codes are twice the points awarded.
    votes = Counter()
    for (t0, _, c0), (t1, l1, c1), (t2, l2, c2) in zip(clicks, clicks[1:], clicks[2:]):
        g, h = round(10000*(t1-t0)), round(10000*(t2-t1))
        if c0 or c1 or c2 or min(g, h) < 120 or max(g, h) > 2000:
            continue
        if g == h or l1 == l2:
            votes[1] += 1
        elif (h < g) == (l2 < l1):
            votes[2] += 1
        else:
            votes[0] += 1
    n = sum(votes.values())
    return n, (votes[2]+votes[1]/2)/n, (votes[2], votes[1], votes[0])


def main():
    records = [line.split() for line in sys.stdin if line.startswith("case sw17_")]
    if not records:
        raise ValueError("Pipe the transfer run with --details to this script")
    used = {key for r in records for key in r[1:4]}
    # UTC seconds on the deployment day. Use integer tenths for the source audit.
    starts = {"sw17_182a": 60953, "sw17_182b": 62236, "sw17_186a": 61431, "sw17_186b": 83338}
    on, off, missing, local = {}, {}, set(), {}
    with checked("buzz.zip", "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5") as z:
        for line in csv.reader(io.StringIO(z.read("IsojunnoMiller_2018_btab.csv").decode())):
            key, tag, start, dur = line[:4]
            if tag not in starts:
                continue
            local[key] = float(start)
            on[key] = 10*starts[tag] + round(10*local[key])
            off[key] = on[key] + round(10*float(dur))
            if line[8] == "NA" or not math.isfinite(float(line[8])):
                missing.add(key)
    print("used with unavailable peak", sorted(used & missing))
    counted = {}
    with checked("clicks-3.zip", "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4") as z:
        for tag in starts:
            m = loadmat(io.BytesIO(z.read("C_table_"+tag+".mat")))
            t, level, clip = [m[k].ravel().tolist() for k in ("sfromtot", "ppeak", "clipped")]
            for key in sorted(used):
                if not key.startswith(tag):
                    continue
                i, j = (bisect_left(t, local[key]+s) for s in (0, 4))
                if not all(map(math.isfinite, level[i:j])):
                    raise ValueError(key)
                counted[key] = recount(list(zip(t[i:j], level[i:j], clip[i:j])))
    sets = defaultdict(list)
    for r in records:
        b, p, a = r[1:4]
        if off[a] != on[b] - round(10*float(r[4])):
            raise ValueError(f"clock {b}")
        for key, n, q in zip((b, p, a), r[5:8], r[8:11]):
            if counted[key][0] != int(n) or abs(counted[key][1]-float(q)) > 1e-10:
                raise ValueError(f"recount {key}")
        # Post hoc: no intervening start on either tag before this forecast.
        later = any(k[:8] == b[:8] and off[a] <= t < on[b] for k, t in on.items())
        base, update = map(float, r[14:16])
        actual = counted[b][1]
        for name, keep in [("all", True), ("finite", not missing.intersection([b, p, a])),
                           ("next", off[p] < off[a] and not later)]:
            if keep:
                sets[name, b[:8]].append((b[:9], (base-actual)**2, (update-actual)**2))
    print("unique prefixes", len(counted))
    for key in ("sw17_186a_62", "sw17_186b_51", "sw17_186b_52", "sw17_186b_60"):
        print(key, "agree/tie/opposite", counted[key][2])
    for label, sample in sorted(sets.items()):
        tags = sorted({s[0] for s in sample})
        loss = [mean(mean(s[i] for s in sample if s[0] == t) for t in tags) for i in (1, 2)]
        print(*label, "n", len(sample), "closer", sum(a < b for _, b, a in sample),
              "MSE", *loss)


if __name__ == "__main__":
    main()
