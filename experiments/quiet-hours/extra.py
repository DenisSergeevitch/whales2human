"""Rule 12: what is reported without a vote. Only after judge.py score.

    python3 extra.py WORK NAME [NAME ...]"""
import csv
import random
import sys
from pathlib import Path

import numpy as np

import judge as J
import table as T

OLD = T.HERE.parent / "slow-listeners"


def main(work, names):
    D = J.Data(work, names)
    q = D.starts[0]
    x = D.cases(0, D.own())
    R, B, L = T.load(Path(work), names)
    rec = q["rec"][x[:, 5].astype(int)]
    row = x[:, 6].astype(int)
    rows = [(n, v) for n in D.rec for v in T.beginnings(B.get((0, n), []), 1e9)]
    day = D.minute // 1440
    J.line("all", x)
    J.line("rows of 7 clicks or more, scatter under 0.05", x[[rows[i][1]["clicks"] >= 7 and rows[i][1]["scatter"] < 0.05 for i in row]])

    read = {}                                                         # every recording read here or by T-2038: has it a row
    for n in names:
        for r in T.csv.DictReader(T.gzip.open(Path(work) / n / "recordings.csv.gz", "rt")):
            read[r["recording"]] = (0, r["recording"]) in B
    old = set()
    for s in ("2022", "2024"):
        p = {r["recording"] for r in csv.DictReader(open(OLD / f"{s}-bouts.csv"))}
        old |= p
        read.update({r["recording"]: r["recording"] in p for r in csv.DictReader(open(OLD / f"{s}-recordings.csv"))})
    at = {}
    for r in T.csv.DictReader(T.gzip.open(Path(work) / "inputs.csv.gz", "rt")):
        at.setdefault(r["recording"].split(".")[0], []).append((T.slow.minute(r["recording"]), r["recording"]))
    at = {k: (np.array([m for m, _ in sorted(v)]), [n for _, n in sorted(v)]) for k, v in at.items()}

    def fresh(i):
        m, n = at[D.rec[i].split(".")[0]]
        a, b = np.searchsorted(m, [D.minute[i] - 30, D.minute[i]])
        return b > a and all(read.get(z) is False for z in n[a:b])
    first = {D.rec[i]: fresh(i) for i in set(rec)}
    earliest = {n: min(v["begin"] for v in B[0, n]) for n in D.rec if (0, n) in B}
    k = np.array([first[D.rec[i]] and abs(rows[j][1]["begin"] - earliest[D.rec[i]]) < 0.01 for i, j in zip(rec, row)])
    J.line("first row, all of the 30 minutes before read and empty", x[k])
    days = {T.slow.minute(n) // 1440 for n in old}
    J.line("dates without a published row", x[[day[i] not in days for i in rec]])
    hours = {(n.split(".")[0], T.slow.minute(n) // 60) for s in ("2022", "2024") for n in (r["recording"] for r in csv.DictReader(open(OLD / f"{s}-recordings.csv")))}
    near = np.array([any((D.rec[i].split(".")[0], D.minute[i] // 60 + h) in hours for h in (-1, 1)) for i in rec])
    J.line("next to an hour that T-2038 read", x[near])
    J.line("not next to one", x[~near])
    for name, u in (("days drawn", day), ("months drawn", np.array([int(n.split(".")[1][:6]) for n in D.rec]))):
        y = x.copy()
        y[:, 0] = np.unique(u[rec], return_inverse=True)[1]
        J.line(name, y)
    c = [(D.week[i], b[a:a + 12].mean() - b[a - 12:a].mean()) for i, n in enumerate(D.rec) if (0, n) in B for v in T.beginnings(B[0, n], R[n]) for a in [int(round(v["begin"] / 5))]
         for w, g, _, s, _ in L[0, n] if w == "caller" and abs(J.turn(g - v["bearing"])) < 0.1 for b in [(s >= 2).astype(float)]]
    J.line("the caller's own usual clicks", np.array(c))
    early = x[:, 4] >= 30
    m = np.concatenate([D.cases(0, D.moved(random.Random(i))) for i in range(400)])
    J.line("30 clicks or more before the beginning", x[early])
    print(f"    the same at moved rows {m[m[:, 4] >= 30, 1].mean():+.4f}; under 30 before: {x[~early, 1].mean():+.4f}, {(~early).mean():.3f} of the cases, at moved rows {m[m[:, 4] < 30, 1].mean():+.4f}, {(m[:, 4] < 30).mean():.3f}")
    up = x[:, 7] > 0
    print(f"    clicking before and silent after {np.mean(up & (x[:, 7] + x[:, 1] < 0.01)):.3f}, at moved rows {np.mean((m[:, 7] > 0) & (m[:, 7] + m[:, 1] < 0.01)):.3f}; silent before and clicking after {np.mean(~up & (x[:, 1] > 0)):.3f}, {np.mean((m[:, 7] == 0) & (m[:, 1] > 0)):.3f}")
    where = {p.stem: p for n in names for p in (Path(work) / n / "clicks").glob("*.npz")}
    left = total = 0
    rng, z = np.random.default_rng(0), []
    for n in sorted(k[1] for k in B if k[0] == 0):
        t, az, snr, low, noise = T.located(where[n])
        total += len(B[0, n])
        left += len(T.slow.bouts(t, az, snr, low, rng))
        for v in T.beginnings(B[0, n], R[n]):
            a = int(v["begin"])
            z.append(np.median(noise[a:a + 60]) - np.median(noise[a - 60:a]))
    print(f"    rows left when every slow click is moved by up to 2 s: {left} of {total}")
    print(f"    noise in the clicks' band, minute after minus minute before: {np.mean(z):+.2f} dB, 90% between {np.percentile(z, 5):+.2f} and {np.percentile(z, 95):+.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
