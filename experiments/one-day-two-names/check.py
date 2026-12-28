"""Second count for T-2793, written by a reviewer from plan.md. It uses no code of spell.py, again.py, sort.py or reading.py.

  python3 -I experiments/one-day-two-names/check.py S19A.csv DominicaCodas.csv [RUNS_FOLDER ...]

Start it in the root of the checkout. Each RUNS_FOLDER is a WORK folder of again.py, in the order given to sort.py.
A: the trap. B: S19A part of T-1374. C: coverage, by several readings of the plan. D: classes from the raw run records.
Needs numpy. The labelled triples of T-338 are read from the run records, not computed again.
"""
import csv
import glob
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MONTHS = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}


def day(text):
    d, m, y = re.split(r"[-/]", text.strip())
    return f"{y}-{MONTHS.get(m, m)}-{d}"


def table(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def trap(name, rows):
    ways = defaultdict(Counter)
    for r in rows:
        ways[day(r["Date"])][r["Date"]] += 1
    print(f"{name}: {len(rows)} rows, {len(ways)} days, {sum(map(len, ways.values()))} names")
    two = {d: c for d, c in ways.items() if len(c) > 1}
    for d, c in sorted(two.items()):
        print("   ", d, sum(c.values()), "rows:", " and ".join(str(n) for n in sorted(c.values(), reverse=True)))
    print("    rows on these days:", sum(sum(c.values()) for c in two.values()))


def neighbors(rows, key):
    """T-1374: mean over dates of (likeness of neighboring gaps minus likeness two apart)."""
    groups = defaultdict(list)
    for r in rows:
        n, kind = int(r["nClicks"]), r["guy_coda_type"]
        if r["Focal"] not in ("1", "1.0") or not 5 <= n <= 10 or "NOISE" in kind or kind.endswith("i"):
            continue
        x = [1000 * float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(x) > 0:
            groups[key(r) + (kind, n)].append(x)
    top, size, used = Counter(), Counter(), []
    for k, x in groups.items():
        x = np.array(x)
        x = x[(abs(x / np.median(x, 0) - 1) <= .5).all(1)]
        if len(x) < 8 or not (x.std(0) > 0).all():
            continue
        c = np.corrcoef(x.T)
        g = len(c)
        d = np.mean([c[i, i + 1] for i in range(g - 1)]) - np.mean([c[i, i + 2] for i in range(g - 2)])
        m = x.mean(0)
        used.append((k[0], len(x), d, m.max() / m.min() < 1.3))
    return used


def result(name, used):
    top, size = Counter(), Counter()
    for d, n, value, _ in used:
        top[d] += n * value
        size[d] += n
    v = np.array([top[d] / size[d] for d in top])
    # every pattern of signs, so no random draw decides the p
    signs = ((np.arange(2 ** len(v))[:, None] >> np.arange(len(v))) & 1) * 2 - 1
    p = np.mean(abs(signs @ v) >= abs(v.sum()) - 1e-12)
    print(f"    {name:34} D {v.mean():+.4f}  exact p {p:.4f}  dates {len(v)}  groups {len(used)}  calls {sum(size.values())}")


def clock(rows):
    for label, name in (("text of the date", lambda r: r["Date"]), ("one name a day", lambda r: day(r["Date"]))):
        print("  ", label)
        result("whales mixed", neighbors(rows, lambda r: (name(r),)))
        one = neighbors(rows, lambda r: (name(r), r["Tag"]))
        result("one whale at a time", one)
        result("one whale, uneven", [g for g in one if not g[3]])


def coverage():
    """The plan: programs with a command that name Date in quotes in their own text and open one of the tables, or stop before they can."""
    sys.path.insert(0, str(Path("tools").resolve()))
    import rerun                                                   # T-2643, only to follow imports and to find commands in pages
    cls = {r["program"]: r["class"] for r in csv.DictReader(open(HERE / "programs.csv"))}
    commands = list(csv.DictReader(open(HERE / "commands.csv")))
    programs, table, _ = rerun.chosen(r"S19A|s19a|[Rr]etag|RETAG|dswp-2014|DominicaCodas", "")
    listed = {p for p in table & rerun.chosen(r"\bDate\b", "")[1] if HERE.name not in p}
    unnamed = {p for p in rerun.chosen(r"[\"']Date[\"']", "")[1] - table if HERE.name not in p}
    listed, unnamed = ({k[0] for k in rerun.blocks(x, programs)[1]} for x in (listed, unnamed))
    old = set(subprocess.run(["git", "ls-tree", "-r", "--name-only", "f5762c9fa"], capture_output=True, text=True, check=True).stdout.split("\n"))
    listed, unnamed = listed & old, unnamed & old                  # added after the review: main has new programs since
    text = {p: Path(p).read_text(errors="replace") for p in listed | unnamed}
    quoted = {p for p in text if re.search(r"[\"']Date[\"']", text[p])}
    print("   programs.csv:", len(cls), "programs;", dict(sorted(Counter(cls.values()).items())))
    print("   commands.csv:", len(commands), "commands;", dict(sorted(Counter(r["class"] for r in commands).items())))
    state = lambda p: cls.get(p, "not started")

    def share(label, chosen):
        c = Counter(map(state, chosen))
        n = len(chosen) - c["no table"]
        t = n - c["not tested"] - c["not started"]
        print(f"   {label}: {t} of {n} = {t / n:.2%}")
    share("only the 1,549 programs of the first list (the count of the page)", quoted & listed)
    added = quoted & unnamed
    print("   added during the run, with Date in quotes:", len(added), dict(sorted(Counter(map(state, added)).items())))
    share("with all of the added programs (the sentence of the plan)", quoted)
    pinned = {p for p in added if state(p) == "not tested" and re.search("17b37605|53dd44fb", text[p])}
    print("   added, not tested, and holding the SHA-256 of one of the two tables:", len(pinned))
    share("with the added programs that were tested or hold that SHA-256", quoted - {p for p in added if state(p) == "not tested" and p not in pinned})
    folder = {r["program"] for r in commands if "IsADirectoryError" in r["note"] and cls[r["program"]] == "not tested"}
    print("   not tested because the runner handed over a folder in place of a file:", len(folder), "programs,", len(folder & pinned), "of them hold that SHA-256")
    dotted = {p for p in text if state(p) == "not started" and re.search(r"\.Date\b|[\"']Date[\"']", text[p])}
    print("   not started:", sum(state(p) == "not started" for p in text), "- of these read the field themselves:", len(dotted))
    print("      " + "\n      ".join(sorted(dotted)))


LAST = ("two names", "spelling", "other", "stops")


def lines(p):
    out = []
    for name, t in [("", p["out"])] + sorted(p["files"].items()):
        for w, n in MONTHS.items():
            t = t.replace(w, n)
        t = re.sub(r"(\d\d)/(\d\d)/(\d{4})", r"\1-\2-\3", t)
        t = re.sub(r"\d+\.\d+ ?s\b", "s", t)              # how long a step took
        out += [name + " ".join(re.sub("-{3,}", "---", x).split()) for x in t.splitlines()]
    return sorted(x for x in out if x)


def classes(folders):
    """A plain comparison: does a step print something else on `one`, when dates have one spelling and lines are sorted?"""
    moved, seen, failed = set(), set(), set()
    for folder in folders:
        for f in sorted(glob.glob(folder + "/runs/*.json")):
            b = json.load(open(f))
            if "one" not in b["passes"]:
                continue
            for k, s in enumerate(b["steps"]):
                a, c = b["passes"]["plain"][k], b["passes"]["one"][k]
                if a["code"] != 0:
                    continue
                seen.add(s["program"])
                if c["code"] != 0:
                    failed.add(s["program"])
                elif lines(a) != lines(c):
                    moved.add(s["program"])
    print("   programs that ran on the published tables:", len(seen))
    cls = {r["program"]: r["class"] for r in csv.DictReader(open(HERE / "programs.csv"))}
    print("   print something else on `one`:", len(moved))
    for p in sorted(moved):
        print("      ", p, "| author:", cls.get(p, "not in programs.csv"))
    print("   fail on `one`:", len(failed), dict(Counter(cls.get(p, "not in programs.csv") for p in failed)))
    print("   author says something moves, not seen here:", sorted(p for p, c in cls.items() if c in LAST and p not in moved | failed))
    for folder in folders:
        for f in sorted(glob.glob(folder + "/runs/*.json")):
            b = json.load(open(f))
            for k, s in enumerate(b["steps"]):
                if s["program"] == "experiments/within_rhythm.py" and "slash" in b["passes"]:
                    for n in ("plain", "one", "other", "swap", "slash"):
                        for x in b["passes"][n][k]["out"].splitlines():
                            if x.startswith("P and A labelled"):
                                v = x.split()
                                print(f"   T-338 on `{n}`: {v[5]} triples, Repeat {float(v[13]):.3f}, Local {float(v[15]):.3f}, Copy {float(v[16]):.3f}")
                    return


if __name__ == "__main__":
    s19, s01 = table(sys.argv[1]), table(sys.argv[2])
    print("A. The trap")
    trap("S19A", s19)
    trap("DominicaCodas.csv", s01)
    print("B. T-1374, tag wearers of S19A")
    clock(s19)
    print("C. Coverage")
    coverage()
    if sys.argv[3:]:
        print("D. Raw run records")
        classes(sys.argv[3:])
