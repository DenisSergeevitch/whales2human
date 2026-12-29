"""Blind endpoint pairing on WhAM stereo crops. Python standard library only."""
import csv
import hashlib
import itertools
import math
import statistics
import sys
import wave
from array import array
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FS = 120000


def digest(b):
    return hashlib.sha256(b).hexdigest()


def panel():
    peaks = ROOT / "masked-neighbors/detections.csv"
    manifest = ROOT / "coda-in-progress/inputs.tsv"
    if digest(peaks.read_bytes()) != "c45c01f69072d52ff8a223f591203f8123b7ff0d121f9dcf4b00e55be76c3ee5":
        raise ValueError(peaks)
    if digest(manifest.read_bytes()) != "c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0":
        raise ValueError(manifest)
    with peaks.open() as f:
        marks = {int(r["file"][:-4]): [round(float(x)*FS) for x in r["peaks_s"].split()]
                 for r in csv.DictReader(f) if r["source"] == "dswp"
                 and 1204 <= int(r["file"][:-4]) <= 1422 and r["file"] != "1390.wav"}
    with manifest.open() as f:
        files = {int(Path(r["path"]).stem): r for r in csv.DictReader(f, delimiter="\t")
                 if r["path"].startswith("S07/")}
    assert len(marks) == 218 and files.keys() == marks.keys()
    bands = {"near": [], "far": []}
    for i, j in itertools.combinations(sorted(marks), 2):
        votes = Counter(x-y for x in marks[i] for y in marks[j] if abs(x-y) < 60000)
        offsets = [k for k, n in votes.items() if n >= 4]
        if len(offsets) == 1:
            k, = offsets
            bands["near" if abs(k) < 18000 else "far"].append((i, j, k))
    assert [len(v) for v in bands.values()] == [19, 25]
    assert len({n for group in bands.values() for i, j, _ in group for n in (i, j)}) == 88
    selected = [(name, *p) for name, group in bands.items()
                for p in sorted(group, key=lambda a: digest(f"{a[0]}/{a[1]}".encode()))[:10]]
    return selected, {k: files[k] for k in sorted(n for _, i, j, _ in selected for n in (i, j))}


def unit(x):
    norm = math.hypot(*x)
    return [v/norm for v in x]


def corr(a, b, k):
    return sum(a[i]*b[i+k] for i in range(max(0, -k), min(len(a), len(a)-k)))


def lag(a, b):
    cc = [corr(a, b, k) for k in range(-5, 6)]
    m = cc.index(max(cc))
    if m in (0, 10) or cc[m] < .70:
        return None
    d = (cc[m+1]-cc[m-1]) / (2*(2*cc[m]-cc[m+1]-cc[m-1]))
    return (m-5+d)*1e6/FS


def mark(raw, t):
    cuts = [raw[2*(t-1440)+ch:2*(t+1440):2] for ch in (0, 1)]
    centered = []
    for c in cuts:
        mean = statistics.mean(c)
        centered.append([v-mean for v in c])
    amp = [abs(a)+abs(b) for a, b in zip(*centered)]
    search = range(1200, 1681)
    peak = max(search, key=amp.__getitem__)
    early = next((p for p in search if amp[p-1] < amp[p] >= amp[p+1]
                  and 2*amp[p] >= amp[peak]), None)
    if early is None:
        return "peak"
    result = []
    for p in (peak, early):
        channels = []
        for x, c in zip(cuts, centered):
            if max(map(abs, x[p-60:p+60])) >= .999*32768:
                return "clip"
            part = c[p-60:p+60]
            top = max(map(abs, part))
            if top == 0 or top < 10*statistics.median(map(abs, c)):
                return "weak"
            channels.append(unit([v*(1-math.cos(2*math.pi*i/119)) for i, v in enumerate(part)]))
        if lag(*channels) is None:
            return "lag"
        result.append(channels)
    return result


def read_clip(path, manifest):
    if path.stat().st_size != int(manifest["bytes"]) or digest(path.read_bytes()) != manifest["sha256"]:
        raise ValueError(path.name)
    with wave.open(str(path), "rb") as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
        n = f.getnframes()
        data = f.readframes(n)
    raw = array("h", data)
    if sys.byteorder != "little":
        raw.byteswap()
    return data, [mark(raw, t) for t in (60000, n-60000)]


def same(a, b, shift):
    lo = max(0, shift)
    hi = min(len(a)//4, len(b)//4+shift)
    return hi > lo and a[4*lo:4*hi] == b[4*(lo-shift):4*(hi-shift)]


def plants(edges):
    # Edges are i-start, i-end, j-start, j-end. Use the latter two as inner pulses.
    for delay in (0, 2):
        for kind, source in (("full", edges[:2]), ("partial", edges[2:])):
            direct = [[(x, x) for x, _ in mark] for mark in edges[:2]]
            reflected = []
            for mark in source:
                pulses = []
                for x, _ in mark:
                    y = [-v for v in x]
                    pulses.append((y, unit(([0.]*delay+y)[:120])))
                reflected.append(pulses)
            yield f"{kind}{delay}", direct + reflected


def classify(edges):
    delta, links = [], []
    for pick in zip(*edges):
        delays = [lag(*x) for x in pick]
        if None in delays:
            return "unreadable"
        delta.append([delays[j]-delays[j+2] for j in (0, 1)])
        links.append([max(abs(corr(pick[j][0], pick[j+2][0], k)) for k in range(-12, 13))
                      >= .90 for j in (0, 1)])
    sign = lambda a: 1 if a > 4 else -1 if a < -4 else 0
    start, end = [set(map(sign, ds)) for ds in zip(*delta)]
    if len(start) != 1 or len(end) != 1 or 0 in start | end:
        return "unclear"
    result = "pass" if start == end else "swap"
    suffix = "both" if any(map(all, links)) else "one" if any(map(any, links)) else "clean"
    return result + "-" + suffix


def check(edges):
    # Independent score: squared distance with complete zero-padded tails.
    def distance(x, y, k):
        a = [0.]*12+x+[0.]*12
        b = [0.]*(12-k)+y+[0.]*(12+k)
        return math.dist(a, b)**2

    def vertex(x, y):
        ds = {k: distance(x, y, k) for k in range(-5, 6)}
        k = min(ds, key=ds.get)
        if abs(k) == 5 or ds[k] > .6:
            return None
        left, right = ds[k-1]-ds[k], ds[k+1]-ds[k]
        return (k+.5*(left-right)/(left+right))*1e6/FS

    gaps, veto = [], 0
    for p in range(2):
        left = [e[p][0] for e in edges]
        vals = [vertex(*e[p]) for e in edges]
        if None in vals:
            return "unreadable"
        gaps.extend([vals[0]-vals[2], vals[1]-vals[3]])
        matching = 0
        for a, b in ((0, 2), (1, 3)):
            if any(abs(2-distance(left[a], left[b], k)) >= 1.8 for k in range(-12, 13)):
                matching += 1
        veto = max(veto, matching)
    for name, flip in (("pass", 1), ("swap", -1)):
        z = [a*b for a, b in zip(gaps, [1, flip, 1, flip])]
        if min(z) > 4 or max(z) < -4:
            return name + "-" + ["clean", "one", "both"][veto]
    return "unclear"


def rotate(band, rows):
    n = len(rows)
    assert n == 9
    counts = []
    for k in range(1, n):
        trial = Counter(classify([a[0], b[1], a[2], b[3]])
                        for a, b in zip(rows, rows[k:]+rows[:k]))
        counts.append((trial["pass-clean"], trial["swap-clean"]))
    cross = Counter(check([a[0], b[1], a[2], b[3]])
                    for j, b in enumerate(rows) for i, a in enumerate(rows) if i != j)
    assert sum(cross.values()) == 72
    assert list(map(sum, zip(*counts))) == [cross["pass-clean"], cross["swap-clean"]]
    print(band, "rotations (pass, swap)", counts, "of 72", cross["pass-clean"], cross["swap-clean"])


def audit(root, pairs, files):
    clips = {i: read_clip(root / Path(r["path"]).name, r) for i, r in files.items()}
    totals = {}
    readable = {"near": [], "far": []}
    print("band clips outcome full0 partial0 full2 partial2")
    for band, i, j, k in pairs:
        a, u = clips[i]
        b, v = clips[j]
        edges = u+v
        times = [60000, len(a)//4-60000, 60000+k, len(b)//4-60000+k]
        cases = {}
        # Post-score check: independently locate a 50 ms anchor of the second crop.
        anchor = b[4*60000:4*66000]
        if same(a, b, k):
            assert a.find(anchor) == a.rfind(anchor) == 4*(60000+k)
        if not same(a, b, k) or any(same(a, b, k+d) for d in (-12, 12)):
            cases["observed"] = "clock"
        elif min(abs(x-y) for x, y in itertools.combinations(times, 2)) <= 720:
            cases["observed"] = "close"
        elif any(isinstance(e, str) for e in edges):
            cases["observed"] = "/".join(e if isinstance(e, str) else "." for e in edges)
        else:
            readable[band].append(edges)
            for name, test in [("observed", edges), *plants(edges)]:
                cases[name] = classify(test)
                assert check(test) == cases[name], (i, j, name)
        print(band, i, j, *cases.values())
        for name, result in cases.items():
            totals.setdefault((band, name), Counter())[result] += 1
    for key, counts in sorted(totals.items()):
        print(*key, dict(sorted(counts.items())))
    for band, rows in readable.items():
        rotate(band, rows)
    # Post-score example, first near donor in the table. No change to eligibility.
    for kind, controls in plants(clips[1340][1] + clips[1352][1]):
        if kind in ("full2", "partial2"):
            for label, pick in zip(("strong", "early"), zip(*controls)):
                values = [max(abs(corr(pick[j][0], pick[j+2][0], k))
                              for k in range(-12, 13)) for j in (0, 1)]
                print("1340 1352", kind, label, "edge correlations", *(f"{x:.4f}" for x in values))


if __name__ == "__main__":
    pairs, files = panel()
    if sys.argv[1:] == ["--list"]:
        for r in files.values():
            print(r["url"])
    else:
        audit(Path(sys.argv[1]), pairs, files)
