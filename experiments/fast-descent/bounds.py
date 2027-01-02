"""Which of the original fast Pacific openings still have five matching clicks?"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "deep-callers"
CAT = Path(sys.argv[1])
DIGEST = {
    "looks.csv": "069e1573b4d992a25ca69dd19f9b53ea6a2d2ab61013dcdd577ea0e4e7dceaca",
    "mended/looks.csv": "cc21867f4382d327675d227b012af0f3dd316395e8e4b43b9dc64f4d2f119db1",
    "whole.csv": "1bcbe55d1454cc1f5c84b1e0051a23259c6234305754e15e704b950b6917aa63",
    "whole-ways.csv": "df29dd537c78a934a67a9292311b636952509682038028d7b479978eeb7dbe5c",
    "whole-looks.csv": "7c30c7482c7be8c6ef99f3e8e892a770996c50c76f3279dda7943771e360a8ea",
    "mended/whole.csv": "4955c26697d7bf5331fe4e9422822bde40b667540e210e0df35d23186ac6f9e3",
    "mended/whole-ways.csv": "18a80dc5b54bc3b2e076d575a2c867f60f11fd69c1ad5d19f462d7223bf0e2e9",
    "mended/whole-looks.csv": "257dac0a65e41a143667cbde3c20e7272b39657b2f829b59195b33ff21fe9dfe",
    "codas-pacific.csv": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-pacific.csv": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def read(path, name):
    content = (path / name).read_bytes()
    assert hashlib.sha256(content).hexdigest() == DIGEST[name]
    return list(csv.DictReader(content.decode().splitlines()))


def ticks(s, unit=10000):
    v = Decimal(s)*unit
    assert int(v) == v
    return int(v)


def catalogue():
    groups = defaultdict(list)
    for name in ("codas-pacific.csv", "left-out-pacific.csv"):
        for r in read(CAT, name):
            steps = [ticks(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
            r["marks"] = list(accumulate(steps, initial=ticks(r["start_s"])))
            groups[r["recorder"], r["recording"]].append(r)
    return groups


def old(prefix):
    calls = {i: r for i, r in enumerate(read(DATA, prefix + "whole.csv"), 2)}
    for i, r in calls.items():
        steps = [ticks(s, 10) for s in r["gaps"].split()]
        marks = list(accumulate(steps, initial=ticks(r["start"])))
        assert len(marks) == int(r["clicks"]) >= 5
        r.update(line=i, marks=marks, key=f"{r['file']}@{float(r['start']):.4f}")
    return calls


def match(calls, groups):
    """Absolute times within the file, units 0.1 ms. Use all rows in both directions."""
    links = defaultdict(list)
    seen = Counter()
    for i, r in calls.items():
        for c in groups[r["deployment"], r["file"]]:
            t = c["marks"]
            if len(t) >= 5 and all(abs(x-y) < 40 for x, y in zip(r["marks"][:5], t)):
                links[i].append(c)
                seen[c["coda"]] += 1
    for i, r in calls.items():
        L = links[i]
        if not L:
            r["support"] = "no opening"
        elif len(L) != 1 or seen[L[0]["coda"]] != 1:
            r["support"] = "ambiguous"
        else:
            c = L[0]
            same = (c["marks"][4]-c["marks"][0] < 5000) == (r["kind"] == "fast")
            r["support"] = c["grade"] if same else "changed class"
            r["catalogue"] = c["coda"]
    print("whole table", len(calls), "links", sum(seen.values()),
          "matched rows", sum(bool(m) for m in links.values()),
          "distinct IDs", len(seen), "categories", sorted(Counter(
              r["support"] for r in calls.values()).items()))


def screens(prefix, calls):
    """Rebuild #2994 question 2, known directions under rule E."""
    way = {r["call"]: r["way"] for r in read(DATA, prefix + "whole-ways.csv")}
    eye = {r["call"]: r["eye"] for name in ("looks.csv", "whole-looks.csv")
           for r in read(DATA, prefix + name) if r["eye"]}
    previous = None
    encounter = -1
    bins = defaultdict(list)
    readable = 0
    for r in sorted(calls.values(), key=lambda x: (x["deployment"], float(x["clock"]))):
        if (previous is None or r["deployment"] != previous["deployment"]
                or float(r["clock"])-float(previous["clock"]) >= 21600):
            encounter += 1
        previous = r
        loud = 5*int(r["loud"]) >= max(20, 4*int(r["clicks"]))
        if r["clutter"] in ("", "None") or float(r["clutter"]) > -24:
            continue
        if not loud and float(r["open"]) < .5:
            continue
        readable += 1
        if not loud and (r["ms"] in ("", "None") or float(r["rise"]) < 5
                         or float(r["db"]) < float(r["clutter"])+4):
            continue
        r.update(encounter=encounter, way=way.get(r["key"]))
        if r["way"] in ("down", "up", "level"):
            bins[encounter, r["kind"]].append(r)
    ballots = [r for B in bins.values() for r in sorted(
        B, key=lambda x: hashlib.sha256(x["key"].encode()).digest())[:5]]
    accepted = [r for r in ballots if eye[r["key"]] == "call"]
    print("encounters", encounter+1, "readable", readable, "known",
          sum(map(len, bins.values())), "by lot", len(ballots), "accepted", len(accepted))
    return accepted


def fraction(rows):
    return (sum(r["way"] == "down" for r in rows), len(rows))


def resample(frame, upper):
    """Integer arithmetic over |frame|**|frame| equally weighted sequences."""
    scores = Counter()
    for e in frame:
        d, n = fraction([r for r in upper if r["encounter"] == e])
        scores[3*d-2*n, bool(n)] += 1
    sums = {(0, False): 1}
    for _ in frame:
        updated = Counter()
        for (total, valid), count in sums.items():
            for (k, has), mult in scores.items():
                updated[total+k, valid or has] += count*mult
        sums = updated
    tail = sum(c for (total, valid), c in sums.items() if valid and total >= 0)
    size = len(frame)**len(frame)
    assert sum(sums.values()) == size
    print("exact draws size", size, "empty", sums[0, False],
          "reaching two thirds", tail, f"{tail/size:.10g}")


def score(prefix, groups):
    print("version", prefix or "original")
    calls = old(prefix)
    selected = screens(prefix, calls)
    fast = [r for r in selected if r["kind"] == "fast"]
    slow = [r for r in selected if r["kind"] == "slower"]
    frame = sorted({r["encounter"] for r in selected})
    benchmark = (fraction(fast), fraction(slow))
    assert benchmark == (((9, 48), (8, 45)) if prefix else ((9, 49), (7, 45)))
    print("fast slower", benchmark, "frame", len(frame))
    match(calls, groups)
    if not prefix:
        print("P1809 old lines", [(i, calls[i]["kind"], calls[i].get("catalogue"),
                                  calls[i] in selected) for i in (535, 536)])
    print("selected fast support: down level up")
    for category in sorted({r["support"] for r in fast}):
        count = Counter(r["way"] for r in fast if r["support"] == category)
        print(category, *[count[w] for w in ("down", "level", "up")])
    mandatory = [r for r in fast if r["support"] == "clear"]
    likely = [r for r in fast if r["support"] in ("clear", "likely")]
    lower = [r for r in fast if r["support"] == "clear" or r["way"] != "down"]
    upper = [r for r in fast if r["support"] == "clear" or r["way"] == "down"]
    print("clear", fraction(mandatory), "clear+likely", fraction(likely),
          "range", fraction(lower), fraction(upper))
    print("mandatory and upper line IDs in whole.csv (header line 1)")
    print("mandatory", *sorted(r["line"] for r in mandatory))
    print("upper", *sorted(r["line"] for r in upper))
    passed = True
    for e in [None]+frame:
        d, n = fraction([r for r in upper if r["encounter"] != e])
        print("omit", e, d, n, f"{d/n:.6f}" if n else "empty")
        passed &= 3*d < 2*n
    resample(frame, upper)
    return passed, {r["catalogue"]: r["way"] for r in mandatory}


groups = catalogue()
p, original = score("", groups)
q, mended = score("mended/", groups)
print("joint pass", p and q)
# Post-plan dependence check. Are the two retained clear samples distinct?
shared = original.keys() & mended.keys()
print("common clear IDs", len(shared), "same direction",
      sum(original[c] == mended[c] for c in shared))
