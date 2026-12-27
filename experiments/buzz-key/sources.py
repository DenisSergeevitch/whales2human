"""T-3375. Read verified columns and reproduce T-2964's reference by row."""
import csv
import gzip
import hashlib
import re
import struct
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

HERE = Path(__file__).resolve().parent
FILES = {
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "mtabs.rd": "d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe",
    "experiment_clean.RData": "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
}
NEW = "Supplementary_data.Rdata"
OLD = "Manuscript_mtab_etab.Rd"
ARCHIVE = "experiment_clean.RData"
SHORT = {"sw19_" + k for k in ("241b", "243a", "244a", "245a", "255d", "259b")}
REPAIR = {"sw19_244a", "sw19_255b"}


def check(path, name):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != FILES[name]:
            raise ValueError(f"Expected pinned {name}")


def minute_files(folder, follow_up=False):
    for name in NEW, "mtabs.rd":
        check(folder / name, name)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        bundle = rdata.read_rda(folder / NEW)
        m = bundle["mtab"][["ind", "datetime", "depth_first", "BUZZ_pres"]].copy()
        if follow_up:
            m["fluken"] = bundle["mtab"].fluken
            m["source_name"] = m.index.to_numpy(int)
        m["baseline"] = np.asarray(bundle["fitBool_baseline"], bool)
        m["ind"] = m.ind.astype(str)
        m.index = np.arange(1, len(m) + 1)
        small = rdata.read_rda(folder / "mtabs.rd")["mtab"]
    if len(m) != 17710 or m.BUZZ_pres.count() != 17426:
        raise ValueError("S160W inventory")
    return m, small


def strings(b, start, n):
    pos = start
    for _ in range(n):
        flag, size = struct.unpack_from(">Ii", b, pos)
        if flag & 255 != 9 or not -1 <= size < 65536:
            raise ValueError("Bad XDR string")
        pos += 8
        yield b[pos:pos + size].decode("ascii") if size >= 0 else ""
        pos += max(0, size)


def vectors(b, n, width, names_at, wanted):
    # Only length-n headers in this digest-pinned XDR data frame.
    if struct.unpack_from(">II", b) != (0x313, width):
        raise ValueError("Wrong frame")
    names = list(strings(b, names_at, width))
    headers = [m.start() for m in re.finditer(
        rb"\x00..[\x0a\x0d\x0e\x10]" + re.escape(struct.pack(">I", n)), b[:names_at], re.S)]
    if len(headers) != width:
        raise ValueError(f"Expected {width} headers, got {len(headers)}")
    out = {}
    for name in wanted:
        pos = headers[names.index(name)]
        kind = b[pos + 3]
        if kind == 16:
            out[name] = list(strings(b, pos + 8, n))
        else:
            out[name] = np.frombuffer(b, ">f8" if kind == 14 else ">i4", n, pos + 8).astype(float)
    return pd.DataFrame(out, index=np.arange(1, n + 1))


def archive(path, follow_up=False, *, all_years=False):
    """Never load an R workspace. Layout of the events follows T-2648's intervals.py."""
    check(path, ARCHIVE)
    with gzip.open(path) as f:
        f.seek(177151528)
        b = f.read(230734158 - 177151528 + 4096)
        full = vectors(b, 37301, 182, 230734158 - 177151528,
                       ["Deploy", "datetime", "sfromtot", "depth_first", "depth_mean",
                        "ind", "audits", "nBUZZ"] +
                       (["nBUZZ2", "BUZZ", "BUZZ2", "aud_deploy"] if follow_up else []))
        del b
        f.seek(527381899)
        b = f.read(534988669 - 527381899 + 1024)
    events = vectors(b, 53567, 17, 534988669 - 527381899,
                     ["ind", "sfromtot", "GMTtime", "label"] +
                     (["label_orig", "duration", "prev", "sfromFC", "FC"] if follow_up else []))
    loc = b.index(struct.pack(">II", 16, 44), 16 + 4 * len(events), 527596981 - 527381899)
    tags = list(strings(b, loc + 8, 44))
    if len(set(tags)) != 44 or not events.ind.isin(range(1, 45)).all():
        raise ValueError("Event deployment codes")
    events["Deploy"] = np.asarray(tags)[events.ind.to_numpy(int) - 1]
    if all_years:
        return events, full
    return events[events.Deploy.str.startswith("sw19_")], full[full.Deploy.str.startswith("sw19_")]


def rebuild(folder, pages, m, dest):
    """Run the unmodified T-2964 page assignment. Store only coverage and repair ranges."""
    sys.path.insert(0, str(HERE.parent / "buzz-marks"))
    from plots import Plots, tables, pinned
    pinned(folder / "plots.pdf", "plots")
    plots = Plots(pages, tables(folder / NEW, folder / OLD))
    with dest.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["deployment", "first_row", "last_row", "add_starts_per_row"])
        for k, g in m.groupby("ind"):
            n, covered = plots.minutes(k)
            add = covered & (g.BUZZ_pres.to_numpy(float) == 0) & (k in REPAIR)
            code = np.where(covered, np.where(add, n, 0), -1)
            for run in np.split(np.arange(len(g)), np.flatnonzero(np.diff(code)) + 1):
                if code[run[0]] >= 0:
                    out.writerow([k, g.index[run[0]], g.index[run[-1]], code[run[0]]])


def reference(m, path):
    """One-based positions, inclusive. Omitted ranges are outside plotted coverage."""
    digest = hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()
    if digest != "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61":
        raise ValueError("Unexpected T-2964 reference")
    covered = np.zeros(len(m), bool)
    count = np.zeros(len(m), int)
    with path.open(encoding="utf-8") as f:
        for k, a, b, n in list(csv.reader(f))[1:]:
            sl = slice(int(a) - 1, int(b))
            if covered[sl].any() or not (m.ind.iloc[sl] == k).all():
                raise ValueError("Overlapping or misplaced reference")
            covered[sl], count[sl] = True, int(n)
    m["drawn"], m["add"] = covered, count
    valid = m.BUZZ_pres.notna()
    m["unchecked"] = valid & ~covered & m.ind.isin(SHORT)
    actual = ((valid & covered).sum(), m.unchecked.sum(), (count > 0).sum(),
              (m.baseline & (count > 0)).sum(), count.sum())
    if actual != (12760, 1371, 257, 220, 317):
        raise ValueError(f"T-2964 reference did not reproduce: {actual}")
    for k, required in [("sw19_244a", 140), ("sw19_255b", 117)]:
        if ((m.ind == k) & (count > 0) & (m.BUZZ_pres == 0)).sum() != required:
            raise ValueError(f"Reference repair mismatch on {k}")
    return m
