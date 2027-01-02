"""Search all 180 keys at second 7 for the four 27 November starts.

Opens a local copy of the recording. Never contacts the archive.
"""

import csv
import sys
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "drive-contrast"))
import choose as c

NAME = "2023-11-27--21-35-43--00-27-37.hdf5"
STARTS = {78: 522, 79: 825, 80: 1012, 81: 1174}
KNOWN = {78: [80], 79: [81]}
OPEN = (80, 81)
BUOYS = "ABCD"
RATE = 100000
SHAM = 13700
DELAYS = [d for d in range(-3200, 3201, 800) if d]


def views():
    return [(j, b) for j in STARTS for b in BUOYS]


def cut(channel, second):
    x = np.asarray(channel[second * RATE : (second + 1) * RATE], dtype="<f4")
    return c.cuts.trace(x)


def pins():
    """Second-12 digests already published for every start and buoy."""
    out = {}
    for stage in ("search", "check"):
        path = HERE.parent / "drive-catalog" / f"{stage}.sha256"
        for line in path.read_text().splitlines():
            digest, name = line.split()
            out[name] = digest
    return out


def distance(buoy, source, start, second):
    parts = [
        (buoy[k][start + second] - source[k][second]) ** 2 for k in ("x", "y", "depth")
    ]
    return np.asarray([np.sqrt(sum(parts))], "<f8")


def extract(source, root, known):
    """Save second 7, but only if the file is the recording used before."""
    root.mkdir(parents=True, exist_ok=True)
    checked = 0
    with h5py.File(source, "r") as f:
        t0 = datetime.strptime(NAME[:20], c.cuts.FMT)
        c.require(datetime.fromisoformat(f.attrs["start_time"]) == t0, "file clock")
        for j, b in views():
            start = STARTS[j]
            stamp = (t0 + timedelta(seconds=start)).strftime(c.cuts.FMT)
            src = f["emissions"][stamp]["track"]
            rec = f["recorders"]["Rec-" + b]
            phones = [rec["channels/Tetra-" + k] for k in c.cuts.PHONES]
            for ch in phones:
                c.require(
                    ch.attrs["sample_rate"] == RATE
                    and ch.attrs["signal_unit"] == "Pa"
                    and ch.attrs["start_time"] == f.attrs["start_time"],
                    "channel clock or units",
                )
            old = {f"{j}{b}.f64": distance(rec["track"], src, start, 12).tobytes()}
            new = {f"{j}{b}.f64": distance(rec["track"], src, start, 7).tobytes()}
            for i, ch in enumerate(phones):
                old[f"{j}{b}-{i}.f32"] = cut(ch, start + 12)
                new[f"{j}{b}-{i}.f32"] = cut(ch, start + 7)
            for name, data in old.items():
                c.require(sha256(data).hexdigest() == known[name], "not pinned " + name)
                checked += 1
            for name, data in new.items():
                c.cuts.save(root / name, data)
    return checked


def names():
    ext = (".f64", *(f"-{i}.f32" for i in range(4)))
    return [f"{j}{b}{x}" for j, b in views() for x in ext]


def manifest(root):
    return "".join(
        f"{sha256((root / n).read_bytes()).hexdigest()}  {n}\n" for n in names()
    )


def usable(sets, buoys):
    return [
        b
        for b in buoys
        if all((j, b) in sets and sets[j, b] == keys for j, keys in KNOWN.items())
    ]


def verdict(sets, sham, buoys=BUOYS):
    """Return the reason and one label per open start."""
    if any(sham[v] for v in sham if v[1] in buoys):
        return "invalid", {}
    good = usable(sets, buoys)
    if len(good) < 3:
        return "inconclusive", {}
    labels = {}
    for j in OPEN:
        found = [sets.get((j, b)) for b in good]
        if all(x == [] for x in found):
            labels[j] = "absent"
        elif found[0] and len(found[0]) == 1 and all(x == found[0] for x in found):
            labels[j] = f"key {found[0][0]}"
        else:
            labels[j] = "unresolved"
    absent = all(x == "absent" for x in labels.values())
    return ("pass" if absent else "reject"), labels


def left_out(path):
    """Largest other score on each known start: what remains without its key."""
    with path.open() as f:
        head, *rows = csv.reader(f, delimiter="\t")
    c.require(head == ["event", *map(str, range(180))] and len(rows) == 12, "table")
    out = {}
    for row in rows:
        j = int(row[0])
        x = np.array(row[1:], dtype=float)
        c.require(np.isfinite(x).all(), "score")
        out[j] = (x[j], np.delete(x, j).max())
    return out


def report_left_out():
    rows = left_out(HERE.parent / "drive-contrast/evidence/7-aligned.tsv")
    silent = sum(rest < 0.15 for _, rest in rows.values())
    print("known starts", len(rows), "silent without the listed key", silent)
    print(
        "weakest listed",
        f"{min(a for a, _ in rows.values()):.6f}",
        "largest other",
        f"{max(b for _, b in rows.values()):.6f}",
    )


def score(root):
    c.catalog(root)
    c.require(
        manifest(root / "seven27") == (HERE / "seven27.sha256").read_text(),
        "pressure digests",
    )
    lib = c.bank(c.waves(root, 7))
    sets, sham, held = {}, {}, {}
    print("start buoy range first:score second:score hits max_shifted shifted_hits")
    for j, b in views():
        folder = root / "seven27"
        (dist,) = np.fromfile(folder / f"{j}{b}.f64", dtype="<f8")
        if not 0 < dist < 150:
            print(j, b, f"{dist:.1f}", "excluded by range")
            continue
        delay = round(dist * RATE / 1450)
        ys = [c.wave(folder / f"{j}{b}-{i}.f32") for i in range(4)]
        held[j, b] = (ys, delay)
        real, late = (c.match(lib, ys, delay + d) for d in (0, SHAM))
        sets[j, b], sham[j, b] = c.scan.hits(real), c.scan.hits(late)
        top = np.argsort(-real, kind="stable")[:2]
        print(
            j,
            b,
            f"{dist:.1f}",
            *(f"{k}:{real[k]:.6f}" for k in top),
            sets[j, b],
            f"{late.max():.6f}",
            sham[j, b],
            flush=True,
        )
    reason, labels = verdict(sets, sham)
    print("usable buoys", usable(sets, BUOYS))
    for b in BUOYS:
        print("omit", b, *verdict(sets, sham, BUOYS.replace(b, "")))
    for j in OPEN:
        if labels.get(j) != "absent":
            continue
        for b in usable(sets, BUOYS):
            ys, delay = held[j, b]
            wide = np.stack([c.match(lib, ys, delay + d) for d in DELAYS])
            at, k = np.unravel_index(wide.argmax(), wide.shape)
            print(
                "wider",
                j,
                b,
                f"{k}:{wide[at, k]:.6f} at {DELAYS[at]}",
                sorted({int(i) for i in np.nonzero(wide >= 0.15)[1]}),
            )
    print("verdict", reason, labels)


def main(args):
    if args == ["left-out"]:
        report_left_out()
    elif len(args) == 3 and args[0] == "extract":
        out = Path(args[2]) / "seven27"
        n = extract(Path(args[1]), out, pins())
        print("matched earlier second-12 digests", n, file=sys.stderr)
        print(manifest(out), end="")
    elif len(args) == 2 and args[0] == "score":
        score(Path(args[1]))
    else:
        raise SystemExit("left-out | extract RECORDING ROOT | score ROOT")


if __name__ == "__main__":
    main(sys.argv[1:])
