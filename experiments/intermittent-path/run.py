"""Full minute replay of T-3719. Run from repository root with -IB and Parquet path."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detector as det
from detector import SITE, TABLE, listen, np, tables

ARMS = ("field", "alone", "both", "alternate")


def inventory():
    with (TABLE / "days.csv").open() as f:
        sperm = {r["day"] for r in csv.DictReader(f) if r["recorder"] == SITE and r["kind"] == "sperm"}
    with gzip.open(TABLE / "recordings" / (SITE + ".csv.gz"), "rt") as f:
        files = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(f) if r["recording"].startswith("2020")}
    previous = None
    for stamp, length in sorted(files.items()):
        day = datetime.strptime(stamp[:8], "%Y%m%d")
        if not previous or (day - previous).days > 2:
            block = stamp[:8]
        previous = day
        yield stamp, length, block, stamp[:8] in sperm


def controls(prefix, train, up, start):
    direct = prefix[np.isin(prefix[:, 0], train)]
    yield direct
    echo = direct[direct[:, 0] >= start].copy()
    elapsed = echo[:, 0] - start
    echo[:, 0] += .25 + .002 * elapsed
    echo[:, 2:5] = echo[:, 2:5] @ (2 * np.outer(up, up) - np.eye(3))
    for alternate in (False, True):
        sample = np.vstack((direct, echo))
        if alternate:
            keep = (direct[:, 0] < start) | (((direct[:, 0] - start) // 6) % 2 == 0)
            sample = np.vstack((direct[keep], echo[(elapsed // 6) % 2 == 1]))
        sample = sample[sample[:, 0] < start + 60]
        yield sample[np.argsort(sample[:, 0], kind="stable")]


def drift(pair, start):
    x, y = [np.array(sorted(times)) for times in pair[:2]]
    return max(tables.copy_share(a, b)
               for k in range(-8, 9) for u, v in ((x, y), (y, x))
               for w in [u + k * .00025 * (u - start)]
               for a, b in ((w, v), (v, w)))


def scan(data, stamp, a, arm, index, details=None):
    n, _, pairs = det.detect(data, stamp, a, details)
    peak = drift(pairs[0], a * 60) if len(pairs) == 1 else None
    if peak is not None:
        print("proposal", stamp, a, arm, index, *(len(t) for t in pairs[0][:2]), f"{peak:.5f}", int(peak < .25))
    result = pairs[0] if peak is not None and peak < .25 else None
    return result, np.array([1, n > 0, len(pairs) > 1, len(pairs) == 1, result is not None], int)


def depth(d, cal, train, a):
    echoes = list(tables.place.echoes(d[d[:, 8] < 4.6], cal))
    return tables.places(echoes, train, a + 1, cal)[:, 0]


def score(raw, stamp, seconds, cal, a, pair, residents, losses):
    c = 60 * (a + 1)
    x, y, values = pair
    t = np.array(sorted(x))
    halves = [tables.pace.pace(h)[0] for h in (t[t < c - 30], t[t >= c - 30])]
    assert min(map(len, halves)) >= 5
    first, second = map(np.median, halves)
    faster = second < first
    print("alert", stamp, a, "half_ms", round(first * 1000, 2), round(second * 1000, 2),
          "A B p p-1", *values, "fast" if faster else "other")
    matching = [(train, row) for times, train, row in residents.values() if times == y]
    if len(matching) != 1:
        print("  ambiguous prefix")
        return
    train, row = matching[0]
    z = depth(raw[raw[:, 0] < c], cal, train, a)[-3:]
    print("  prior depths", *z)
    if seconds < c + 60:
        print("  incomplete")
        return
    future = raw[raw[:, 0] < c + 60]
    _, rows, times, kept = det.rebuild(future, stamp, c + 60, a)
    ids = [i for i in times if det.majority(times[i], y)]
    if len(ids) != 1:
        print("  follow-up matches", len(ids))
        return
    i = ids[0]
    target = rows.get((i, a + 1))
    if not det.score.pace_usable(target):
        print("  unusable pace")
        return
    if det.score.angular(float(row["bearing"]), float(target["bearing"])) > 15:
        print("  bearing changed")
        return
    actual = float(target["interval"])
    (h, pred, rev), _ = det.forecasts(values, None)
    pace = np.array([pred, h, rev, values[1]])
    losses["pace"].append(abs(np.log(pace / actual)))
    last = depth(future, cal, kept[i][2], a + 1)[-1]
    print("  target", actual, "forecasts", *(f"{v:.6f}" for v in pace), "depth", last)
    if np.isfinite(last) and np.ptp(z) <= 25:
        exit_layer = abs(last - z[-1]) >= 50
        losses["depth"].append(np.array([faster, False, abs(z[-1] - z[-2]) >= 50,
                                         first < second]) != exit_layer)
        print("  exit", int(exit_layer))


def summarize(by_block, scores):
    print("block arm trials supported ambiguous unique surviving files tested/files alarming")
    for group, stats in sorted(by_block.items()):
        for arm, rows in stats.items():
            total = sum(rows.values())
            print(group, arm, *total, len(rows), sum(v[-1] > 0 for v in rows.values()))
    for arm in ARMS:
        totals = [sum(stats[arm].values()) for stats in by_block.values() if stats[arm]]
        if not totals:
            continue
        total = sum(totals)
        rates = [(total[-1] - v[-1]) / (total[0] - v[0]) for v in totals if total[0] > v[0]]
        print("total", arm, *total, "omit-block", *(f"{v:.5f}" for v in [min(rates), max(rates)] if rates))
    for name in ("pace", "depth"):
        means = []
        for block, data in scores.items():
            if data[name]:
                means.append(np.mean(data[name], axis=0))
                print(name, block, len(data[name]), *means[-1])
        if means:
            print(name, "equal", *np.mean(means, axis=0))
        if len(means) > 1:
            omitted = [(sum(means) - m) / (len(means) - 1) for m in means]
            print(name, "omit-block", np.min(omitted, axis=0), np.max(omitted, axis=0))


def main(path):
    det.check(path, det.DIGEST)
    files = list(inventory())
    selected = [s for s, _, _, ok in files if ok]
    data = det.detections(path, selected)
    print("files", len(files), "sperm", len(selected), "with data", len(data))
    days = defaultdict(Counter)
    stats = defaultdict(lambda: defaultdict(Counter))
    scores = defaultdict(lambda: defaultdict(list))
    for stamp, seconds, group, ok in files:
        day = days[group, stamp[:8]]
        day["inventory"] += 1
        if not ok:
            continue
        day["selected"] += 1
        raw = data.get(stamp, np.empty((0, 10), dtype="f4"))
        assert np.all(np.diff(raw[:, 0]) >= 0)
        cal = listen.array(SITE, stamp) | {"T": np.eye(3)}
        for a in range(3, seconds // 60):
            c = 60 * (a + 1)
            prefix = raw[raw[:, 0] < c]
            day["cuts"] += 1
            if not tables.fit(prefix, cal) >= 70:
                continue
            day["fit"] += 1
            details = {}
            pair, counts = scan(raw, stamp, a, "field", "-", details)
            stats[group]["field"][stamp] += counts
            day["B"] += len(details)
            dummy = np.zeros((1, 10), dtype="f4")
            dummy[0, 0] = c
            assert det.detect(raw, stamp, a) == det.detect(np.vstack((prefix, dummy)), stamp, a)
            for index, (_, train, _) in details.items():
                samples = controls(prefix, train, cal["up"], c - 60)
                for arm, d in zip(ARMS[1:], samples, strict=True):
                    _, count = scan(d, stamp, a, arm, index)
                    stats[group][arm][stamp] += count
            for kind in ("gap", "grid"):
                changed, count = scan(det.variant(raw, c, kind), stamp, a, kind, "-")
                stats[group][kind][stamp] += count
                if pair:
                    def transformed(x):
                        return set(det.variant(prefix[np.isin(prefix[:, 0], list(x))], c, kind)[:, 0])
                    same = changed and all(det.majority(transformed(pair[j]), changed[j]) for j in (0, 1))
                    print("  retained", kind, bool(same))
            if pair:
                score(raw, stamp, seconds, cal, a, pair, details, scores[group])
    print("block day inventory selected cuts fit B")
    for key, counts in days.items():
        print(*key, *(counts[k] for k in ("inventory", "selected", "cuts", "fit", "B")))
    summarize(stats, scores)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
