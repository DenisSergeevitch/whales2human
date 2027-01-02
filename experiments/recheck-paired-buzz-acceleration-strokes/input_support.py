"""Access the pinned S160W minute table and define the registered audit cohorts."""
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

EXPERIMENTS = Path(__file__).resolve().parents[1]
PIN = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
PAIR_CODES = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
PAIRS = tuple(tuple("sw19_" + code for code in pair) for pair in PAIR_CODES)
LOST = {
    "sw19_244a": ("09-02 15:51", "09-02 16:51", "09-02 17:45", "09-02 18:44", "09-02 19:40", "09-02 20:41"),
    "sw19_255b": ("09-12 11:04", "09-12 13:06", "09-12 15:05", "09-12 16:06", "09-12 17:09", "09-12 18:14"),
}
SOURCE_SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PLOT_SHA = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"


@dataclass
class Series:
    time: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray
    mask: np.ndarray

    def head(self, stop):
        return Series(*(array[:stop] for array in vars(self).values()))


def read_source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("S160W input does not match the registered SHA-256")
    reader = EXPERIMENTS / "buzz_rdx.py"
    if reader.is_file():
        return runpy.run_path(str(reader))["read_table"](path)
    # Isolated worktrees can omit prior experiments. Read the reviewed base decoder.
    content = subprocess.check_output(
        ["git", "show", f"{PIN}:experiments/buzz_rdx.py"], cwd=EXPERIMENTS.parent,
    )
    from types import ModuleType
    import sys

    module = ModuleType("whales2human_buzz_rdx")
    sys.modules[module.__name__] = module
    exec(compile(content, str(reader), "exec"), module.__dict__)
    return module.read_table(path)


def minute_series(frame):
    output = {}
    for pair in PAIRS:
        for tag in pair:
            indexes = np.flatnonzero(frame["tag"] == tag)
            indexes = indexes[np.argsort(frame["datetime"][indexes], kind="stable")]
            time = np.rint(frame["datetime"][indexes] * 1000).astype(np.int64)
            if not np.all(np.diff(time) > 0):
                raise ValueError(f"Repeated timestamps for {tag}")
            output[tag] = Series(
                time, frame["row"][indexes], frame["depth_first"][indexes], frame["fluken"][indexes],
                frame["BUZZ_pres"][indexes], frame["baseline"][indexes] == 1,
            )
    return output


def drop_dive_rows(series):
    dropped = {}
    for tag, starts in LOST.items():
        data = series[tag]
        for stamp in starts:
            target = int(datetime.fromisoformat("2019-" + stamp).replace(tzinfo=timezone.utc).timestamp() * 1000)
            positions = np.flatnonzero(np.abs(data.time - target) < 60000)
            # Published locators display the minute by truncating seconds.
            positions = positions[(data.time[positions] >= target) & (data.time[positions] < target + 60000)]
            if len(positions) != 1:
                raise ValueError(f"Expected one source minute for {tag} {stamp}")
            first = int(positions[0])
            shallow = np.flatnonzero(data.depth[first + 1:] < 15)
            if not len(shallow) or data.depth[first] < 15 or first == 0 or not data.depth[first - 1] < 15:
                raise ValueError(f"Invalid published dive boundary for {tag} {stamp}")
            stop = first + 1 + int(shallow[0])
            dropped.setdefault(tag, []).extend(int(row) for row in data.row[first:stop])
    return dropped


def make_versions(series, repair_path):
    dropped = drop_dive_rows(series)
    versions = {
        "drop": {
            tag: replace(data, mask=data.mask & ~np.isin(data.row, dropped.get(tag, [])))
            for tag, data in series.items()
        },
        "original": series,
    }
    if repair_path:
        repair = json.loads(repair_path.read_text(encoding="utf-8"))
        if repair["plot_sha256"] != PLOT_SHA or repair["table_sha256"] != SOURCE_SHA:
            raise ValueError("Repair provenance differs from pinned inputs")
        rows = {tag: set(values) for tag, values in repair["rows"].items()}
        if set(rows) != set(LOST) or {tag: len(ids) for tag, ids in rows.items()} != {"sw19_244a": 140, "sw19_255b": 117}:
            raise ValueError("Repair is missing published lost-minute pointers")
        filled = {}
        for tag, data in series.items():
            insert = np.isin(data.row, list(rows.get(tag, [])))
            if insert.sum() != len(rows.get(tag, [])) or np.any(data.buzz[insert] != 0):
                raise ValueError(f"Repair does not resolve to unique zero flags on {tag}")
            filled[tag] = replace(data, buzz=np.where(insert, 1.0, data.buzz))
        versions["filled"] = filled
    return versions, dropped
