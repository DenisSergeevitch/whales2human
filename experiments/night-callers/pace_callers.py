"""Shared pace (T-1978) and shared course (T-1976) without the night callers of Virginia canyons. No vote, after #3654 by @codeproger: beside the recorders there
something unseen clicks every 1.5 to 2 s, mostly by night. Our tables take it for a slow whale, and two of them for two whales of a like pace.

    python3 pace_callers.py        needs numpy, scipy and numba as ../adeon/pace.py"""
import csv
import gzip
import io
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ADEON = HERE.parent / "adeon"
sys.path.insert(0, str(ADEON))
import far  # noqa: E402
import length  # noqa: E402
import pace  # noqa: E402

SLOW = 1.4                                                 # s, our own limit, for all recorders


def without(name, folder):
    rows = list(csv.DictReader(open(ADEON / name)))
    keep = [r for r in rows if float(r["pace"]) < SLOW]
    with open(Path(folder) / name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(keep)
    return f"{len(rows) - len(keep)} of {len(rows)} whales", str(Path(folder) / name)


def lines(f, *a, words):
    out = io.StringIO()
    with redirect_stdout(out):
        f(*a)
    return [x for x in out.getvalue().splitlines() if x.strip().startswith(words)]


def lone(name, limit):
    """how much more slowly whales with no other in the recording click: means of station-days, compared within a recorder, weighed by their number"""
    rows = [r for r in csv.DictReader(open(ADEON / name)) if float(r["pace"]) < limit]
    c, day, unit = Counter(r["recording"] for r in rows), defaultdict(list), defaultdict(lambda: ([], []))
    for r in rows:
        day[r["station_day"][:-8] + r["recording"].split(".")[0], r["station_day"], c[r["recording"]] > 1].append(np.log(float(r["pace"])))
    for (u, _, company), v in day.items():
        unit[u][company].append(np.mean(v))
    w = np.array([(np.mean(a) - np.mean(b), 1 / (1 / len(a) + 1 / len(b)), u.startswith("vac")) for u, (a, b) in unit.items() if a and b])
    slower = lambda k: 100 * np.expm1(np.average(w[k, 0], weights=w[k, 1]))      # noqa: E731
    return f"{slower(w[:, 1] > 0):+.1f}%, at Virginia canyons {slower(w[:, 2] == 1):+.1f}%"


def course():
    """the pairs of T-1976 with one that clicks slowly, and the likeness without them"""
    pace_of = {(r["recording"], r["station_day"], r["whale"]): float(r["interval_s"]) for f in ("far-whales.csv", "far-first-whales.csv") for r in csv.DictReader(open(ADEON / f))}
    for name, table, site in (("2018-2019", "far-test", "vac"), ("2019-2020", "far-development", "vac")):
        F, out = defaultdict(lambda: defaultdict(list)), []
        for r in csv.DictReader(gzip.open(ADEON / f"{table}.csv.gz", "rt")):
            if r["tilt"] == "0" and r["station_day"].startswith(site):
                F[r["recording"], r["station_day"]][r["whale"]].append((float(r["second"]), float(r["bearing"])))
        for k, v in F.items():
            w = {i: np.array(x) for i, x in v.items()}
            for i in w:
                for j in w:
                    lo, hi = max(w[i][0, 0], w[j][0, 0]), min(w[i][-1, 0], w[j][-1, 0])
                    if int(j) >= int(i) or hi - lo < far.OVERLAP:
                        continue
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (w[i], w[j]))
                    g = float(far.turn(p[:, 1].mean() - q[:, 1].mean()))
                    if len(p) >= 4 and len(q) >= 4 and abs(g) >= far.APART:
                        out.append((np.cos(np.radians(g)) * drift(p) * drift(q), max(pace_of[(*k, i)], pace_of[(*k, j)])))
        y, s = np.array(out).T
        k = s < SLOW
        print(f"  Virginia canyons {name}: {len(y)} pairs {y.sum() / abs(y).sum():+.2f}, {k.sum()} pairs without slow ones {y[k].sum() / abs(y[k]).sum():+.2f}")


def drift(w):
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return float(np.clip(b / np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05**2) / (t @ t)), -far.CUT, far.CUT))


if __name__ == "__main__":
    P = ["pace-development.csv", "pace-test-ble.csv", "pace-test-other.csv", "pace-test-third.csv"]
    L = ["pace-development.csv", "pace-test-third.csv", "pace-late.csv"]
    with tempfile.TemporaryDirectory() as tmp:
        cut = {n: without(n, tmp) for n in {*P, *L}}
        for n in P:
            words = ("whales that hunt", "vac") if "dev" in n else ("whales that hunt",)
            print(f"{n}, {cut[n][0]} click every {SLOW} s or slower\n  as published")
            print("\n".join("  " + x for x in lines(pace.score, [str(ADEON / n)], words=words)))
            if not cut[n][0].startswith("0 "):
                print("  without them\n" + "\n".join("  " + x for x in lines(pace.score, [cut[n][1]], words=words)))
        print("whales with no other in the recording against the rest, six recorders of 2018-2020 (pace-development.csv)")
        print(f"  slower by {lone(P[0], np.inf)}\n  without slow ones {lone(P[0], SLOW)}")
        words = ("length  ", "length, whales", "pace", "the click")
        print("the test with body length (length-test.csv)\n  as published")
        print("\n".join("  " + x for x in lines(length.score, str(ADEON / "length-test.csv"), [str(ADEON / n) for n in L], words=words)))
        print("  without slow ones\n" + "\n".join("  " + x for x in lines(length.score, str(ADEON / "length-test.csv"), [cut[n][1] for n in L], words=words)))
    print("shared course (T-1976)")
    course()
