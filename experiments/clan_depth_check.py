"""Independently recount T-358 from the verified files and compare both --details logs."""
import csv
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import fmean, pstdev
from sys import argv
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat

# End of the usable interval in seconds, after buffering. The last file has no cut.
ENDS = dict(zip("106a 114b 119b 061b 078a 085a 090b 103a".split(),
                [30625, 23360, 31590, 26800, 35570, 34230, 32455, None]))
UNITS = "ADFJNRTUVKP"


def reference(root):
    """Read FULL directly from workbook XML. Weight individual openings before summing."""
    ref = defaultdict(list)
    with ZipFile(root / "vachon.xlsx") as archive:
        strings = ["".join(i.itertext()) for i in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        for _, row in ET.iterparse(archive.open("xl/worksheets/sheet2.xml")):
            if not row.tag.endswith("}row"):
                continue
            v = {c.get("r").rstrip("0123456789"): c.findtext("{*}v") for c in row}
            row.clear()
            if not v.get("G") or not 2005 <= int(v["G"]) <= 2012 or not v.get("C"):
                continue
            u = strings[int(v["C"])]
            if u in set(UNITS) and int(v["M"]) >= 5:
                gaps = [float(v[key]) for key in "OPQR"]
                if min(gaps) > 0:
                    ref[u].append(gaps)
    sizes = [len(ref[u]) for u in UNITS]
    assert sum(sizes) == 4057 and min(sizes) > 0
    ms = np.array([g for u in UNITS for g in ref[u]]) * 1000
    weights = np.repeat([1 / len(ref[u]) / (2 if u in "KP" else 9) for u in UNITS], sizes)
    cut = sum(sizes[:-2])

    def contrast(gaps):
        w = weights * np.exp(-.5 * np.sum(((ms - np.array(gaps) / 1e6) / 25)**2, axis=1))
        return np.log(.001 + w[:cut].sum()) - np.log(.001 + w[cut:].sum())

    return contrast


def read(path, field):
    def ns(value):
        return round(Decimal(value or "0") * 10**9)

    out = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in {t[:3] for t in ENDS}:
                continue
            raw = [ns(r.get("ICI" + str(j))) for j in range(1, int(float(r["nClicks"])))]
            end = next((j for j, g in enumerate(raw) if g <= 0), len(raw))
            out[tag][row] = (float(r[field]) == 1, ns(r["TsTo"]), raw[:end])
    return out


def disputed(probe):
    bad = set()
    for t, left in probe.items():
        for u, right in probe.items():
            if u == t or u[:3] != t[:3]:
                continue
            for i, (own, _, gs) in left.items():
                if own and len(gs) >= 3:
                    for other, _, hs in right.values():
                        if other and len(hs) == len(gs) and all(abs(a-b) <= 2_000_000 for a, b in zip(gs, hs)):
                            bad.add(i)
    assert len(bad) == 90
    return bad


def sample(root, tag, marks, labels, bad, contrast):
    pulses = np.array([(i, a) for i, (_, t, g) in marks.items() for a in np.cumsum([t] + g)])
    path, = (root / "S06").glob("*_" + tag + "prh10.mat")
    depth = loadmat(path, variable_names=["p", "pitch"])
    stop = ENDS[tag] * 10 if ENDS[tag] else None
    p, q = [np.ravel(depth[name])[:stop] for name in ("p", "pitch")]
    options = []
    for i, (own, t, g) in marks.items():
        if own or len(g) < 4:
            continue
        first = g[:4]
        end = t + sum(first)
        agreeing = [b for b, r, h in labels.values() if abs(r-t) <= 1_000_000 and len(h) >= 4
                    and np.max(np.abs(np.subtract(h[:4], first))) <= 1_000_000]
        if agreeing != [False]:
            continue
        other = pulses[(pulses[:, 0] != i) & (pulses[:, 1] <= end), 1]
        if any((abs(other-a) <= 2_000_000).any() for a in np.cumsum([t] + first)):
            continue
        if any(j != i and len(h) >= 4 and abs(r-t) <= 10**9 and r+sum(h[:4]) <= end
               and max(abs(a-b) for a, b in zip(h, first)) <= 2_000_000 for j, (_, r, h) in marks.items()):
            continue
        k = end // 100_000_000
        if (204 <= k < len(p)-100 and np.isfinite(p[k-204:k+101]).all()
                and np.isfinite(q[k-59:k+1]).all()):
            options.append((end, i, k, t, first))

    last = -10**12
    for end, i, k, t, first in sorted(options):
        if end - last < 10**10:
            continue
        last = end
        prior = {row: own for row, (own, st, _) in marks.items() if 0 < t-st <= 30*10**9}
        if bad.intersection(prior):
            print("excluded", tag, i)
            continue

        def d(lag):
            return sorted(p[k-lag-4:k-lag+1])[2]

        def angle(lag):
            return np.rad2deg(fmean(q[k-lag-9:k-lag+1]))

        dz = [d(0)-d(j) for j in [20, 50, 100]]
        n = sum(prior.values())
        x = [d(0), *dz, *map(abs, dz), d(100)-d(200), angle(0), angle(0)-angle(50),
             n, len(prior)-n, sum(first)/1e9, pstdev(first)/fmean(first), contrast(first)]
        yield (tag, i), x, abs(d(-100)-d(0))


def verify(root, logs):
    contrast = reference(root)
    s01 = read(root / "S01/sperm-whale-dialogues.csv", "Whale")
    s19 = read(root / "S19A/sw103a.csv", "Focal")
    bad = disputed(s01)
    rows = []
    for t in ENDS:
        marks, flags = (s19[t], set()) if t == "103a" else (s01[t], bad)
        rows.extend(sample(root, t, marks, s19[t], flags, contrast))
    keys, x, y = zip(*rows)
    x, y = np.array(x), np.array(y)
    dates = np.array([t for t, i in keys])
    assert len(keys) == 461 and sum(dates == "103a") == 27

    # Solve via extra penalty rows and least squares instead of normal equations.
    forecasts = np.zeros((len(y), 2))
    for j in [0, 1]:
        design = x[:, :14+j]
        for t in ENDS:
            tr = (dates != "103a") & (dates != t)
            sd = np.std(design[tr], axis=0)
            z = (design - design[tr].mean(axis=0)) / np.where(sd > 1e-12, sd, 1)
            a = np.c_[np.ones(len(y)), z]
            penalty = np.eye(a.shape[1]) * np.sqrt(5)
            penalty[0, 0] = 0
            b = np.linalg.lstsq(np.vstack([a[tr], penalty]), np.r_[y[tr], np.zeros(len(penalty))],
                                rcond=None)[0]
            forecasts[dates == t, j] = np.clip(a[dates == t] @ b, 0, None)
    p = np.abs(y[:, None] - forecasts)
    errors = np.array([p[dates == t].mean(axis=0) for t in ENDS])
    print("development", errors[:-1].mean(axis=0), "transfer", errors[-1])
    evidence = {}
    for log in logs:
        raw = log.read_bytes()
        for line in raw.decode("utf-16" if raw.startswith(b"\xff\xfe") else "utf-8-sig").splitlines():
            if line.startswith("case "):
                f = line.split()
                key = (f[1], int(f[2]))
                assert key not in evidence, key
                evidence[key] = list(map(float, f[6:]))
    assert set(evidence) == set(keys), set(keys) ^ set(evidence)
    expected = np.column_stack([x[:, -1], y, x[:, 6], forecasts, p[:, 0]-p[:, 1]])
    actual = np.array([evidence[key] for key in keys])
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
    print("matched", len(keys), "max discrepancy", abs(actual-expected).max())


if __name__ == "__main__":
    if len(argv) != 4 or not __debug__:
        raise SystemExit("Run without -O, with input directory and both corrected --details logs.")
    verify(Path(argv[1]), [Path(s) for s in argv[2:]])
