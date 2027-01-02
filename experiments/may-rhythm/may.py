"""Crossovers in recorded energy on two simultaneously instrumented subjects.

Link rows acoustically by their annotated gaps first. Only the specified
blocks around the opening and before the *first* click enter a contrast.
"""

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise, product
from math import isfinite, log10
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PINS, pinned, table

FS = 60000
# Centres relative to the annotation, half widths, in samples
REGIONS = {
    "native": (0, 90),
    "width1": (0, 30),
    "width5": (0, 150),
    "left": (-60, 90),
    "right": (60, 90),
    "negative": (-1800, 90),
}
TRUE = list(REGIONS)[:-1]


@dataclass(frozen=True)
class Mark:
    clip: str
    line: int
    times: tuple
    role: str

    @property
    def ix(self):
        return self.clip[5] + self.clip.split("_")[-1]

    @property
    def gaps(self):
        return tuple(v - u for u, v in pairwise(self.times))


def roster(folder):
    sheets, sounds = {}, {}
    for fname in PINS:
        if not fname.startswith("sw140"):
            continue
        path = pinned(folder, fname)
        if path.suffix == ".flac":
            info = sf.info(str(path))
            assert (info.samplerate, info.channels, info.subtype) == (FS, 1, "PCM_16")
            sounds[path.stem] = path
            continue
        page = xlrd.open_workbook(str(path), on_demand=True).sheet_by_index(0)
        assert [x.strip() for x in page.row_values(0)[:2]] == ["Coda size", "Focal"]
        calls = []
        for i in range(1, page.nrows):
            r = page.row_values(i)
            ticks = tuple(round(v * FS) for v in r[4:] if v != "")
            if len(ticks) >= 4 and len(ticks) == r[0] and all(x < y for x, y in pairwise(ticks)):
                role = str(int(r[1])) if r[1] in (0, 1) else "?"
                calls.append(Mark(path.stem, i + 1, ticks, role))
        sheets[path.stem] = calls
    assert len(sounds) == len(sheets) == 7 and set(sounds) == set(sheets)
    return sheets, sounds


def links(sheets, global_rule):
    groups, degree = defaultdict(list), Counter()
    for x, y in product(sorted(sheets), repeat=2):
        if not (x.startswith("sw140a") and y.startswith("sw140b")):
            continue
        for a, b in product(sheets[x], sheets[y]):
            if global_rule and "?" in (a.role, b.role):
                continue
            if (
                len(a.times) == len(b.times)
                and max(abs(i - j) for i, j in zip(a.gaps, b.gaps)) <= 120
            ):
                groups[x, y].append((a, b))
                degree.update([a, b])
    for edges in groups.values():
        local = Counter(x for group in edges for x in group)
        weights = degree if global_rule else local
        pairs = [(a, b) for a, b in edges if weights[a] == weights[b] == 1]
        lags = [b.times[0] - a.times[0] for a, b in pairs]
        if len(pairs) < 4:
            continue
        for i, (a, b) in enumerate(pairs):
            jitter = lags[i] - median(lags[:i] + lags[i + 1 :])
            yield a, b, jitter


def block(s, i, j):
    if i < 0 or j > len(s) or i >= j:
        raise ValueError(f"No coverage for block {i}, {j}")
    s.seek(i)
    return s.read(j - i, dtype="int16").astype("float64")


def measure(filename, m):
    with sf.SoundFile(filename) as s:
        b = m.times[0]
        noise = block(s, b - 10800, b - 1260).reshape(53, 180)
        den = np.median(((noise - noise.mean(axis=1, keepdims=True)) ** 2).mean(axis=1))
        if den <= 0:
            raise ValueError("zero background")
        rail = abs(noise).max()
        result = {}
        for variant, (delay, w) in REGIONS.items():
            raw = np.stack([block(s, j + delay - w, j + delay + w) for j in m.times[:3]])
            max_abs = int(max(rail, abs(raw).max()))
            powers = ((raw - raw.mean(axis=1, keepdims=True)) ** 2).mean(axis=1)
            q = [10 * log10(p / den) if p > 0 else -float("inf") for p in powers]
            result[variant] = (median(q), min(q), max_abs)
    return (10 * log10(den / (2**30)), result)


def direction(value):
    return "a" if value >= 6 else "b" if value <= -6 else "-"


def contrast(pair, wave):
    a, b, jitter = pair
    na, qa = measure(wave[a.clip], a)
    nb, qb = measure(wave[b.clip], b)
    for v in REGIONS:
        x, mx, ax = qa[v]
        y, my, ay = qb[v]
        if not isfinite(x - y):
            raise ValueError("no signal contrast")
        clipped = max(ax, ay) >= 32767
        enough = min(mx, my) >= 6
        valid = not clipped and enough
        yield {
            "pair": a.ix + "_" + b.ix,
            "a_line": a.line,
            "b_line": b.line,
            "roles": a.role + b.role,
            "variant": v,
            "jitter_ms": round(jitter / 60, 6),
            "Q_a": round(x, 6),
            "Q_b": round(y, 6),
            "gap_dB": round(x - y, 6),
            "noise_a": round(na, 6),
            "noise_b": round(nb, 6),
            "signal_gap": round(x - y + na - nb, 6),
            "min_click": round(min(mx, my), 6),
            "peak_a": ax,
            "peak_b": ay,
            "rail": int(clipped),
            "soft_rail": int(max(ax, ay) >= 32000),
            "supported": int(enough),
            "ok": int(valid),
            "Q": direction(x - y) if valid else "-",
            "signal": direction(x - y + na - nb) if valid else "-",
            "quieter": direction(nb - na) if valid else "-",
        }


def summarize(rows, variants):
    out = []
    for pair in sorted({r["pair"] for r in rows}):
        for role in ["all", "00", "01", "10", "11", "unknown"]:
            for v in variants:
                selected = [
                    r
                    for r in rows
                    if r["variant"] == v
                    and r["pair"] == pair
                    and (
                        role == "all"
                        or role == r["roles"]
                        or (role == "unknown" and "?" in r["roles"])
                    )
                ]
                details = {"pair": pair, "roles": role, "variant": v, "matched": len(selected)}
                for flag in ("rail", "soft_rail", "supported", "ok"):
                    details[flag] = sum(r[flag] for r in selected)
                for f in ("Q", "signal", "quieter", "robust"):
                    for k in ("a", "b"):
                        details[f + "_" + k] = sum(r[f] == k for r in selected)
                details["Q_swaps"] = details["Q_a"] * details["Q_b"]
                out.append(details)
    return out


def report(folder, out):
    inputs, paths = roster(folder)
    selected = []
    for mode in [False, True]:
        possible = list(links(inputs, mode))
        counts = [sum(abs(d - u * FS) <= 900 for _, _, d in possible) for u in (-1, 0, 1)]
        print("global" if mode else "per file", "counts -1/0/+1:", counts)
        selected.append([(a, b, d) for a, b, d in possible if abs(d) <= 900])
    print("same links locally and globally?", selected[0] == selected[1])
    rows = []
    for matched in selected[0]:
        details = list(contrast(matched, paths))
        signs = {r["Q"] for r in details if r["variant"] in TRUE}
        for row in details:
            row["robust"] = next(iter(signs)) if len(signs) == 1 and row["variant"] in TRUE else "-"
        rows += details
    table(out, "may-audit.tsv", rows)
    summary = summarize(rows, REGIONS)
    table(out, "may-groups.tsv", summary)
    print("roles", Counter(r["roles"] for r in rows if r["variant"] == "native"))
    print(
        "valid crossover pairs of external marks",
        sum(r["Q_swaps"] for r in summary if r["roles"] == "00" and r["variant"] == "native"),
    )
    print("actual contrasts")
    for r in summary:
        if r["roles"] in ("all", "00") and r["variant"] == "native":
            print(r)


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
