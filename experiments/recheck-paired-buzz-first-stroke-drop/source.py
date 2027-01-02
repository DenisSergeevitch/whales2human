"""Pinned source conversion shared by both implementations."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

from collections import defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import types

import numpy as np
import rdata

PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
PRIMARY = (PAIRS[0], PAIRS[3])
BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
DIGESTS = (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19",
)


@dataclass(frozen=True)
class Row:
    time: int
    loc: int
    depth: float
    stroke: float
    buzz: float
    baseline: bool
    exposed: bool


def pin(path, digest):
    if sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected digest: {path}")


def original(path):
    pin(path, DIGESTS[0])
    data = rdata.read_rda(path)
    table = data["mtab"]
    baseline = data["fitBool_baseline"].astype(float)
    names = {tag for pair in PAIRS for tag in pair}
    fields = ("datetime", "depth_first", "fluken", "BUZZ_pres", "TS", "NS", "SEL_max_incr")
    values = table[list(fields)].to_numpy(dtype=float, na_value=np.nan)
    tags = defaultdict(list)
    for i, ind in enumerate(table.ind):
        tag = str(ind).removeprefix("sw19_")
        if tag in names:
            time, depth, stroke, buzz, ts, ns, sel = values[i]
            tags[tag].append(Row(round(time), i + 1, depth, stroke, buzz,
                                 baseline[i] == 1 and ts == 0, ns == 1 or sel > 0))
    for tag in names:
        times = [row.time for row in tags[tag]]
        if not times or len(set(times)) != len(times) or times != sorted(times):
            raise ValueError(f"Invalid source grid for {tag}")
    return dict(tags)


def repair(new, old, pdf, tags):
    """Use the pinned published repair's exact edit masks without copying the archive."""
    import pymupdf

    pin(old, DIGESTS[1])
    pin(pdf, DIGESTS[2])
    source = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/buzz-marks/plots.py"]
    )
    plots = types.ModuleType("pinned_plots")
    exec(compile(source, "pinned experiments/buzz-marks/plots.py", "exec"), plots.__dict__)
    pages = {}
    with pymupdf.open(pdf) as document:
        for i in range(1, len(document) + 1):
            page = plots.page((str(pdf), i))
            if page:
                n, buzz, line, info = page
                pages.update({f"{n}_buzz": buzz, f"{n}_line": line, f"{n}_info": info})
    with tempfile.TemporaryDirectory(dir=Path(pdf).resolve().parent) as folder:
        cache = Path(folder) / "plots.npz"
        np.savez_compressed(cache, **pages)
        index = plots.Plots(cache, plots.tables(new, old))
        edits = {}
        for tag in ("244a", "255b"):
            full = f"sw19_{tag}"
            lost = index.lost(full)
            excluded = plots.hit_dives(index, full)
            if not np.array_equal(np.rint(index.tab[full][0]).astype(int), [r.time for r in tags[tag]]):
                raise ValueError(f"Repair order mismatch: {tag}")
            edits[tag] = (lost, excluded)

    filled, masked = dict(tags), dict(tags)
    qc = {}
    for tag, (lost, excluded) in edits.items():
        rows = tags[tag]
        if any(row.buzz != 0 for row, edit in zip(rows, lost) if edit):
            raise ValueError(f"Repair would overwrite an unexpected flag: {tag}")
        filled[tag] = [replace(row, buzz=1.0) if edit else row
                       for row, edit in zip(rows, lost)]
        masked[tag] = [replace(row, baseline=False) if edit else row
                       for row, edit in zip(rows, excluded)]
        qc[tag] = dict(restored=int(lost.sum()), mask_rows=int(excluded.sum()),
                       eligible_before=int(sum(row.baseline for row, edit in zip(rows, excluded) if edit)))
    if sum(row["restored"] for row in qc.values()) != 257:
        raise ValueError(f"Published restoration did not reproduce: {qc}")
    return filled, masked, qc
