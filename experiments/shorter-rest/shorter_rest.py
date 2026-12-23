"""Is a whale's rest at the surface shorter when its companion is still hunting below? T-1326's lead on four new whales.

shorter_rest.py DIR --plan [N]   counts, and what the test finds in N days (40) without a link and with planted changes
shorter_rest.py DIR              the score and the planned checks

DIR holds accessory.csv.zip of doi:10.5441/001/1.rj857167: depth once a second, no sound. The score is that of
../companion-wait (T-1326), called unchanged. Only its two inputs are built here, from depth: when a whale is at the surface,
and when it is "hunting", the part of a dive in which such whales click. Rules: plan.md
"""
import csv
import hashlib
import io
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-wait"))
import companion_wait as w  # noqa: E402

HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
WHALES = "4400837", "4405841", "4405843", "4405963"
BEGIN = datetime(2007, 3, 27, 21, 50, tzinfo=timezone.utc).timestamp()      # hour 3 after the last tagging, as in #1566
END = datetime(2007, 3, 30, tzinfo=timezone.utc).timestamp()
ON, OFF, DRAWS = 200., .66, 4000    # clicking: from 200 m on the way down to the last moment at 66% of the greatest depth
w.CLOCKS.clear()             # emptied in place: its functions hold this very table as their default
w.CLOCKS["gulf"] = dict.fromkeys(WHALES, 0)


def read(folder):
    """whale -> second (UTC) and depth. The first run writes a cache."""
    zipped, cache = Path(folder) / "accessory.csv.zip", Path(folder) / "gulf2007.npz"
    assert hashlib.sha256(zipped.read_bytes()).hexdigest() == HASH, "another version of the archive"
    if not cache.exists():
        z, rows, day = zipfile.ZipFile(zipped), {k: [] for k in WHALES}, {}
        name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
        with z.open(name) as f:
            table = csv.reader(io.TextIOWrapper(f, "utf8"))
            head = next(table)
            when, depth, who = map(head.index, ("timestamp", "bar:barometric-depth", "individual-local-identifier"))
            for r in table:
                if r[who] in rows and r[when].startswith("2007-03"):
                    d, c = r[when][:10], r[when][11:]
                    if d not in day:
                        day[d] = datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()
                    rows[r[who]].append((day[d] + int(c[:2]) * 3600 + int(c[3:5]) * 60 + float(c[6:]), -float(r[depth])))
        np.savez(cache, **{k: np.array(sorted(v)).T for k, v in rows.items()})
    f = np.load(cache)
    return {k: f[k] for k in WHALES}


def build(record, on=ON, off=OFF, top=10., deep=200., limit=60, begin=BEGIN):
    """The two inputs of T-1326: for each whale its seconds of hunting, and its table of stays between two deep dives."""
    lists, whales = {}, []
    for k, (t, z) in record.items():
        under = z >= top
        edge = np.flatnonzero(np.diff(under.astype(int)))
        a, b = edge[~under[edge]] + 1, edge[under[edge]] + 1        # first sample under water, first sample up again
        b = b[b > a[0]]
        a = a[:len(b)]
        dives = [(i, j, i + z[i:j].argmax()) for i, j in zip(a, b) if z[i:j].max() >= deep]
        hunting = []
        for i, j, m in dives:
            first = i + np.flatnonzero(z[i:j] >= on)[0]
            last = i + np.flatnonzero(z[i:j] >= off * z[m])[-1]
            hunting.append(t[first:last + 1])
        lists["gulf" + k] = np.concatenate(hunting), None
        up, down = t[[j for _, j, _ in dives[:-1]]], t[[i for i, _, _ in dives[1:]]]
        length = (t[[j for _, j, _ in dives[:-1]]] - t[[i for i, _, _ in dives[:-1]]]) / 60
        stay = (down - up) / 60
        sure = np.where(stay < limit, stay, np.nan)
        before = np.r_[np.nan, sure][:len(sure)]
        middle = np.array([np.nanmedian(sure[:n]) if np.isfinite(sure[:n]).any() else np.nan for n in range(len(sure))])
        keep = (stay < limit) & (up >= begin) & (down <= END)
        whales.append(("gulf", k, np.array([up, stay, before, stay - middle, stay, length, np.zeros(len(up))])[:, keep]))
    return lists, whales


def one_world(job):
    folder, wait, seed = job
    lists, whales = build(read(folder))
    return w.planted(lists, whales, np.random.default_rng(seed), wait, 1)


def plan(folder, trials):
    lists, whales = build(read(folder))
    print("whale      stays  middle   companions: all hunt / some / none / unclear")
    for (_, y, on, _), (_, k, _) in zip(w.cases(lists, whales, w.true_clock), whales):
        on = on[:, 0]
        print(f"{k}  {len(y):4d}  {np.median(y):5.1f} min  {(on == 1).sum():4d} / {((on > 0) & (on < 1)).sum():3d} / {(on == 0).sum():3d} / {np.isnan(on).sum():3d}")
    print(f"weight {w.sums(w.cases(lists, whales, w.true_clock))['gulf'][1, 0]:.1f} (T-1326: 24.6)")
    print(f"own stays in a random order, {trials} trials each: share, chance, found shorter in both comparisons")
    with ProcessPoolExecutor(8) as pool:
        for wait in (0, -.6, -1.2, -2):
            r = np.array(list(pool.map(one_world, [(folder, wait, s) for s in range(trials)], chunksize=10)))
            print(f"  {wait:+.1f} min beside hunting companions: {r[:, 0].mean():.2f}  {r[:, 1].mean():.2f}"
                  f"  {((np.maximum(r[:, 2], r[:, 3]) <= .05) & (r[:, 0] < r[:, 1])).mean():.0%}", flush=True)


def line(job):
    folder, name, inputs, how, only = job
    lists, whales = build(read(folder), **inputs)
    whales = [x for x in whales if x[1] not in only]
    value, chance, own, clocks = w.verdict(w.both(lists, whales, w.true_clock, np.random.default_rng(3), DRAWS, **how))
    return f"  {name:58s} {value:.2f}   {chance:.2f}   {own:.4f}   {clocks:.4f}"


def score(folder):
    lists, whales = build(read(folder))
    found = w.both(lists, whales, w.true_clock, np.random.default_rng(2), DRAWS)
    value, chance, own, clocks = w.verdict(found)
    print(f"SCORE share {value:.2f}, chance {chance:.2f}, p own stays turned {own:.4f}, p clock moved {clocks:.4f}")
    print("hunting companions add {:+.1f} min, 95% interval {:+.1f} to {:+.1f}".format(*w.minutes(lists, whales, w.true_clock, found)))
    print("verdict:", "the lead held" if max(own, clocks) <= .05 and value < chance else
          "the lead failed and the opposite is a lead" if max(own, clocks) <= .05 else "the lead was not repeated")
    print("checks: share, chance, p own stays turned, p clock moved")
    jobs = [("only whale " + k, {}, {}, set(WHALES) - {k}) for k in WHALES] + [("without whale " + k, {}, {}, {k}) for k in WHALES]
    jobs += [("companion hunting against climbing", {}, {"versus": "climbing"}, ()), ("companion climbing against up for longer", {}, {"versus": "up"}, ()),
             ("only stays after hunts of like length, within 5 min", {}, {"alike": True}, ()), ("the hunt before the stay", {}, {"row": 5}, ()),
             ("the stay before, which no later state can change", {}, {"row": 2}, ()), ("any companion hunting against none", {}, {"some": True}, ()),
             ("only stays up to 18.2 min", {"limit": 18.2}, {}, ()), ("from hour 6 after the last tagging", {"begin": BEGIN + 3 * 3600}, {}, ()),
             ("hunting ends at 50% of the greatest depth", {"off": .5}, {}, ()), ("hunting ends at 80%", {"off": .8}, {}, ()),
             ("hunting begins at 100 m", {"on": 100.}, {}, ()), ("surface at 25 m", {"top": 25.}, {}, ())]
    with ProcessPoolExecutor(6) as pool:
        print(*pool.map(line, [(folder, *j) for j in jobs]), sep="\n")


if __name__ == "__main__":
    read(sys.argv[1])
    plan(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 40) if "--plan" in sys.argv else score(sys.argv[1])
