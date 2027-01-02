"""Read only published summaries and pinned release data. Run with assertions on."""

import ast
from collections import Counter, defaultdict
from functools import lru_cache
import gzip, math, cmath
from typing import NamedTuple
import csv, hashlib, sys
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq

root = Path(sys.argv[1])
US = 1000000


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(path)
    return path


def rows(path, sha):
    with checked(root / path, sha).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


panel = rows(
    "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
)
assert len(panel) == 570 and len({r["start_utc"] for r in panel}) == len(panel)
names = {"A": "384", "B": "705"}


def offsets(r):
    start = datetime.strptime(r["start_utc"], "%Y-%m-%dT%H:%M:%SZ")
    values = [
        (start - datetime.strptime(r[k], "%Y%m%dT%H%M%SZ")).total_seconds() + s
        for k, s in [("A", 51), ("B", 0)]
    ]
    assert values[0] == 60 * int(r["minute"]) and start.strftime("%Y%m%d") == r["day"]
    return list(map(int, values))


def load():
    tables = {}
    for k, stem, pin in [
        (
            "A",
            "BLE2018-384",
            "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
        ),
        (
            "B",
            "BLE2019-705",
            "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
        ),
    ]:
        stamps = sorted({r[k] for r in panel})
        path = checked(root / "clicks" / (stem + ".parquet"), pin)
        cols = ["recording", "second", "whale", "echo", "bearing"]
        t = pq.read_table(path, columns=cols, filters=[("recording", "in", stamps)])
        # Keep per-recording arrays. A label check includes echoes.
        codes = t["recording"].combine_chunks().dictionary_encode()
        ids = codes.indices.to_numpy()
        order = np.argsort(ids, kind="stable")
        cuts = np.cumsum(np.bincount(ids))[:-1]
        sec = t["second"].to_numpy()
        labels = t["whale"].to_numpy()
        echo = t["echo"].to_numpy()
        az = t["bearing"].to_numpy()
        for a, b in zip(codes.dictionary.to_pylist(), np.split(order, cuts)):
            take = b[np.isfinite(sec[b])]
            angles[k, a] = az[take].astype(float)
            tables[k, a] = (
                np.rint(sec[take].astype(float) * US).astype(np.int64),
                labels[take],
                echo[take],
            )
    return tables


def marks(t, offset, start, stop, label):
    x, w, e = t
    v = x - offset * US
    ok = (v >= start * US) & (v < stop * US) & (~e) & (w == label)
    return np.unique(v[ok])


def pair(a, b, lo, hi):
    i = j = 0
    hits = []
    while i < len(a) and j < len(b):
        v = a[i] - b[j]
        if v < lo:
            i += 1
        elif v >= hi:
            j += 1
        else:
            hits.append((a[i], b[j]))
            i += 1
            j += 1
    return hits


def train(a, b):
    if min(len(a), len(b)) < 12:
        return None
    gaps = np.subtract.outer(a, b).ravel()
    d = np.sort(gaps[abs(gaps) < 2 * US])
    if len(d) < 12:
        return None
    peaks = np.searchsorted(d, d + 30000) - np.arange(len(d))
    k = peaks.argmax()
    if peaks[k] < 2 * peaks[abs(d - d[k]) > 100000].max(initial=0):
        return None
    h = pair(a, b, d[k], d[k] + 30000)
    if len(h) < 12:
        return None
    return float(np.median([i - j for i, j in h]))


def fixed(a, b, lag):
    return pair(a, b, lag - 15000, np.nextafter(float(lag + 15000), np.inf))


def ceiling(n):
    seconds = n // 16000 + 1
    cap = 30 * (max(seconds, 300) // 30)
    assert cap == max(k + 60 for k in range(0, max(seconds, 300) - 59, 30))
    return cap


def headers():
    manifest = []
    sizes = {}
    for k, a in sorted({(k, r[k]) for r in panel for k in names}):
        name = f"AMAR{names[k]}.{a}.flac.head"
        path = root / "headers" / name
        if not path.exists():
            continue
        raw = path.read_bytes()
        assert (
            len(raw) == 42
            and raw[:4] == b"fLaC"
            and raw[4] & 127 == 0
            and int.from_bytes(raw[5:8], "big") == 34
        )
        x = int.from_bytes(raw[18:26], "big")
        n = x % (1 << 36)
        assert (x >> 44) == 16000 and ((x >> 41) & 7) == 3 and n > 0
        sizes[k, a] = (n, ceiling(n))
        manifest.append(f"{hashlib.sha256(raw).hexdigest()}  {name}\n")
    (root / "headers.sha256").write_text("".join(manifest))
    return sizes


def coverage(r, sizes, delta=0):
    start = offsets(r)
    stop = (start[0] + 60, start[1] + 60 + delta)
    if not all((k, r[k]) in sizes for k in names):
        return None
    data = [sizes[k, r[k]] for k in names]
    sound = all(x[0] >= 16000 * (u + 10) and u >= 60 for x, u in zip(data, stop))
    gaps = [x[1] - u for x, u in zip(data, stop)]
    return sound, min(gaps), gaps[0], gaps[1]


PINS = """fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82  experiments/whale-minutes/days.csv
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4  experiments/whale-minutes/whales/BLE2018-384.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e  experiments/whale-minutes/whales/BLE2019-705.csv.gz
26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377  experiments/whale-minutes/minutes/BLE2018-384.csv.gz
339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367  experiments/whale-minutes/minutes/BLE2019-705.csv.gz
ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  experiments/whale-minutes/recordings/BLE2018-384.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  experiments/whale-minutes/recordings/BLE2019-705.csv.gz"""
pins = {l.split()[1]: l.split()[0] for l in PINS.splitlines()}


def release(path):
    name = "experiments/whale-minutes/" + path
    src = checked(root / name, pins[name])
    op = gzip.open if path.endswith(".gz") else open
    with op(src, "rt", encoding="utf8") as f:
        yield from csv.DictReader(f)


def roster_inputs():
    keep = set()
    places = {}
    for k, stem in [("A", "BLE2018-384"), ("B", "BLE2019-705")]:
        other = {
            r["day"]
            for r in release("days.csv")
            if r["recorder"] == stem and r["kind"] == "other"
        }
        files = {r[k] for r in linked}
        valid = {
            r["recording"]
            for r in release("recordings/" + stem + ".csv.gz")
            if float(r["fit"] or -1) >= 70 and r["recording"][:8] not in other
        }
        assert files <= valid
        for r in release("whales/" + stem + ".csv.gz"):
            if (
                r["recording"] in files
                and int(r["steady"] or 0) >= 60
                and 0.5 <= float(r["uneven"] or 0) < 10
            ):
                keep.add((k, r["recording"], int(r["whale"])))
        for r in release("minutes/" + stem + ".csv.gz"):
            key = k, r["recording"], int(r["whale"])
            if key in keep and r["range"] and r["depth"]:
                d, z = float(r["range"]), float(r["depth"])
                if d > 0 and math.isfinite(d) and math.isfinite(z):
                    places[key + (int(r["minute"]),)] = (d, z)
    return keep, places


class Track(NamedTuple):
    bearing: complex
    distance: float
    depth: float

    @property
    def point(self):
        return self.bearing * self.distance


def active(k, r, off):
    name = r[k]
    sec, id_, echo = t[k, name]
    a = angles[k, name]
    ok = (
        (~echo)
        & (sec >= off * US)
        & (sec < (off + 60) * US)
        & (id_ >= 0)
        & np.isfinite(a)
    )
    out = {}
    index = (off + 29) // 60
    assert index == int(r["minute" if k == "A" else "b_minute_for_depth"])
    for w in np.unique(id_[ok]):
        key = k, name, int(w)
        if key not in keep:
            continue
        loc = np.flatnonzero(ok & (id_ == w))
        ix = np.unique(sec[loc], return_index=True)[1]
        if len(ix) < 12:
            continue
        z = np.mean(np.exp(1j * np.radians(a[loc[ix]])))
        if abs(z) < 0.5:
            continue
        out[int(w)] = Track(
            complex(z / abs(z)), *places.get(key + (index,), (None, None))
        )
    return out


class Query(NamedTuple):
    day: str
    utc: str
    i: int
    j: int
    a: Track
    b: dict


def valid(q, full):
    return not full or (q.a.distance is not None and q.b[q.j].distance is not None)


def complete(q, full):
    return valid(q, full) and (
        not full or all(x.distance is not None for x in q.b.values())
    )


def prepare():
    trails = []
    for r in linked:
        a, b = [active(k, r, o) for k, o in zip(names, offsets(r))]
        g = ast.literal_eval(r["group"])
        assert g[0] != g[2] and g[1] != g[3]
        for i, j in (g[:2], g[2:]):
            assert i in a and j in b and len(b) >= 2
            trails.append(Query(r["day"], r["start_utc"], i, j, a[i], b))
    return trails


def epoch(day):
    return day >= "20191105"


def one(z):
    return z / abs(z)


@lru_cache(None)
def fit(days, full):
    links = [(q.a, q.b[q.j]) for q in background if q.day in days and valid(q, full)]
    if not links:
        return None
    if not full:
        z = sum(b.bearing / a.bearing for a, b in links)
        return (one(z), 0) if abs(z) > 1e-10 else None
    x, y = zip(*[(a.point, b.point) for a, b in links])
    ca, cb = sum(x) / len(x), sum(y) / len(y)
    cross = sum((u - ca).conjugate() * (v - cb) for u, v in zip(x, y))
    if abs(cross) < 1e-10:
        return None
    u = one(cross)
    return u, cb - u * ca


def options(q, f, full, remove=False):
    u, v = f
    if full:
        pred = q.a.point * u + v
    out = []
    for j, b in q.b.items():
        if remove and j == q.j:
            continue
        if full:
            error = math.hypot(
                math.degrees(cmath.phase(b.point / pred)) / 2.5,
                math.log(b.distance / abs(pred)) / 0.12,
                (q.a.depth - b.depth) / 100,
            )
        else:
            error = abs(math.degrees(cmath.phase(b.bearing / q.a.bearing / u)))
        out.append((error, j))
    return sorted(out)


@lru_cache(None)
def calibration(d, full, omit=None):
    days = tuple(
        sorted(
            {
                q.day
                for q in background
                if q.day != d
                and q.day != omit
                and epoch(q.day) == epoch(d)
                and valid(q, full)
            }
        )
    )
    if len(days) < 2:
        return None, 0, 0.0
    subs = []
    for held in days:
        f = fit(tuple(x for x in days if x != held), full)
        if f is None:
            continue
        for q in background:
            if q.day == held and complete(q, full):
                rival = options(q, f, full, True)
                if rival:
                    subs.append(rival[0][0])
    if not subs:
        return None, 0, 0.0
    return fit(days, full), len(subs), sorted(subs)[len(subs) // 20]


def geometry(q, full, omit=None):
    if not complete(q, full):
        return "missing", 0
    f, n, cut = calibration(q.day, full, omit)
    if f is None:
        return "no_fit", 0

    def chosen(mask):
        a = options(q, f, full, mask)
        if not a or a[0][0] >= cut or len(a) > 1 and a[1][0] - a[0][0] <= 1e-10:
            return None
        return a[0][1]

    j = chosen(False)
    return ("hold" if j is None else "ok" if j == q.j else "wrong"), int(
        chosen(True) is not None
    )


def continuation(r, q, shift, id_only):
    a, b = t["A", r["A"]], t["B", r["B"]]
    oa, ob = offsets(r)
    lag = train(marks(a, oa, 0, 50, q.i), marks(b, ob, 0, 50, q.j))
    if lag is None:
        return None
    tx, lab, echo = b
    rel = tx - ob * US
    theta = angles["B", r["B"]]
    early = (lab == q.j) & (~echo) & (rel >= 0) & (rel < 50 * US) & np.isfinite(theta)
    if not early.any():
        return None
    z = np.mean(np.exp(1j * np.radians(theta[early])))
    if abs(z) < 0.5:
        return None
    allowed = (
        (~echo)
        & (rel >= 60 * US)
        & (rel < 70 * US)
        & (abs((theta - np.angle(z, deg=True) + 180) % 360 - 180) <= 5)
    )
    if id_only:
        allowed &= lab == q.j
    bx = np.unique(rel[allowed])
    ax = marks(a, oa, 60, 70, q.i)
    return fixed(ax, bx, lag + shift * US)


def both(hits):
    if any(v is None or len(v) < 3 for v in hits):
        return False
    return all(
        len({x[i] for x in hits[0]} & {x[i] for x in hits[1]}) == 0 for i in [0, 1]
    )


def run():
    out = []
    decisions = {True: [], False: []}
    print(
        "trained on links outside shortlist",
        len(background),
        "on dates",
        len(set(q.day for q in background)),
    )
    for d in sorted({w[:10].replace("-", "") for w in selected}):
        for full in (True, False):
            model, n, cut = calibration(d, full)
            print(
                d,
                "full" if full else "angular",
                "inner substitutes",
                n,
                "cutoff",
                f"{cut:.6f}",
            )
    for utc in sorted(selected):
        r = by_time[utc]
        qs = [q for q in allq if q.utc == utc]
        assert len(qs) == 2
        c = coverage(r, sizes)
        audio = bool(c and c[0])
        flags = dict(
            utc=utc,
            original_labels=int(bool(c and c[1] >= 0)),
            followup_labels=int(bool(c and c[1] >= 10)),
            audio=int(audio),
        )
        for full, method in [(True, "full"), (False, "angle")]:
            vals = [geometry(q, full) for q in qs]
            decisions[full] += vals
            for i, (status, sub) in enumerate(vals, 1):
                flags[method + str(i)] = status
                flags[method + "_sub" + str(i)] = sub
            flags[method + "_dual"] = int(all(v == ("ok", 0) for v in vals))
        for tag, s, restrict in [
            ("real", 0, False),
            ("id_only", 0, True),
            ("minus2", -2, False),
            ("minus1", -1, False),
            ("plus1", 1, False),
            ("plus2", 2, False),
        ]:
            hits = [continuation(r, q, s, restrict) if audio else None for q in qs]
            if tag in ("real", "id_only"):
                for i, h in enumerate(hits, 1):
                    flags[tag + "_hits" + str(i)] = len(h) if h is not None else -1
            flags[tag] = int(both(hits))
        flags["supported"] = flags["full_dual"] * flags["real"]
        flags["also_labels"] = flags["supported"] * flags["followup_labels"]
        out.append(flags)
    with (root / "retest.csv").open("w") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for mode, vals in decisions.items():
        print(
            "full" if mode else "angle",
            "ok wrong missing no_fit hold substitutes",
            *[
                sum(v[0] == k for v in vals)
                for k in ("ok", "wrong", "missing", "no_fit", "hold")
            ],
            sum(v[1] for v in vals),
        )
    fields = "original_labels followup_labels audio full_dual angle_dual real id_only minus2 minus1 plus1 plus2 supported also_labels".split()
    print("group n", *fields)

    def line(tag, rs):
        print(tag, len(rs), *[sum(x[k] for x in rs) for k in fields])

    line("all", out)
    for d in sorted({r["utc"][:10] for r in out}):
        line(d, [r for r in out if r["utc"][:10] == d])
        line("omit" + d, [r for r in out if r["utc"][:10] != d])
    for tag in ("real", "id_only"):
        h = [x[tag + "_hits" + str(i)] for x in out for i in (1, 2)]
        print(
            tag,
            "links passing, unscored",
            sum(v >= 3 for v in h),
            sum(v < 0 for v in h),
        )
    passed = [by_time[x["utc"]] for x in out if x["supported"]]
    records = {(r["A"], r["B"]) for r in passed}
    dates = {r["day"] for r in passed}
    beats = all(
        sum(x["real"] for x in out) > sum(x[k] for x in out) for k in fields[7:11]
    )
    print(
        "passes minutes pairs days, beats shifts, useful",
        len(passed),
        len(records),
        len(dates),
        beats,
        len(passed) >= 3 and min(len(records), len(dates)) >= 2 and beats,
    )

    print("post hoc roster audit: links, complete linked estimates, complete roster")
    for label, v in [
        ("training", background),
        ("test", [q for q in allq if q.utc in selected]),
    ]:
        print(
            label,
            len(v),
            sum(valid(q, True) for q in v),
            sum(complete(q, True) for q in v),
        )
    for r in passed:
        qs = [q for q in allq if q.utc == r["start_utc"]]
        candidates = sorted(
            {
                q.day
                for q in background
                if q.day != r["day"] and epoch(q.day) == epoch(r["day"])
            }
        )
        print("post hoc remove an extra training date for", r["start_utc"])
        for omit in [None] + candidates:
            f, n, cut = calibration(r["day"], True, omit)
            scores = [geometry(q, True, omit) for q in qs]
            print(
                omit,
                "inner n",
                n,
                "cutoff",
                f"{cut:.6f}",
                scores,
                "pass",
                all(v == ("ok", 0) for v in scores),
            )


if __name__ == "__main__":
    selected = {
        r["utc"]: r
        for r in rows(
            "shortlist.csv",
            "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4",
        )
    }
    decisions = rows(
        "decisions.csv",
        "42b62ce693707a4fa57bc169dad157447312f6acb6849683758b0c4390d4bd43",
    )
    assert (
        len(selected) == 17
        and len(decisions) == 228
        and set(selected) == {r["utc"] for r in decisions if r["accepted"] == "1"}
    )
    linked = [r for r in panel if r["full"] == "True"]
    by_time = {r["start_utc"]: r for r in linked}
    assert len(by_time) == 143
    for utc, x in selected.items():
        r = by_time[utc]
        assert (x["A"], x["B"], x["m"], x["original_group"]) == (
            r["A"],
            r["B"],
            r["minute"],
            r["group"],
        )
        for L in (
            280,
            (277.441, 319.391)[epoch(r["day"])],
            (275.679, 302.209)[epoch(r["day"])],
        ):
            assert abs(float(r["d_ms"])) <= 2 * L / 1.5 + 10
    print("shortlist IDs match and all pass each of the three length gates")
    # Verify that excluding a date also excludes both filenames.
    split = {}
    for r in linked:
        for k in names:
            assert split.setdefault((k, r[k]), r["day"]) == r["day"]
    angles = {}
    sizes = headers()
    t = load()
    keep, places = roster_inputs()
    allq = prepare()
    background = [q for q in allq if q.utc not in selected]
    assert len(background) == 252 and len(allq) == 286
    run()
