"""How deep are the whales that call at Blake Escarpment, and how far from those that hunt? Every rule is in plan.md.

  python3 callers.py lists ROWS.csv CODAS.csv BLAKE.csv COMPANY.csv OPEN.csv   calls.csv and unproven.csv: rows of T-3198 with the times of their clicks, from the lists of #3090, T-3099 and T-3213
  python3 callers.py copies CLICKS LIST.csv RECORDER[,RECORDER] OUT.csv        the later copy of each row, and of eight clicks in a row of the hunting whales in the same recordings
  python3 callers.py planted CLICKS LIST.csv RECORDER[,RECORDER]               from which depth on would a call have a copy that we find? Copies put into the tables by calculation
  python3 callers.py heights MINUTES LIST.csv                                  from how high rows and hunting clicks come in. MINUTES: experiments/whale-minutes/minutes
  python3 callers.py apart MINUTES LIST.csv RECORDER[,RECORDER]                how far the callers are from the hunting whales that have a place, if the callers are near the surface
  python3 callers.py score OUT.csv MINUTES LIST.csv                            the planned readings for a list that was searched by copies
  python3 callers.py near MINUTES LIST.csv RECORDER[,RECORDER] OUT.csv         for the last part of the plan: how far each hunting whale with a place is from each caller of its recording

CLICKS: a folder with the click tables of T-2986 (RECORDER.parquet) and blake-codas-clicks.parquet of T-3099, second release. No sound is needed."""

import collections
import csv
import datetime
import functools
import gzip
import itertools
import pathlib
import sys

import numpy as np
import paths

HERE = pathlib.Path(__file__).resolve().parent
SIDE, ABOVE = 8, 3  # degrees: a copy comes from the bearing of the row and from so much higher at least
SOON, LATE, SAME = 0.012, 1.3, 0.004  # s: first and last delay, and how equal the delays must be
SHARE, LEAST = 0.6, 4  # of the clicks of a row must have the copy, and so many
SAME_CLICK = 0.004  # s: a click of the table is a click of the row if it is so near
FITS = 3  # a place counts if the three measured numbers miss it by less, see paths.place
EIGHT, WINDOWS = 8, 6  # clicks in a row of a hunting whale, and how many such rows of each
DEEP, LOW = [0, 60, 150, 300, 500, 868], 12  # m. Degrees: from lower hardly any sound comes in that was made near the surface
CONE, SOFT, MERGED = (
    4.5,
    8,
    0.025,
)  # degrees, dB, s: T-3213 leaves a row out if a click stands beside it from so near and not so much fainter. A click so soon after another is merged with it
ROWS, ENCOUNTERS, APART = 40, 15, 2  # fewer are too few. Days so near to each other are one encounter
CALLER, OFF = 20, 6  # m deep, as a caller is taken. Degrees: a hunting whale nearer to the direction of the call may be the caller itself
ABOUT = ["recorder", "recording", "first", "clicks", "bearing", "height", "caller", "source"]
HEAD = [
    "recorder",
    "recording",
    "second",
    "kind",
    "clicks",
    "bearing",
    "height",
    "loud",
    "copy",
    "before",
    "copy_height",
    "delay_ms",
    "miss",
    "depth",
    "range",
    "path",
]


def read(path, recorders=None):
    with open(path) as f:
        return [r for r in csv.DictReader(f) if recorders is None or r["recorder"] in recorders.split(",")]


def write(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def lists(asked, codas, *calls):
    times = {}
    for name in calls:
        for r in read(name):
            t = r["times"].split()
            times.setdefault((r["recorder"], r["recording"], f"{float(t[0]):.3f}", len(t)), r["times"])
    for r in read(codas):
        if r["way"] == "forward":
            t = float(r["second"]) + np.cumsum([0, *map(float, r["gaps_ms"].split())]) / 1000
            times.setdefault((r["recorder"], r["recording"], f"{t[0]:.3f}", len(t)), " ".join(f"{v:.4f}" for v in t))
    for name, out in (("calls.csv", ""), ("unproven.csv", "not shown")):
        rows = [
            (*(r[k] for k in ABOUT), times[r["recorder"], r["recording"], f"{float(r['first']):.3f}", int(r["clicks"])]) for r in read(asked) if r["out"] == out
        ]
        write(HERE / name, [*ABOUT, "times"], rows)
        print(name, len(rows), "rows on", len({r[1][:8] for r in rows}), "days")


# ---------------------------------------------------------------- the later copy


@functools.lru_cache
def tables(folder, recorder, recordings):
    """All clicks of these recordings, echoes too: from the table of the recorder, else from the later one"""
    import duckdb

    out = {}
    for name, only in ((f"{recorder}.parquet", ""), ("blake-codas-clicks.parquet", f"recorder = '{recorder}' and ")):
        want = [r for r in recordings if r not in out]
        if want:
            q = f"""select recording, second::double t, bearing::double b, height::double h, loud::double l, coalesce(whale, -1)::int w
                from '{folder}/{name}' where {only}recording in ({",".join("?" * len(want))}) order by recording, second"""
            d = duckdb.execute(q, want).fetchnumpy()
            of = np.asarray(d["recording"])
            out |= {r: {c: np.asarray(d[c])[of == r] for c in "tbhlw"} for r in np.unique(of)}
    return out


def later(d, s, bearing, height, sign=1):
    """The delay that most clicks of a row share with clicks from the same side and from higher: how many share it, the delay, the height of the copy. sign -1: the same before the row, where no copy can be"""
    t = d["t"]
    near = (np.abs((d["b"] - bearing + 180) % 360 - 180) < SIDE) & (d["h"] > height + ABOVE)
    near &= (t > s[0]) & (t < s[-1] + LATE) if sign > 0 else (t < s[-1]) & (t > s[0] - LATE)
    k = np.flatnonzero(near)
    by = sign * (t[k][:, None] - s[None])
    a, i = np.nonzero((by > SOON) & (by < LATE))
    by, best = by[a, i], (0, np.nan, np.nan)
    order = np.argsort(by, kind="stable")
    by, a, i = by[order], a[order], i[order]
    for j in range(len(by)):
        end = np.searchsorted(by, by[j] + SAME)
        n = len(set(i[j:end]))
        if n > best[0]:
            best = n, float(np.median(by[j:end])), float(np.median(d["h"][k[a[j:end]]]))
    return best


def loudness(d, s):
    """Of each click of a row. NaN where the table has none: the rows of T-1524 come from another run of the detector"""
    k = np.abs(d["t"][:, None] - s).argmin(0)
    return np.where(np.abs(d["t"][k] - s) < SAME_CLICK, d["l"][k], np.nan)


def row(d, kind, about, s, bearing, height, loud):
    n, delay, high = later(d, s, bearing, height)
    need = max(LEAST, SHARE * len(s))
    out = [*about, kind, len(s), f"{bearing:.1f}", f"{height:.1f}", f"{loud:.1f}", int(n >= need), int(later(d, s, bearing, height, -1)[0] >= need)]
    if n < need:
        return out + [""] * 6
    miss, depth, far, path = min(paths.place(height, high, delay))
    return [*out, f"{high:.1f}", round(1000 * delay), f"{miss:.1f}", *((int(depth), int(far)) if miss < FITS else ("", "")), path]


def recordings(rows):
    out = collections.defaultdict(set)
    for r in rows:
        out[r["recorder"]].add(r["recording"])
    return {k: tuple(sorted(v)) for k, v in out.items()}


def copies(folder, name, recorders, to):
    rows, by, out, rng = read(name, recorders), collections.defaultdict(list), [], np.random.default_rng(20261226)
    for r in rows:
        by[r["recorder"], r["recording"]].append(r)
    for recorder, names in recordings(rows).items():
        for recording, d in tables(folder, recorder, names).items():
            for r in by[recorder, recording]:
                s = np.array(r["times"].split(), float)
                loud = loudness(d, s)
                if np.isfinite(loud).sum() < LEAST:
                    print(f"not in the tables, left out: {recorder} {recording} {r['first']}")
                else:
                    out.append(row(d, "row", (recorder, recording, r["first"]), s, float(r["bearing"]), float(r["height"]), np.nanmedian(loud)))
            for w in np.unique(d["w"][d["w"] >= 0]):
                k = np.flatnonzero(d["w"] == w)
                for i in rng.integers(0, len(k) - EIGHT + 1, WINDOWS) if len(k) >= 60 else ():
                    j = k[i : i + EIGHT]
                    side = np.degrees(np.angle(np.exp(1j * np.radians(d["b"][j])).mean()))
                    out.append(row(d, "hunting", (recorder, recording, f"{d['t'][j[0]]:.3f}"), d["t"][j], side, np.median(d["h"][j]), np.median(d["l"][j])))
    write(to, HEAD, out)
    show(read(to))


def show(rows):
    for kind in ("row", "hunting"):
        some = [r for r in rows if r["kind"] == kind]
        for words, lo, hi in (("all", 0, 99), ("16 to 20 dB", 16, 20), ("20 to 26 dB", 20, 26)):
            k = [r for r in some if lo <= float(r["loud"]) < hi]
            if k:
                after, before = (100 * np.mean([r[c] == "1" for r in k]) for c in ("copy", "before"))
                print(
                    f"{kind:8s}{words:12s}{len(k):5d} on {len({r['recording'][:8] for r in k})} days, with a later copy {after:3.0f}%, the same before the row {before:3.0f}%"
                )
        z = [int(r["depth"]) for r in some if r["depth"]]
        over = sum(r["path"] != "1" for r in some if r["depth"])
        print(
            f"  with a place {len(z)}: "
            + ", ".join(f"{a} to {b} m {n}" for (a, b), n in zip(itertools.pairwise(DEEP), np.histogram(z, DEEP)[0], strict=True))
            + f". {over} of these copies came over the sea floor"
        )


def planted(folder, name, recorders):
    """Each row without a copy stays as it was heard, but as if made at one depth. Its height above the horizon then says how far away it was, and the copy off the surface is calculated: how much later,
    from how high, and fainter by the longer way, by some dB more and by chance. It is put among the clicks of the recording if it is as loud as the faintest of them"""
    P, rows, tries = paths.table(), read(name, recorders), [(lost, scatter) for scatter in (0.0003, 0.003) for lost in (2, 6, 10, 14)]
    names = recordings(rows)
    print(
        "so deep, m | copy found if it loses 2, 6, 10 or 14 dB more than by the longer way | the same if it is scattered by 3 ms | rows that T-3213 would lose because of the copy, at 6 dB"
    )
    for z in (30, 60, 100, 150, 200, 300, 400, 600):
        rng, found, lose = np.random.default_rng(z), [], []
        i = int(np.argmin(abs(paths.DEPTHS - z)))
        ok = np.flatnonzero(np.isfinite(P[i, :, 0, 0]) & np.isfinite(P[i, :, 1, 0]))
        for r in rows:
            h, b, s = float(r["height"]), float(r["bearing"]), np.array(r["times"].split(), float)
            (low, first), (high, second) = P[i, ok[np.argmin(abs(P[i, ok, 0, 0] - h))], :2]
            d = tables(folder, r["recorder"], names[r["recorder"]])[r["recording"]]
            own, need = loudness(d, s), max(LEAST, SHARE * len(s))
            if abs(low - h) > 2 or np.isfinite(own).sum() < LEAST or later(d, s, b, h)[0] >= need:
                continue  # nothing comes from there at this height, or the row is not in the tables, or it has a copy already
            own, hits = np.where(np.isfinite(own), own, np.nanmedian(own)), []
            for lost, scatter in tries:
                loud = own - 20 * np.log10(second / first) - lost + rng.normal(0, 3, len(s))
                k = loud >= d["l"].min()
                more = {
                    "t": s + second - first + rng.normal(0, scatter, len(s)),
                    "b": b + rng.normal(0, 1.5, len(s)),
                    "h": h + high - low + rng.normal(0, 1.5, len(s)),
                }
                both = {c: np.r_[d[c], more[c][k]] for c in "tbh"}
                order = np.argsort(both["t"], kind="stable")
                hits.append(later({c: v[order] for c, v in both.items()}, s, b, h)[0] >= need)
                if (lost, scatter) == tries[1]:
                    beside = k & (loud >= np.median(own) - SOFT) & (np.hypot((more["b"] - b) * np.cos(np.radians(h)), more["h"] - h) < CONE)
                    by = more["t"][:, None] - s[None]
                    lose.append((beside & ~((by > 0) & (by < MERGED)).any(1)).any())
            found.append(hits)
        f = [f"{100 * v:3.0f}%" for v in np.mean(found, 0)]
        print(f"{z:4d} | {' '.join(f[:4])} | {' '.join(f[4:])} | {100 * np.mean(lose):3.0f}% | {len(found)} rows")


# ---------------------------------------------------------------- how high, how far


def minutes(folder, recorder):
    with gzip.open(pathlib.Path(folder) / f"{recorder}.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def heights(folder, name):
    edges = [-90, 4, 8, LOW, 16, 20, 30, 90]
    print("height above the horizon, degrees:", ", ".join(f"{a} to {b}" for a, b in itertools.pairwise(edges)))
    for recorder in recordings(read(name)):
        x = [float(r["height"]) for r in read(name, recorder)]
        y = [float(r["height"]) for r in minutes(folder, recorder) if r["height"]]
        for words, v in (("rows", x), ("minutes of hunting", y)):
            print(f"{recorder} {words:20s}{len(v):6d}: " + " ".join(f"{100 * n / len(v):3.0f}%" for n in np.histogram(v, edges)[0]))


def far(rows):
    """How far away the callers are on the map, if they are CALLER m deep: their height above the horizon says it. NaN if nothing comes from there at this height"""
    P = paths.table()[int(np.argmin(abs(paths.DEPTHS - CALLER))), :, 0, 0]
    k = np.flatnonzero(np.isfinite(P))[::-1]
    return np.interp([float(r["height"]) for r in rows], P[k], paths.RANGES[k], left=np.nan, right=np.nan)


def pairs(folder, name, recorders):
    """Each caller with each hunting whale that has a place in its recording: the number of the whale, its bearing, height and depth, and the distance between the two, NaN if that of the caller is unknown.
    Of a whale the middle of its minutes with a place"""
    rows, seen = read(name, recorders), collections.defaultdict(lambda: collections.defaultdict(list))
    for recorder in recorders.split(","):
        for m in minutes(folder, recorder):
            if m["range"]:
                seen[recorder, m["recording"]][int(m["whale"])].append([float(m[c]) for c in ("bearing", "height", "range", "depth")])
    for r, a in zip(rows, far(rows), strict=True):
        for w, v in sorted(seen[r["recorder"], r["recording"]].items()):
            v = np.array(v)
            side = np.degrees(np.angle(np.exp(1j * np.radians(v[:, 0])).mean()))
            turn = (side - float(r["bearing"]) + 180) % 360 - 180
            if abs(turn) >= OFF:
                h, b, z = np.median(v[:, 1:], 0)
                yield r, w, side, h, z, np.sqrt(a**2 + b**2 - 2 * a * b * np.cos(np.radians(turn)) + (z - CALLER) ** 2)


def apart(folder, name, recorders):
    tell = lambda x: "middle {:.0f}, half between {:.0f} and {:.0f}, nine in ten between {:.0f} and {:.0f}".format(
        *np.percentile(x, [50, 25, 75, 5, 95]).round(-2)
    )
    rows, out, deep = read(name, recorders), collections.defaultdict(list), []
    way = far(rows)
    print(
        f"{len(rows)} callers, {np.isnan(way).sum()} of them come in from too low for {CALLER} m depth. The others, m from the recorder: {tell(way[np.isfinite(way)])}"
    )
    for r, _, _, _, z, m in pairs(folder, name, recorders):
        if np.isfinite(m):
            out[r["recorder"], r["recording"][:8]].append(m)
            deep.append(z)
    every = np.concatenate(list(out.values()))
    print(f"{len(every)} pairs of a call and a hunting whale with a place in the same recording, on {len(out)} days, m between them: {tell(every)}")
    print(f"each day the same: {tell([np.median(v) for v in out.values()])}")
    print(f"depth of these hunting whales: {tell(deep)}")


def near(folder, name, recorders, to):
    rows = [
        (*(r[k] for k in ABOUT[:3]), w, f"{side:.1f}", f"{h:.1f}", f"{z:.0f}", "" if np.isnan(m) else f"{m:.0f}")
        for r, w, side, h, z, m in pairs(folder, name, recorders)
    ]
    write(to, ["recorder", "recording", "first", "whale", "bearing", "height", "depth", "apart"], rows)
    print(len(rows), "pairs,", sum(r[-1] != "" and int(r[-1]) < 2000 for r in rows), "nearer than 2,000 m,", sum(r[-1] == "" for r in rows), "unknown")


# ---------------------------------------------------------------- the planned reading


def encounters(days):
    """Days of one recorder that lie at most APART days after the one before are one encounter"""
    out, last, first = {}, None, None
    for recorder, day in sorted(set(days)):
        at = datetime.datetime.strptime(day, "%Y%m%d")
        if last is None or last[0] != recorder or (at - last[1]).days > APART:
            first = day
        out[recorder, day], last = (recorder, first), (recorder, at)
    return out


def most(rows, hunting):
    """In each encounter that has both: the share of the rows less half that of the hunting whales. Mean and 95% interval (Student's t), how many encounters and rows, and the two shares. rows, hunting: day and yes or no"""
    from scipy.stats import t as student

    of, a, b = encounters([d for d, _ in rows]), collections.defaultdict(list), collections.defaultdict(list)
    for some, to in ((rows, a), (hunting, b)):
        for d, v in some:
            if d in of:
                to[of[d]].append(v)
    both = [e for e in a if e in b]
    x, y = (np.array([np.mean(v[e]) for e in both]) for v in (a, b))
    d = x - y / 2
    half = student.ppf(0.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else np.inf
    return d.mean(), d.mean() - half, d.mean() + half, len(both), sum(len(a[e]) for e in both), x.mean(), y.mean()


def reading(lo, hi, n, rows):
    if rows < ROWS or n < ENCOUNTERS:
        return "too few"
    return "most of these rows were not made where the whales hunt" if hi < 0 else "half of them or more were" if lo > 0 else "cannot tell"


def score(found, folder, name):
    rows, day = read(found), lambda r: (r["recorder"], r["recording"][:8])
    show(rows)
    mine, theirs = ([(day(r), r["copy"] == "1") for r in rows if r["kind"] == kind] for kind in ("row", "hunting"))
    have = {d for d, _ in mine}
    lows = [(day(r), float(r["height"]) < LOW) for r in read(name) if day(r) in have]
    others = [((x, r["recording"][:8]), float(r["height"]) < LOW) for x in sorted({d[0] for d in have}) for r in minutes(folder, x) if r["height"]]
    for words, a, b in (("a later copy", mine, theirs), (f"from lower than {LOW} degrees", lows, others)):
        d, lo, hi, n, used, x, y = most(a, b)
        print(
            f"{words}: rows {100 * x:.0f}%, hunting {100 * y:.0f}%, each of {n} encounters the same ({used} rows). Rows less half of hunting {100 * d:+.0f} points ({100 * lo:+.0f} to {100 * hi:+.0f}): {reading(lo, hi, n, used)}"
        )


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    steps = {
        "lists": (lists, 5),
        "copies": (copies, 4),
        "planted": (planted, 3),
        "heights": (heights, 2),
        "apart": (apart, 3),
        "score": (score, 3),
        "near": (near, 4),
    }
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
