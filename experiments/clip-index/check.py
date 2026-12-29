"""Audit two candidate crosswalks. Reuse the published T-1011 peak detector."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import runpy
import sys
import numpy as np


def bounds(k, n):
    lo, hi = max(0, k+n-1501), min(k, n)
    feasible = [i for i in range(n+1) if i <= k and n-i <= 1501-k]
    assert (min(feasible), max(feasible)) == (lo, hi)
    return f"{lo}..{hi}"


def support(channels, row, tol):
    target = np.r_[0., np.cumsum(row["ici"])] + .5
    # Match the earliest unused peak in tolerance.
    complete = False
    exact = False
    for peaks in channels:
        matched = False
        j = 0
        for t in target:
            while j < len(peaks) and peaks[j] < t-tol:
                j += 1
            if j == len(peaks) or peaks[j] > t+tol:
                break
            j += 1
        else:
            complete = matched = True
            exact |= np.count_nonzero((peaks >= target[0]-tol) &
                                      (peaks <= target[-1]+tol)) == len(target)
        # Independent check traverses the train backwards.
        end = np.searchsorted(peaks, target+tol, side="right")-1
        for k in range(len(end)-2, -1, -1):
            end[k] = min(end[k], end[k+1]-1)
        reverse = end[0] >= 0 and (peaks[end] >= target-tol).all()
        assert reverse == matched
    return complete, bool(exact)


def run(d, repo):
    here = repo / "experiments/s07-join-audit"
    lib = runpy.run_path(str(here / "common.py"))
    table = d / "DominicaCodas.csv"
    if lib["sha256"](table) != lib["DC_SHA"]:
        raise ValueError("catalogue checksum")
    h = hashlib.sha256()
    for i in range(1, 1502):
        h.update(bytes.fromhex(lib["sha256"](d/f"{i}.wav")))
    if h.hexdigest() != lib["S07_DIGEST"]:
        raise ValueError("audio checksum")
    print("S01 S07 digests", lib["DC_SHA"], h.hexdigest())
    dc = lib["load_dc"](table)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        meta = dict(enumerate(csv.DictReader(stream), 2))
    line = defaultdict(list)
    for i, r in dc.items():
        if r["num"].isdigit():
            line[int(r["num"])].append(i)
    literal = {i: v[0] for i, v in line.items() if len(v) == 1 and 1 <= i <= 1501}
    prior = lib["load_map"]()
    assert len(prior) == 1403
    print("literal candidates, order candidates, shared files, identical line",
          len(literal), len(prior), len(literal.keys() & prior.keys()),
          sum(literal.get(i) == j for i, j in prior.items()))
    pools = lib["decoy_pool"](dc)
    audit = []
    masks = Counter()
    for clip in range(1, 1502):
        path = d/f"{clip}.wav"
        rate, length, times, _, live = lib["clip_detections"](str(path))
        channels = [t for t, keep in zip(times, live) if keep]
        fmt = f"{rate}x{len(times)}"
        stereo = len(times) == 2
        flagged = rate == 48000 or (rate == 44100 and stereo)
        masks.update({"flagged": int(flagged), "stereo": int(stereo),
                      "flagged-stereo": int(flagged and stereo)})
        for name, lookup in [("literal", literal), ("order", prior)]:
            idx = lookup.get(clip)
            row = dc.get(idx)
            out = dict(clip=clip, crosswalk=name, line=idx, fmt=fmt, flagged=int(flagged),
                       date=row["date"] if row else "-", unit=row["unit"] if row else "-",
                       kind=meta[idx]["CodaType"] if row else "-")
            eligible = row is not None and row["ok"]
            other = None
            if eligible:
                other = min((j for j in pools[row["n"]] if j != idx),
                            key=lambda j: (abs(dc[j]["dur"]-row["dur"]), j), default=None)
            out["other"] = other
            duration = eligible and abs(length-1-row["dur"])*rate <= 1+1e-7
            out["duration"] = int(duration)
            for ms in (2, 5, 10):
                status, a, b, exact = "unmapped", False, False, False
                if row:
                    status = "malformed"
                if eligible:
                    a, exact = support(channels, row, ms/1000)
                    if other:
                        b, _ = support(channels, dc[other], ms/1000)
                    status = ("length" if not duration else "ambiguous" if not other or a == b
                              else "supported" if a else "decoy")
                out[f"status{ms}"] = status
                out[f"hit{ms}"] = int(a)
                out[f"decoy{ms}"] = int(b)
                out[f"exact{ms}"] = int(exact)
            audit.append(out)
    for k, v in masks.items():
        print(k, v, "possible in 1383 and 754", bounds(v, 1383), bounds(v, 754))
    with (d / "pair-audit.csv").open("w", newline="", encoding="utf8") as file:
        w = csv.DictWriter(file, fieldnames=audit[0].keys())
        w.writeheader()
        w.writerows(audit)
    print("map ms stratum n supported length decoy ambiguous unmapped malformed "
          "full-target full-control exact-target supported-in-1383 supported-in-754")
    for name in ("literal", "order"):
        rows = [r for r in audit if r["crosswalk"] == name]
        for ms in (5, 2, 10):
            parts = {"all": rows}
            for key in ("fmt", "flagged", "unit", "kind", "date"):
                for value in sorted({r[key] for r in rows}):
                    parts[f"{key}={value}"] = [r for r in rows if r[key] == value]
            for key, subset in parts.items():
                counts = Counter(r[f"status{ms}"] for r in subset)
                order = ("supported", "length", "decoy", "ambiguous", "unmapped", "malformed")
                assert sum(counts[k] for k in order) == len(subset)
                print(name, ms, key, len(subset), *(counts[k] for k in order),
                      *(sum(r[f"{k}{ms}"] for r in subset) for k in ("hit", "decoy", "exact")),
                      bounds(counts["supported"], 1383), bounds(counts["supported"], 754))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
