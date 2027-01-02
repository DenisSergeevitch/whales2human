"""Check early times, duplicate drives and nonoverlapping pressure controls."""

import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

import h5py

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract
import measure
import recount as rc


START = {
    "E0": "21:40:56", "E1": "21:41:17",
    "78": "21:44:25", "79": "21:49:28", "80": "21:52:35", "81": "21:55:17",
}


def acquire(dest, opener):
    dest = Path(dest).resolve()
    if dest.is_relative_to(HERE.parent) or any((q / ".git").exists() for q in (dest, *dest.parents)):
        raise ValueError("Keep recordings outside the repository")
    fname = extract.FILES[0][0]
    t0 = datetime.strptime(fname[:20], extract.UTC)
    name = f"Recordings/{fname}.hdf5"
    lines = []
    with opener(name) as stream, h5py.File(stream, "r") as f:
        assert sorted(f["emissions"]) == ["2023-11-27--" + START[str(k)].replace(":", "-") for k in rc.NOV]
        for label, clock in START.items():
            t = datetime.fromisoformat("2023-11-27T" + clock)
            tick = int((t - t0).total_seconds())
            for sec in (0, -2, 2):
                if sec == 0 and label.isdigit():
                    continue
                for b in rc.BUOYS:
                    ds = f["recorders/Rec-" + b + "/channels/Tetra-Top"]
                    out = f"e{label}.{sec}.{b}.f32"
                    blocks, digest = extract.cut(ds, t0, tick + sec, "Pa", dest / out)
                    lines.append((out, name, label, clock, sec, blocks, digest))
            print("early windows", label, clock, flush=True)
    assert len(lines) == 56
    with (dest / "early-cuts.tsv").open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("cut", "file", "start", "utc", "shift_s", "offset:size", "sha256"))
        writer.writerows(lines)


def measure_again(source, output):
    measure.verify(source)
    with (HERE / "early-cuts.tsv").open("r", encoding="ascii") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 56
    for row in rows:
        path = source / row["cut"]
        assert path.parent == source and sha256(path.read_bytes()).hexdigest() == row["sha256"]
    v = {(i, h): measure.filtered(source / f"v{i}.{h}.f32")[0]
         for i in rc.NOV for h in extract.CHANNELS}
    with output.open("x", encoding="ascii", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("slot", "start", "buoy", "channel", "shift_s", "lag1", "lag2", "rho1", "rho2"))
        for i in rc.NOV:
            for j in rc.NOV:
                if i != j:
                    peaks = measure.pair(v[i, "speaker"], v[j, "speaker"], -1000, 65000, 0)
                    out.writerow((i, j, "-", "speaker", 0, *peaks))
        for key in START:
            for sec in (0, -2, 2):
                for b in rc.BUOYS:
                    name = (f"p{key}.{b}.f32" if sec == 0 and key.isdigit()
                            else f"e{key}.{sec}.{b}.f32")
                    pressure = measure.filtered(source / name)[0]
                    for i in rc.NOV:
                        for ch in (("speaker",) if sec else extract.CHANNELS):
                            lo = 0 if ch == "speaker" else -1000
                            peaks = measure.pair(v[i, ch], pressure, lo, 65000, 0)
                            out.writerow((i, key, b, ch, sec, *peaks))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    mode, src, dst = sys.argv[1:]
    if mode == "extract":
        acquire(dst, lambda name: (Path(src) / name).open("rb"))
    elif mode == "measure":
        measure_again(Path(src), Path(dst))
    else:
        raise ValueError("Choose extract or measure")
