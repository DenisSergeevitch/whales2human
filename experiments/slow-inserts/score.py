"""Report counts, without treating placements or reciprocal transfers as independent."""
from pathlib import Path
import csv
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
FIELDS = "clean lost new fixed_lost fixed_new far far_lost far_fixed rescued outside hits cuts pre".split()


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def fraction(a, b):
    return np.divide(100.0*a, b, out=np.full(np.shape(b), np.nan), where=b != 0)


def stats(x):
    d = dict(zip(FIELDS, np.moveaxis(x, -1, 0)))
    return np.stack([fraction(d["rescued"], d["far"]),
                     fraction(d["new"] - d["lost"], d["clean"]),
                     fraction(d["fixed_new"] - d["fixed_lost"], d["clean"]),
                     fraction(d["far_lost"], d["far"])], axis=-1)


def show(v):
    q = np.nanpercentile(v[11:], [2.5, 97.5])
    return (f"{v[0]:+.3f} [{q[0]:+.3f}, {q[1]:+.3f}] "
            f"delete {np.nanmin(v[1:11]):+.3f} to {np.nanmax(v[1:11]):+.3f}")


def report(folder):
    days = {r["week"]: r for r in read(folder / "dates.csv")}
    weeks = list(days)
    assert len(weeks) == 10
    trial = read(folder / "trials.csv")
    print("Dates / usable donors / directed transfers / placements", len(days),
          sum(bool(v["series"]) for v in days.values()), len(trial)//32, len(trial)//4)
    print("Real baseline / post", *(sum(int(d[k]) for d in days.values() if d["series"])
                                    for k in ("pre", "post")))
    print("Clean baseline / post (summed across placements)",
          *(sum(int(r[k]) for r in trial if r["kind"] == "slow" and r["ms"] == "90"
                and days[r["host"]]["series"]) for k in ("pre", "clean")))
    # One row for the full result, ten deletions, then the date bootstrap.
    random = np.random.default_rng(3274).integers(10, size=(10000, 10))
    mult = np.stack([(random == k).sum(1) for k in range(10)], axis=1)
    m = np.vstack([np.ones(10), 1-np.eye(10), mult])
    weight = (m[:, :, None] * m[:, None, :]).reshape(len(m), -1)
    results = {}
    for kind in ("slow", "prior"):
        for ms in (90, 400):
            rows = [r for r in trial if r["kind"] == kind and int(r["ms"]) == ms]
            cube = np.zeros((10, 10, len(FIELDS)), dtype=int)
            original, distant, rescued = set(), set(), set()
            donors = set()
            for r in rows:
                i, j = weeks.index(r["host"]), weeks.index(r["donor"])
                cube[i, j] += [int(r[k]) for k in FIELDS]
                series = [tuple(map(int, v.split("/"))) for v in days[r["donor"]]["series"].split()]
                delta = 32000 + 2000*int(r["phase"]) - series[0][0]
                start = series[1][0] + delta + 43200
                centres = [p+delta for s, p in series if s <= series[1][0] + 371200]
                clean = {int(p) for p in days[r["host"]]["field"].split() if start < int(p) <= start+320000}
                far = {p for p in clean if min(abs(p-c) for c in centres) > 4000}
                found = set(map(int, r["samples"].split()))
                assert found <= far and len(found) == int(r["rescued"])
                assert len(clean) == int(r["clean"]) and len(far) == int(r["far"])
                for ticks, target in [(clean, original), (far, distant), (found, rescued)]:
                    target.update((i, p) for p in ticks)
                if found:
                    donors.add(j)
            hosts = {i for i, p in rescued}
            print(kind, ms, "unique clean / distant / rescued / hosts / donors",
                  len(original), len(distant), len(rescued), len(hosts), len(donors))
            print(dict(zip(FIELDS, cube.sum((0, 1)).tolist())))
            scores = stats(weight @ cube.reshape(100, -1))
            results[kind, ms] = scores
            for label, col in zip(("rescue %", "net %", "net fixed %", "far loss %"), scores.T):
                print(label, show(col))
            if ms == 400:
                contrast = scores[:, 0] - results[kind, 90][:, 0]
                print("long - short rescue points", show(contrast))
                if kind == "slow":
                    ok = len(hosts) >= 3 and len(donors) >= 2 and min(contrast[:11]) > 0
                    print("primary prediction", "met" if ok else "failed")
                    print("host clean lost new far rescued unique_rescued")
                    for i, vec in enumerate(cube.sum(1)):
                        print(weeks[i], *vec[[0, 1, 2, 5, 8]], sum(h == i for h, p in rescued))
        print()
    for ms in (90, 400):
        delta = results["slow", ms] - results["prior", ms]
        print(ms, "slow - prior net points", show(delta[:, 1]))


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
