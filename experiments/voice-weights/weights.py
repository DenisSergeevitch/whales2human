"""Compare T-3086's voice and direction steps on one scale, in percentage points."""
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
EDGES = [.6, 1.5, 2.5, 4., 6., 10.]


def inputs():
    tables = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = line.split()
        data = (HERE.parent / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("digest differs for " + path)
        tables[Path(path).stem] = list(csv.DictReader(data.decode().splitlines()))
    return tables


def calibration(data):
    looks = defaultdict(list)
    for r in data["looks"] + data["whole-looks"]:
        looks[r.get("deployment", "amsam_a_01")].append(r["eye"] == "not")
    keep = {d for d, v in looks.items() if sum(v) * 3 <= len(v)}
    groups = defaultdict(lambda: np.zeros((5, 3)))
    for r in data["alone"]:
        if r["deployment"] not in keep:
            continue
        items = groups[r["deployment"]]
        for j, (l, h) in enumerate(zip(EDGES, EDGES[1:])):
            n, a, b = [float(r[f"{k}_{l:g}_{h:g}"]) for k in ("pairs", "alike", "halves")]
            if n > 0:
                items[j] += [a / n, b / n, 1]
    print("deployments looked at / voted / used", len(looks), len(keep), len(groups))
    return groups


def means(counts):
    a, b, n = counts.T
    if not (np.all(n > 0) and np.all(b > 0)):
        return None
    return a / b


def components(encounters):
    """Connected by a shared date or field encounter, including empty streams."""
    groups = []
    for r in encounters:
        nodes = {r["field_encounter"], r["encounter"][:10]}
        links = [g for g in groups if nodes & g]
        groups = [g for g in groups if g not in links] + [nodes.union(*links)]
    return sorted((g for g in groups), key=lambda g: sorted(g))


def decode(rows):
    def read(side):
        v = np.array([[ALPHABET.index(c) for c in r[side]] for r in rows]) * .05
        v -= v.mean(axis=1, keepdims=True)
        return v / np.sqrt((v * v).sum(axis=1, keepdims=True) + 1e-9)

    odd, even = read("odd"), read("even")
    at = {(r["encounter"], r["start"]): i for i, r in enumerate(rows)}
    assert len(at) == len(rows) == 1089
    return at, odd, even, np.maximum((odd * even).sum(axis=1), 0)


def pairs(chosen, voices):
    at, odd, even, clear = voices
    by = defaultdict(list)
    for r in chosen:
        by[r["encounter"]].append(r)
        assert (r["encounter"], r["start"]) not in at or not (
            set(r["flags"].split()) & {"turning", "endfire"})
    counts = [Counter() for _ in range(3)]
    selected = []
    used = set()
    for stream, records in by.items():
        records.sort(key=lambda r: float(r["start"]))
        for (i, a), (j, b) in combinations(enumerate(records), 2):
            gap = float(b["start"]) - float(a["end"])
            if 60 <= gap < 300:
                band = 2
            elif j == i + 1 and .6 <= gap < 10:
                band = int(gap >= 2.5)
            else:
                continue
            u, v = at.get((stream, a["start"])), at.get((stream, b["start"]))
            delay = abs(float(b["delay_ms"]) - float(a["delay_ms"]))
            if u is None or v is None:
                counts[band]["missing"] += 1
            elif .3 < delay < 1:
                counts[band]["ambiguous"] += 1
            else:
                counts[band]["close" if delay <= .3 else "far"] += 1
                w = np.sqrt(clear[u] * clear[v])
                likeness = (odd[u] @ even[v] + even[u] @ odd[v]) / 2
                k = int(np.searchsorted(EDGES, gap, side="right")) - 1 if band != 2 else -1
                selected.append((stream[:10], band, delay <= .3, w, likeness, k))
                if band < 2:
                    used.update([u, v])
    print("selected calls", len(chosen), "distinct anchors or successors", len(used))
    for title, count in zip(["short", "long", "minutes"], counts):
        print(title, "missing ambiguous close far", *(count[c] for c in
                ("missing", "ambiguous", "close", "far")))
    return np.array(selected, dtype=[("day", "U10"), ("band", "i4"), ("z", "?"),
                                    ("w", "f8"), ("L", "f8"), ("bin", "i4")])


def compare(p, upper, detail=False):
    later = p[p["band"] == 2]
    if later["w"].sum() <= 0 or upper is None:
        return None
    o = later["L"].sum() / later["w"].sum()
    if np.min(upper) <= o:
        return None
    if detail:
        print(f"minute mark {o:.8f}")
    out = []
    for band in (0, 1):
        g = p[p["band"] == band]
        w, z, y, k = g["w"], g["z"], g["L"], upper[g["bin"]]
        if not len(g) or w.sum() <= 0:
            return None
        h = (k.mean() - o) * w.sum()
        direction = z.mean()
        visibility = w[z].sum() / w.sum()
        predicted = (w[z] * (k[z] - o)).sum() / h
        ceiling = (w * (k - o)).sum() / h
        voice = (y - w * o).sum() / h
        close = (y[z] - w[z] * k[z]).sum() / h
        far = (y[~z] - w[~z] * o).sum() / h
        zero = y[w == 0].sum() / h
        assert abs(voice - predicted - close - far) < 1e-10
        assert predicted <= ceiling + 1e-10
        if detail:
            print(["short", "long"][band], "zero-clarity pairs", sum(w == 0),
                  f"sum w {w.sum():.6f} sum L {y.sum():.6f} mean K {k.mean():.6f} H {h:.6f}")
        out.append([direction, visibility, predicted, voice, ceiling, visibility - direction,
                    predicted - visibility, close, far, zero, voice - predicted, voice - direction])
    return np.array(out) * 100


def show(title, subset, upper):
    result = compare(subset, upper)
    if result is None:
        print(title, "unsupported")
        return
    v = result[1] - result[0]
    print(title, *np.bincount(subset["band"], minlength=3),
          *(f"{v[j]:+.4f}" for j in (0, 2, 3, 10)),
          f"{result[1, 3] - result[1, 4]:+.4f}")


def main():
    data = inputs()
    groups = calibration(data)
    counts = sum(groups.values())
    upper = means(counts)
    print("solo runs by bin", *counts[:, 2].astype(int))
    print("upper marks", *(f"{x:.8f}" for x in upper))
    voices = decode(data["known-voices"])
    rows = [r for r in data["hawaii-codas"] if "double" not in r["flags"].split()]
    likely = [r for r in rows if float(r["likely"] or 0) >= .5]
    db = np.percentile([float(r["sharp_db"]) for r in likely], 10)
    sd = np.percentile([float(r["delay_sd_ms"]) for r in likely], 90)
    print(f"clear thresholds {db:.6f} {sd:.6f}")
    clear = [r for r in rows if float(r["sharp_db"] or 0) >= db and float(r["delay_sd_ms"]) <= sd]
    for label, chosen in [("likely", likely), ("clear", clear)]:
        print("\n" + label)
        p = pairs(chosen, voices)
        all_pairs = compare(p, upper, True)
        if all_pairs is None:
            raise ValueError("missing scale")
        if label == "likely":
            assert [(sum(p["z"][p["band"] == i]), sum(p["band"] == i))
                    for i in range(3)] == [(25, 62), (182, 224), (273, 3751)]
            assert [round(v) for v in (all_pairs[1] - all_pairs[0])[[0, 3]]] == [41, 60]
        print("percent or points | short long step")
        labels = ("direction D", "clarity weighted", "predicted P", "voice V", "ceiling",
                  "clarity term", "bin term", "close residual", "far residual", "zero subset",
                  "V-P", "V-D")
        for key, (s, t) in zip(labels, all_pairs.T):
            print(f"{key:18s} {s:10.5f} {t:10.5f} {t-s:+10.5f}")

        print("deletion | retained_short long minutes D_step P_step V_step (V-P)_step V_minus_ceiling_long")
        days = set(p["day"])
        for group in components(data["hawaii-codas-encounters"]):
            if days & group:
                title = "+".join(sorted(group))
                show(title, p[~np.isin(p["day"], list(group))], upper)
        show("all_July", p[~np.char.startswith(p["day"], "2017-07")], upper)
        for d in sorted(groups):
            show(d, p, means(counts - groups[d]))


if __name__ == "__main__":
    main()
