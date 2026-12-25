"""One whale at a time: do its own quick and slow kinds of call come in separate bouts, and is that its diving? See plan-3.md.

Usage: python3 -I experiments/two-forms-apart/one_whale.py retag.csv DominicaCodas.csv S06_DIR --counts | --planted | --score
Needs NumPy and SciPy.
"""
import csv
import hashlib
import itertools
import math
import pathlib
import re
import statistics as st
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.io import loadmat

SHA = ("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
LIST = pathlib.Path(__file__).parent.parent / "memory-or-dive" / "S06.sha256"
OFF = {"106a": 30625}                  # this tag had probably come off by then, T-298
SILENCE, SHUFFLES, WORLDS = 300, 10000, 400


def rows(path, sha):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("unexpected input file")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def paces(path):
    """Median log mean gap of each type of the authors, from the S01 table, types with 30 calls or more."""
    v = defaultdict(list)
    for r in rows(path, SHA[1]):
        if "NOISE" not in r["CodaType"] and int(r["nClicks"]) >= 3 and float(r["Duration"]) > 0:
            v[r["CodaType"]].append(math.log(float(r["Duration"]) / (int(r["nClicks"]) - 1)))
    return {k: st.median(x) for k, x in v.items() if len(x) >= 30}


def calls(path, pace):
    """The wearer's own calls. A call credited to the wearers of two tags of one day is left out on both."""
    out = []
    for r in rows(path, SHA[0]):
        tag, t, n = r["Tag"][2:].lstrip("0"), float(r["TsTo"]), int(float(r["nClicks"]))
        if r["Focal"] == "1.0" and n >= 3 and t < OFF.get(tag, math.inf):
            out.append(dict(tag=tag, day=r["Tag"][:-1], t=t, kind=r["guy_coda_type"], g=[float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))]))
    twice = set()
    for a, b in itertools.combinations(sorted({(c["day"], c["tag"]) for c in out}), 2):
        if a[0] != b[0]:
            continue
        hit = [(i, j, out[j]["t"] - out[i]["t"]) for i, x in enumerate(out) if x["tag"] == a[1] for j, y in enumerate(out)
               if y["tag"] == b[1] and len(x["g"]) == len(y["g"]) and max(abs(p - q) for p, q in zip(x["g"], y["g"])) < .003]
        if hit:
            best = max((h[2] for h in hit), key=lambda o: sum(abs(h[2] - o) < 3 for h in hit))
            same = [h for h in hit if abs(h[2] - best) < 3]
            if len(same) >= 3:
                twice |= {i for h in same for i in h[:2]}
    out = [c for i, c in enumerate(out) if i not in twice and c["kind"] in pace]
    return sorted(out, key=lambda c: (c["tag"], c["t"])), len(twice)


def dives(folder):
    want = dict(reversed(line.split()) for line in LIST.read_text().splitlines() if line.strip())
    want = {pathlib.PurePosixPath(k.lstrip("*")).name: v for k, v in want.items()}
    d = {}
    for name, sha in want.items():
        f = pathlib.Path(folder) / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            sys.exit("unexpected depth file " + name)
        m = loadmat(f, variable_names=["p", "pitch", "fs"])
        d[re.search(r"_(\d+[a-z])", name)[1].lstrip("0")] = np.ravel(m["p"]).astype(float), np.ravel(m["pitch"]).astype(float), float(np.squeeze(m["fs"]))
    return d


def phase(d, t):
    """As in T-2265: the ten seconds before the first click only."""
    z, tilt, fs = d
    j, w = int(t * fs), int(10 * fs)
    if j < w or j >= len(z) or not np.isfinite(z[[j - w, j]]).all():
        return None
    v, a = (z[j] - z[j - w]) / 10, np.degrees(np.nanmedian(tilt[j - w:j + 1]))
    return "down" if v > .5 and a < -45 else "up" if v < -.5 and a > 45 else "shallow" if z[j] < 30 else "deep"


def bouts(table, d):
    """Runs of the wearer's calls in one phase with no silence over five minutes. Three calls or more."""
    out, last = defaultdict(list), None
    for c in table:
        p = phase(d[c["tag"]], c["t"]) if c["tag"] in d else None
        if p is None:
            last = None
            continue
        if last is None or last["tag"] != c["tag"] or last["p"] != p or c["t"] - last["t"] > SILENCE:
            out[c["tag"]].append((p, []))
        out[c["tag"]][-1][1].append(c)
        last = dict(c, p=p)
    out = {k: [b for b in v if len(b[1]) >= 3] for k, v in out.items()}
    return {k: v for k, v in out.items() if len(v) >= 2}


def sums(codes, size, phases, level, same):
    """For rows of calls, each a deal of one tag: mean difference in pace inside bouts and between bouts. None if there is no pair."""
    n, b, k = len(codes), len(size), len(level)
    use = [i for i in range(b) if not same or phases.count(phases[i]) > 1]
    pairs = [(i, j) for i, j in itertools.combinations(range(b), 2) if not same or phases[i] == phases[j]]
    if not pairs:
        return None
    where = np.repeat(np.arange(b), size)
    c = np.bincount((np.arange(n)[:, None] * b * k + where * k + codes).ravel(), minlength=n * b * k).reshape(n, b, k).astype(float)
    d = c @ np.abs(level[:, None] - level) @ c.transpose(0, 2, 1)     # summed differences between every two bouts
    s = np.array(size, float)
    inside = np.mean([d[:, i, i] / (s[i] * (s[i] - 1)) for i in use], 0)
    return inside, np.mean([d[:, i, j] / (s[i] * s[j]) for i, j in pairs], 0)


def deal(codes, size, phases, rng, n, same):
    """The calls of a tag are dealt anew to its bouts, with same only among bouts of one phase."""
    out, phase_of = np.tile(codes, (n, 1)), np.repeat(phases, size)
    for q in sorted(set(phases)) if same else [None]:
        at = np.flatnonzero(phase_of == q) if same else np.arange(len(codes))
        out[:, at] = rng.permuted(out[:, at], axis=1)
    return out


def test(tags, level, rng, n, same):
    """C = 1 - inside / between, tags summed, and its chance level. tags: list of (codes, sizes, phases)."""
    real = [sums(c[None], s, p, level, same) for c, s, p in tags]
    use = [i for i, r in enumerate(real) if r]
    value = 1 - sum(real[i][0][0] for i in use) / sum(real[i][1][0] for i in use)
    if not n:
        return value, None, len(use)
    null = [sums(deal(*tags[i], rng, n, same), *tags[i][1:], level, same) for i in use]
    null = 1 - sum(x[0] for x in null) / sum(x[1] for x in null)
    return value, (1 + (null >= value - 1e-12).sum()) / (n + 1), len(use)


def main():
    pace = paces(sys.argv[2])
    table, twice = calls(sys.argv[1], pace)
    b, mode = bouts(table, dives(sys.argv[3])), sys.argv[4]
    tags = sorted(b)
    phases = [[p for p, _ in b[t]] for t in tags]
    if mode == "--counts":
        print(f"{len(table)} own calls of {len({c['tag'] for c in table})} tags, {twice} left out as credited twice")
        print(f"{sum(len(c) for t in tags for _, c in b[t])} calls in {sum(map(len, phases))} bouts on {len(tags)} tags of {len({c['day'] for t in tags for _, x in b[t] for c in x})} days")
        for t, p in zip(tags, phases):
            print(f"  {t}: " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(p).items())))
        print(f"tags with bouts both down and shallow: {sum('down' in p and 'shallow' in p for p in phases)}; with two bouts of one phase: {sum(max(Counter(p).values()) > 1 for p in phases)}")
        return
    kinds = sorted(pace)
    level, sizes = np.array([pace[k] for k in kinds]), [[len(x) for _, x in b[t]] for t in tags]
    data = [(np.array([kinds.index(c["kind"]) for _, x in b[t] for c in x]), s, p) for t, s, p in zip(tags, sizes, phases)]
    if mode == "--planted":
        grid = np.linspace(-4, 4, 41)
        for by_phase, by_bout in ((0, 0), (1, 0), (0, .5), (1, .5), (0, 1)):
            rng, r = np.random.default_rng(int(20261228 + 100 * by_phase + 10 * by_bout)), []
            for _ in range(WORLDS):        # made-up paces: a push of the phase, a push of the bout, the rest by call
                push = {q: rng.normal() * by_phase for q in ("down", "up", "shallow", "deep")}
                w = []
                for s, p in zip(sizes, phases):
                    x = np.concatenate([push[q] + by_bout * rng.normal() + rng.normal(size=k) for k, q in zip(s, p)])
                    w.append((np.abs(x[:, None] - grid).argmin(1), s, p))
                r.append(test(w, grid, rng, 200, False)[:2] + test(w, grid, rng, 200, True)[:2])
            r = np.array(r)
            print(f"push by phase {by_phase}, by bout {by_bout}: all {np.median(r[:, 0]):+.2f}, found {np.mean(r[:, 1] < .05):.2f}; within a phase {np.median(r[:, 2]):+.2f}, found {np.mean(r[:, 3] < .05):.2f}; within less than half of all {np.mean(r[:, 2] < r[:, 0] / 2):.2f}", flush=True)
        return
    rng = np.random.default_rng(20261228)
    a, p, n = test(data, level, rng, SHUFFLES, False)
    s, q, m = test(data, level, rng, SHUFFLES, True)
    print(f"1. all bouts of a tag: {a:+.3f}, p {p:.4f}, {n} tags")
    print(f"2. only bouts of one phase: {s:+.3f}, p {q:.4f}, {m} tags")
    mean = [[(k, np.mean([pace[c["kind"]] for c in x])) for k, x in b[t]] for t in tags]
    diff = {t: np.mean([x for k, x in v if k == "shallow"]) - np.mean([x for k, x in v if k == "down"]) for t, v in zip(tags, mean) if {"down", "shallow"} <= {k for k, _ in v}}
    print(f"3. kinds quicker on the way down than near the surface on {sum(x > 0 for x in diff.values())} of {len(diff)} tags: " + ", ".join(f"{t} {math.exp(x):.2f} times" for t, x in diff.items()))
    for q in ("down", "deep", "up", "shallow"):
        x = [y for v in mean for k, y in v if k == q]
        print(f"   {q}: {len(x)} bouts, middle pace of the kinds {1000 * math.exp(st.median(x)):.0f} ms")
    for i, t in enumerate(tags):
        rest = data[:i] + data[i + 1:]
        print(f"   without {t}: all {test(rest, level, rng, 0, False)[0]:+.3f}, one phase {test(rest, level, rng, 0, True)[0]:+.3f}")


if __name__ == "__main__":
    main()
