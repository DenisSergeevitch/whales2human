"""Pinned pressure records. Every returned piece is finite and continuous at 1 Hz."""
import hashlib
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "dive-memory-again"))
import tags


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"wrong file: {path.name}")


def split(tag, group, block, date, z, time=None, offset=0):
    edge = ~np.isfinite(z)
    cut = edge[:-1] | edge[1:]
    if time is not None:
        cut |= np.diff(time) != 1
    stops = np.r_[0, np.flatnonzero(cut) + 1, len(z)]
    for a, b in zip(stops, stops[1:]):
        if a < b and not edge[a]:
            yield (tag, group, block, date, a + offset, z[a:b])


def gulf(folder, replay=False, clocks=None):
    with tempfile.TemporaryDirectory() as tmp:
        name = "accessory.csv.zip"
        (Path(tmp) / name).symlink_to((folder / name).resolve())
        data = tags.load(tmp)  # archive checked before use, no previous cache
        if replay:
            import dive_memory_again as original
            saved = sys.argv
            try:
                sys.argv = ["dive_memory_again.py", tmp]
                original.main()
            finally:
                sys.argv = saved
    for k, (t, z) in sorted(data.items()):
        if clocks is not None:
            clocks[k] = t
        yield from split(k, "2007" if k.startswith("44") else k, k, k, z, t)


def dives(parts, minimum=1):
    """Yield a ledger of all runs starting past second 60 including unscored ones."""
    for tag, group, block, date, lo, z in parts:
        edges = np.flatnonzero(np.diff(np.r_[False, z >= 10, False]))
        history = []
        for a, b in zip(edges[::2], edges[1::2]):
            if a <= 60:
                continue
            v = z[a:b]
            top = v.max()
            issued = len(history) >= 2
            row = dict(tag=tag, group=group, block=block, date=date, piece=lo,
                       start=lo + a, stop=lo + b, n=len(history), issued=issued)
            if issued:
                row.update(mean=np.mean(history), last=history[-1], gap=a - previous)
            if b == len(z):
                row.update(reason="incomplete")
            elif top < 200:
                row.update(reason="shallow")
            elif b - a < minimum:
                row.update(reason="short")
            else:
                y = np.median(v[v >= .8 * top])
                row.update(reason="score" if issued else "cold", bottom=y,
                           maximum=top, early=v[:601].max())
                history.append(y)
                previous = b
            yield row


# UUID prefix to attachment cap in seconds, campaign, dependence block, date.
JP = {
    "3c6b030a": (14040, "Nemuro", "141", "26"),
    "6965854a": (14400, "Nemuro", "18", "18"),
    "7999363d": (19800, "Nemuro", "18", "18"),
    "da23d6e1": (28080, "Ogasawara", "O5a", "09"),
    "f64bed83": (32400, "Nemuro", "141", "27"),
}


def japan(folder, variant="cap"):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        k = name[:8]
        cap, group, block, date = JP[k]
        path = folder / name
        verify(path, digest)
        raw = pd.read_csv(path, usecols=["time", "depth"], float_precision="round_trip")
        clock = pd.to_datetime(raw.time, utc=True, format="ISO8601").to_numpy("datetime64[ns]")
        if np.isnat(clock).any():
            raise ValueError(k)
        lo = 300 if variant == "inward" else 0
        stop = len(raw) if variant == "full" else min(len(raw), cap) - lo
        z = raw.depth.to_numpy(dtype=float)[lo:stop]
        t = (clock[lo:stop] - clock[lo]) / np.timedelta64(1, "s")
        yield from split(k, group, block, date, z, t, lo)


def dominica(folder, table, revised=False):
    path = EXP / "behaviour-labels/deployments.csv"
    verify(path, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    inventory = pd.read_csv(path, index_col="tag")
    files = {}
    for panel in ["next-move", "next-move-again"]:
        for line in (EXP / panel / "inputs.sha256").read_text().splitlines():
            digest, name = line.split()
            if name == "retag.csv":
                verify(table, digest)
            elif name.endswith(".mat"):
                verify(folder / name, digest)
                files[Path(name).name[:9]] = folder / name
    c = pd.read_csv(table, usecols=["Tag", "IDN", "Focal"], dtype={"Focal": str})
    group = {k: k[:8] for k in files}
    focus = c[(c.Focal == "1.0") & (c.IDN != 9999)]
    for _, rows in focus.groupby("IDN"):
        linked = {group[k] for k in files if "sw" + k[-4:] in set(rows.Tag)}
        if linked:
            group = {k: min(linked) if g in linked else g for k, g in group.items()}
    update = dict(zip("115b 134a 061c 119a 133b 078c".split(),
                      [3196, 13469, 21804, 33419, 16265, 36146])) if revised else {}
    for k, p in sorted(files.items()):
        if k == "sw15_061c":
            continue
        mat = loadmat(p, variable_names=["p", "fs"])
        z, fs = mat["p"].ravel().astype(float), float(mat["fs"].item())
        s = np.arange(int((len(z) - 1) / fs))
        z = z[np.rint(s * fs).astype(int)]
        on, off = inventory.loc[k, ["on_whale_s", "off_whale_s"]]
        off = update.get(k[-4:], off)
        if k.endswith("078c"):
            off = min(off, 16346)
        cuts = [on] + ([6433] if k.endswith("091a") else []) + [off]
        for a, b in zip(cuts, cuts[1:]):
            yield from split(k, group[k], k[:8], k[:8], z[a:b], offset=a)
