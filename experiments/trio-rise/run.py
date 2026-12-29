"""T-3720. One signed outcome for two companion tags per donor minute."""

import csv
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from math import isfinite
from pathlib import Path
from statistics import median

import numpy as np
import rdata

FILES = (
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    (
        "Supplementary_data.Rdata",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    ),
)
REF = "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"
M = 60_000


def sources(folder):
    ref = Path(__file__).resolve().parents[1] / "buzz-key/reference.csv"
    assert hashlib.sha256(ref.read_text().encode()).hexdigest() == REF
    with ref.open() as f:
        adds = {
            i
            for tag, a, b, n in list(csv.reader(f))[1:]
            if tag == "sw19_255b" and int(n)
            for i in range(int(a), int(b) + 1)
        }
    for year, (name, digest) in enumerate(FILES):
        path = folder / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        raw = rdata.read_rda(path)
        frame = raw["mtab"].reset_index(drop=True)
        frame.index += 1
        if year:
            frame["valid"] = raw["fitBool_baseline"]
            cols = ["ind", "datetime", "fluken", "BUZZ_pres"]
            r = frame.loc[sorted(adds)]
            assert len(r) == 117 and r.valid.sum() == 84
            assert (r.ind == "sw19_255b").all() and (r.BUZZ_pres == 0).all()
        else:
            frame["valid"] = frame.Session == "Baseline"
            cols = ["Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"]
        x = frame[cols + ["depth_first", "valid"]].copy()
        x.columns = ["tag", "utc", "strokes", "buzz", "depth", "ok"]
        x = x[
            x.tag.isin(["sw19_255" + k for k in "bcd"] if year else ["sw05_199" + k for k in "abc"])
        ].copy()
        x["add"] = x.index.isin(adds) if year else False
        x["ms"] = (x.utc * 1000).round().astype("int64")
        assert (abs(x.utc * 1000 - x.ms) < 0.001).all()
        x.loc[x.tag == "sw19_255d", ["depth", "strokes"]] = np.nan
        yield x


@dataclass(frozen=True)
class Bin:
    pos: int
    start: int
    ok: bool
    n: float
    z: float
    flag: int | None


def tracks(frame, mode):
    out = {}
    for tag, g in frame.groupby("tag", observed=True):
        assert (np.diff(g.ms) == M).all()
        drop = set()
        if mode == "drop" and tag == "sw19_255b":
            for down, rows in groupby(g.itertuples(), lambda r: not r.depth < 15):
                dive = list(rows)
                if down and sum(r.add for r in dive) >= 5:
                    drop.update(r.Index for r in dive)
            print("excluded dive minutes", len(drop), "baseline", g.loc[sorted(drop)].ok.sum())
        seq = []
        for i, t, ok, n, z, k, add in zip(
            g.index,
            g.ms,
            g.ok,
            *(g[c].to_numpy(float, na_value=np.nan) for c in ("strokes", "depth", "buzz")),
            g["add"],
        ):
            flag = int(k > 0 or (mode == "repair" and add)) if isfinite(k) else None
            seq.append(Bin(i, t, ok and i not in drop, n, z, flag))
        out[str(tag)] = seq
    assert len(out) == 3
    return out


def decision(seq, s):
    """Endpoint indices are exclusive. No data from uncompleted minutes."""
    end = (s - seq[0].start) // M
    issue = (s + 90_000 - seq[0].start) // M
    if end < 3 or issue > len(seq):
        return None
    h = seq[end - 3 : issue]
    if not all(b.ok and isfinite(b.z) and isfinite(b.n) and b.flag is not None for b in h):
        return None
    selected = h[:3] + h[-1:]
    features = [v for b in selected for v in (b.z / 200, b.n / 5, b.flag)]
    features.append((h[-1].z - h[0].z) / 50)
    return any(b.flag for b in h[1:3]), h[2].z, features, median(b.n for b in h[:3]) + 2


def detect(high):
    simple = next((i for i in range(1, 4) if high[i]), None)
    new = next((i for i in range(1, 4) if not high[i - 1] and high[i] and high[i + 1]), None)
    return simple, new


def response(seq, s, threshold):
    start = seq[0].start
    before = (s - start) // M - 1
    first = (s + 90_000 - start + M - 1) // M
    if first + 4 > len(seq) or not all(b.ok and isfinite(b.n) for b in seq[before : first + 4]):
        return None
    high = [b.n >= threshold for b in seq[first - 1 : first + 4]]
    simple, new = detect(high)
    reason = "none"
    if simple:
        if high[simple - 1]:
            reason = "continued"
            if all(b.n >= threshold for b in seq[before : first + simple]):
                reason = "from_before"
        else:
            reason = "confirmed" if high[simple + 1] else "isolated"
    return reason, [seq[first + i - 1].start if i else None for i in (simple, new)]


def rank(p, q):
    if q is not None and (p is None or q + M <= p):
        return 1, "Q"
    if p is not None and (q is None or p + M <= q):
        return -1, "P"
    return 0, "neither" if p is None else "overlap"


@dataclass
class Case:
    tag: str
    pos: int
    time: int
    marked: int
    rolled: int
    features: list
    y: int
    simple: int
    result: str
    sides: str
    reasons: tuple


def cases(group, offset=0, verbose=False):
    data = []
    for tag, donor in group.items():
        if tag.startswith("sw19") and not tag.endswith("d"):
            continue
        peers = [k for k in group if k != tag]
        counts = Counter()
        for ok, rows in groupby(donor, lambda b: b.ok and b.flag is not None):
            run = list(rows)
            if not ok:
                counts["masked"] += len(run)
                continue
            for j, a in enumerate(run):
                s = a.start + offset
                h = [decision(group[k], s) for k in peers]
                if None in h:
                    counts["history"] += 1
                    continue
                if min(x[1] for x in h) < 50:
                    counts["shallow"] += 1
                    continue
                if h[0][0] == h[1][0]:
                    counts["same"] += 1
                    continue
                order = sorted(range(2), key=lambda i: not h[i][0])
                for i in order:
                    seq = group[peers[i]]
                    assert decision(seq[: (s + 90_000 - seq[0].start) // M], s) == h[i]
                r = [response(group[peers[i]], s, h[i][3]) for i in order]
                if None in r:
                    counts[f"lost{a.flag}"] += 1
                    continue
                counts[f"scored{a.flag}"] += 1
                simple, (y, result) = [rank(p, q) for p, q in zip(r[0][1], r[1][1])]
                data.append(
                    Case(
                        tag,
                        a.pos,
                        s,
                        a.flag,
                        run[j - len(run) // 3].flag,
                        h[order[0]][2] + h[order[1]][2],
                        y,
                        simple[0],
                        result,
                        "".join(peers[i][-1] for i in order),
                        (r[0][0], r[1][0]),
                    )
                )
        if verbose:
            print(tag, len(donor), dict(counts))
    return data


def forecast(train, test, simple=False):
    x = np.array([c.features for c in train])
    y = np.array([c.simple if simple else c.y for c in train])
    keys = np.array([c.pos for c in train])
    return np.array(
        [y[np.lexsort((keys, abs(x - c.features).sum(axis=1)))[:20]].mean() for c in test]
    )


def compare(train, test, simple=False, rolled=False, verbose=False):
    if not (train and test):
        print("unsupported", len(train), len(test))
        return
    h = forecast(train, test, simple)
    y = np.array([c.simple if simple else c.y for c in test])
    mark = np.array([c.rolled if rolled else c.marked for c in test], bool)
    update = np.minimum(h + 0.2 * mark, 1)
    old, new = (y - h) ** 2, (y - update) ** 2
    print(
        "marked / zero",
        mark.sum(),
        (~mark).sum(),
        "zero MSE",
        old[~mark].mean() if not mark.all() else "-",
    )
    if not mark.any():
        return
    gain = old - new
    print(
        "MSE",
        old[mark].mean(),
        new[mark].mean(),
        "gain",
        gain[mark].mean(),
        "wins ties losses",
        *(np.sum(mark & (np.sign(gain) == v)) for v in (1, 0, -1)),
    )
    if verbose:
        hours = np.array([c.time // (60 * M) for c in test])
        print(
            "omit UTC hour",
            [
                round(float(gain[mark & (hours != t)].mean()), 6)
                for t in sorted(set(hours[mark]))
                if any(mark & (hours != t))
            ],
        )
        for flag in (1, 0):
            rows = [c for c in test if c.marked == flag]
            print(
                flag,
                "order",
                dict(Counter(c.result for c in rows)),
                "first high",
                dict(Counter(c.simple for c in rows)),
                "changed",
                sum(c.simple != c.y for c in rows),
                "firsts",
                dict(Counter(v for c in rows for v in c.reasons)),
            )
        for c, base, f, delta in zip(test, h, update, gain):
            print(
                "case",
                c.tag,
                c.pos,
                c.sides,
                c.marked,
                c.result,
                c.simple,
                *c.reasons,
                f"{base:.6f} {f:.6f} {delta:.6f}",
            )


def main(folder):
    if not __debug__:
        sys.exit("Run without -O so source and cutoff checks stay active.")
    for width in (1, 2):
        signals = [[10 if i <= j < i + width else 0 for j in range(5)] for i in range(1, 4)]
        print("pulse width", width, [detect([n >= 2 for n in series]) for series in signals])
    frames = list(sources(folder))
    for f in frames:
        for tag, rows in f.groupby("tag", observed=True):
            valid = rows.ok & rows.strokes.notna() & rows.depth.notna() & rows.buzz.notna()
            print(
                tag,
                len(rows),
                rows.ok.sum(),
                "full",
                valid.sum(),
                "starts",
                rows.loc[rows.ok, "buzz"].gt(0).sum(),
            )
    for mode, shift in [("repair", 0), ("raw", 0), ("drop", 0), ("repair", -15), ("repair", 15)]:
        print(mode, shift)
        primary = mode == "repair" and shift == 0
        groups = [cases(tracks(f, mode), shift * 1000, primary) for f in frames]
        for j, test in enumerate(groups):
            train = groups[1 - j]
            print("test", 2019 if j else 2005)
            compare(train, test, verbose=primary)
            if primary:
                print("rolled")
                compare(train, test, rolled=True)
                print("first high")
                compare(train, test, simple=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
