"""Exploratory T-3600 receiver calibration. Run from the repository root."""
import runpy
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import signal
from scipy.special import ndtr

ROOT = Path("experiments")
SOURCE = ROOT / "audible-listeners"
FILES = {
    9: "5da9a0d5-a8ec-484d-bfab-72299a90546a",
    13: "85c4d5f5-11a3-4813-8e75-cfec545f4ebe",
    17: "483c4cd6-48d4-490d-bf7f-63428e2bd9a1",
}
MINUTES = tuple(FILES)
TARGETS = (4, 5)


def checked(path, digest):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"changed input: {path.name}")
    return path


def lines(path, digest):
    return checked(path, digest).read_text().splitlines()


# Use the original detector, filters and witness selection without editing them.
audit = runpy.run_path(str(checked(
    SOURCE / "audit.py", "42a58eac92f2bb952ace35f4c7ed9090ba37d24fbc7e5092e1c2a9ebc6669f96"
)))


def controls():
    insertions = lines(ROOT / "interval-loss/result.txt",
                       "3f230b55fe5160774469c6eb7f7b7245b7256142e40792c19d685101b2ed034b")
    rates = {}
    for arm, any_path in product(("I", "IR"), (False, True)):
        name = arm + ("-any" if any_path else "-true")
        rates[name] = {}
        for k in TARGETS:
            rows = [r.split() for r in insertions
                    if r.startswith((f"{k} 80 {arm} 1 A ", f"{k} 80 {arm} 5 A "))]
            assert [int(r[5]) for r in rows] == [58, 58]
            hits = sum(int(r[9]) + any_path * int(r[10]) for r in rows)
            print("control", name, k, hits, 116)
            rates[name][k] = hits / 116
    published = {}
    for line in lines(SOURCE / "result.txt",
                      "6d130b8711083a51ec049b8c7f9ffdf49d8d0a836d9ad2f10fb71194a358432f"):
        r = line.split()
        if line.startswith("support "):
            k, radius = map(int, r[1:3])
        if line.startswith("sequence ") and r[1].isdigit() and radius == 17:
            published[k, int(r[1])] = (int(r[2]), float(r[3]), float(r[5]), float(r[6]))
    history = {}
    for k in TARGETS:
        early = [published[k, m] for m in (1, 5)]
        history[k] = (1 + sum(round(n*y) for n, y, *_ in early)) / (2 + sum(r[0] for r in early))
        print("history", k, f"{history[k]:.7f}")
    return rates, history, published


def enumerate_triples(ref):
    ticks = ref.tolist()
    for j, middle in enumerate(ticks):
        first = ticks[bisect_left(ticks, max(59520, middle-33600)):bisect_right(ticks, middle-4800)]
        last = ticks[bisect_left(ticks, middle+4800):bisect_right(ticks, middle+33600)]
        for a, b in product(first, last):
            yield a, middle, b


def counts(triples, peaks):
    # Independent of the detector's witness and target searches.
    seq = peaks.tolist()
    slices = {u: seq[bisect_left(seq, u-1632):bisect_right(seq, u+1632)]
              for t in triples for u in t}
    result = {}
    for a, b, c in triples:
        result[a, b, c] = sum(
            max(x-a, y-b, z-c) - min(x-a, y-b, z-c) <= 57
            for x, y, z in product(slices[a], slices[b], slices[c]))
    return result


def thin(triples):
    out = []
    for t in sorted(triples, key=lambda x: (x[2], x[0], x[1])):
        if not out or t[0] > out[-1][2] + 4800:
            out.append(t)
    return out


def minute(m, path, log):
    data = audit["read"](path)
    tracks = {k: audit["channel"](data[:, k-1]) for k in (3, 4, 5)}
    ref, levels = tracks[3]
    triples = list(enumerate_triples(ref))
    matches = {k: counts(triples, tracks[k][0]) for k in TARGETS}
    cells = Counter((matches[4][t] == 1, matches[5][t] == 1) for t in triples)
    base = thin(triples)
    valid = [t for t in base if all(np.isfinite(levels[u][0]) and not levels[u][1] for u in t)]
    print("file eligible neither only4 only5 both thin valid")
    print(m, len(triples), *(cells[i] for i in ((0, 0), (1, 0), (0, 1), (1, 1))),
          len(base), len(valid))
    hits = {}
    for k in TARGETS:
        chosen = audit["queries"](m, k, tracks[3], tracks[9-k])
        witnessed = [tuple(t) for t, _, _ in chosen]
        assert witnessed == thin(t for t in triples if matches[9-k][t] == 1)
        n = len(chosen)
        if not 0 < n <= len(valid):
            raise ValueError("insufficient coverage")
        reference = [valid[(2*i+1)*len(valid)//(2*n)] for i in range(n)]
        stream = signal.resample_poly(data[:, k-1].astype(float)/32768, 1, 3)
        noise = audit["filter_band"](stream, 2800, 5700)
        hits[k] = {t for t in witnessed if matches[k][t] == 1}
        shifted = counts(witnessed + reference, np.sort((tracks[k][0]+48000) % 5760000))
        for panel, times in (("W", witnessed), ("L", witnessed), ("R", reference)):
            pulse = np.array([v for _, _, v in chosen] if panel == "W" else
                             [[levels[u][0] for u in t] for t in times])
            nl = np.array([audit["noise"](noise, t[0]) for t in times])
            p = ndtr((pulse - nl[:, None] - 4)/6).prod(axis=1)
            actual = np.array([matches[k][t] for t in times])
            assert all(audit["recover"](np.array(t), tracks[k], 17)[1] == count
                       for t, count in zip(times, actual))
            shift = sum(shifted[t] == 1 for t in times)
            print("outcome panel file hidden n unique none multiple shift", panel, m, k,
                  n, sum(actual == 1), sum(actual == 0), sum(actual > 1), shift)
            log[panel, k][m] = (p, (actual == 1).astype(float), shift)
    print("common hits", m, len(hits[4] & hits[5]))
    for k in TARGETS:
        if hits[k]:
            print("first hit at 96 kHz", m, k, *min(hits[k]))


def fmt(values):
    return " ".join(f"{v:.7f}" for v in values)


def report(log):
    rates, history, published = controls()
    passed = True
    print("panel hidden arm minute observed p(raw own pool swap) Brier(raw own pool swap history)")
    for (panel, k), records in sorted(log.items()):
        for arm, calibration in rates.items():
            mult = np.array([1., calibration[k], np.mean(list(calibration.values())), calibration[9-k]])
            scores = []
            for m in MINUTES:
                p, y, _ = records[m]
                pred = p[:, None] * mult
                errors = ((pred-y[:, None])**2).mean(axis=0)
                check = y.mean() - 2*mult*(y @ p)/len(y) + mult**2*(p @ p)/len(y)
                np.testing.assert_allclose(errors, check, rtol=0, atol=1e-12)
                if panel == "W":
                    np.testing.assert_allclose([len(y), y.mean(), p.mean(), errors[0]],
                                               published[k, m], rtol=0, atol=0.000005)
                row = np.r_[y.mean(), pred.mean(axis=0), errors, ((y-history[k])**2).mean()]
                scores.append(row)
                print(panel, k, arm, m, fmt(row))
            vals = np.array(scores)
            print(panel, k, arm, "mean", fmt(vals.mean(axis=0)))
            gains = vals[:, [7, 8]] - vals[:, 6:7]
            drop = (gains.sum(axis=0) - gains)/2
            print(panel, k, arm, "gain vs pool,swap (mean,omit-min,omit-max)",
                  fmt(np.r_[gains.mean(0), drop.min(0), drop.max(0)]))
            if arm == "I-true" and panel in ("W", "R"):
                passed &= (min(gains.mean(0)) >= .001 and drop.min() > 0
                           and sum(y.sum()-shift for _, y, shift in records.values()) > 0)
    print("published replay, peak counts and Brier identities agree")
    print("receiver label gain:", "pass" if passed else "fail")


def run(folder):
    manifest = lines(ROOT / "vertical.sha256",
                     "a787d2cb39071b5a55dc0c79afe3e72a360d868d4a00fdf89e8cfc7921bef375")
    log = defaultdict(dict)
    for m in MINUTES:
        digest, name = manifest[m-1].split()
        if folder == "--download":
            url = ("https://elsevier.digitalcommonsdata.com/public-files/datasets/"
                   f"msvscjgtfp/files/{FILES[m]}/file_downloaded")
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / name
                subprocess.run(["curl", "-q", "-fsSL", "--proto", "=https",
                                "--retry", "2", "-o", str(path), url], check=True)
                minute(m, checked(path, digest), log)
        else:
            minute(m, checked(Path(folder) / name, digest), log)
    report(log)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    run(sys.argv[1])
