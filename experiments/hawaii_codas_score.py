"""Usage: python3 -I experiments/hawaii_codas_score.py

Prints the error rates and row counts of hawaii-codas-card.md from the committed tables: what the finder misses, what the
two blind judges made of its codas, by date and on new encounters only, and how good the directions are. Needs numpy and scipy.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_codas as hc  # noqa: E402
import hawaii_codas_quality as hq  # noqa: E402

JUDGES = ("1", "2")
GOOD = ("C", "B")


def read(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


def share(k, n):
    """k of n with the 95% Wilson interval."""
    if not n:
        return "0 of 0"
    p, z = k / n, 1.96
    middle, half = p + z * z / 2 / n, z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    low, high = ((middle + s * half) / (1 + z * z / n) for s in (-1, 1))
    return f"{k} of {n} = {p:.2f} ({max(low, 0):.2f} to {high:.2f})"


def kappa(a, b):
    a, b = np.array(a), np.array(b)
    by_chance = sum(np.mean(a == v) * np.mean(b == v) for v in set(a) | set(b))
    return (np.mean(a == b) - by_chance) / (1 - by_chance)


def missed():
    rows = [r | {k: int(r[k]) for k in ("level_db_from", "hidden", "whole", "changed")} for r in read("hawaii-codas-planted.csv")]
    total = lambda q, *names: sum(r[n] for r in q for n in names)  # noqa: E731
    for how, title in (("made", "Made codas"), ("real", "Real codas hidden again")):
        some = [r for r in rows if r["how"] == how]
        print(f"\n== {title} ({total(some, 'hidden')}): found with every click; left any coda row")
        for low in (6, 12, 18):
            line = []
            for many in ("0-2", "3-5", "6+"):
                q = [r for r in some if r["directions"] == many and low <= r["level_db_from"] < low + 6]
                n = total(q, "hidden")
                line.append(f"{many} directions {total(q, 'whole') / n:.2f}, {total(q, 'whole', 'changed') / n:.2f} (n {n})")
            print(f"{low}-{low + 6} dB |", " | ".join(line))
        for name in sorted({r["encounter"] for r in some}):
            q = [r for r in some if r["encounter"] == name and r["level_db_from"] >= 12]
            print(f"   {name}, 12 dB or more, with every click: {share(total(q, 'whole'), total(q, 'hidden'))}")


def one_second_off(r):
    return r["encounter"] == "2017-10-28" and float(r["start"]) >= hq.LATE


def judged(sample=""):
    key = {r["number"].zfill(3): r for r in read(f"hawaii-codas-key{sample}.csv")}
    said = [{r["number"].zfill(3): r for r in read(f"hawaii-codas-judge{sample}-{j}.csv")} for j in JUDGES]
    assert all(set(s) == set(key) for s in said), "a judge left out a picture"
    if sample != "-third":
        wrong = [k for k, r in key.items() if one_second_off(r)]
        key = {k: r for k, r in key.items() if k not in wrong}
        print(f"\n{len(wrong)} pictures left out: they showed 28 October one second off")
    v = {k: [s[k]["verdict"].strip().upper() for s in said] for k in key}
    print(f"\n== The judges{sample.replace('-', ', ')}:", *(f"{j}: {dict(Counter(x[i] for x in v.values()))}" for i, j in enumerate(JUDGES)))
    good = {k: [x in GOOD for x in w] for k, w in v.items()}
    print(f"same letter {np.mean([a == b for a, b in v.values()]):.2f}; coda or not: same "
          f"{np.mean([a == b for a, b in good.values()]):.2f}, kappa {kappa(*zip(*good.values())):.2f}")  # fmt: skip

    def line(name, ks):
        if not ks:
            return
        both, one = sum(all(good[k]) for k in ks), sum(any(good[k]) for k in ks)
        clean = sum(v[k] == ["C", "C"] for k in ks)
        each = " ".join(f"{np.mean([good[k][i] for k in ks]):.2f}" for i in (0, 1))
        print(f"{name}: both say coda {share(both, len(ks))}; at least one {one}; both C {clean}; each judge {each}; "
              f"letters {dict(Counter(x for k in ks for x in v[k]))}")  # fmt: skip

    of = lambda f: [k for k, r in key.items() if f(r)]  # noqa: E731
    line("Hidden codas over 12 dB", of(lambda r: r["class"] == "hidden" and float(r["hidden"].split()[-2]) > 12))
    line("Hidden codas up to 12 dB", of(lambda r: r["class"] == "hidden" and float(r["hidden"].split()[-2]) <= 12))
    line("Empty places", of(lambda r: r["class"] == "empty"))
    print("-- rows of kind coda")
    if sample == "-third":
        for s in ("likely", "unlikely", "again", "late likely"):
            line(s, of(lambda r, s=s: r["stratum"] == s))
        planned = {k: r for k, r in key.items() if r["stratum"] in ("likely", "unlikely")}
        print("-- new encounters only: rows of detections that continue a development encounter are left out")
        try:
            hq.check_new({r["encounter"] for r in planned.values()})
        except ValueError as error:
            print(f"the sample by date is refused: {error}")
        else:
            raise AssertionError("the check let the sample by date pass")
        fresh = {k: r for k, r in planned.items() if r["encounter"] in hq.new_detections()}
        hq.check_new({r["encounter"] for r in fresh.values()})
        for s in ("likely", "unlikely"):
            line(f"{s}, new encounters", [k for k, r in fresh.items() if r["stratum"] == s])
            line(f"{s}, development encounters continued", [k for k, r in planned.items() if r["stratum"] == s and k not in fresh])
        by_crowd(fresh, good)
        by_endfire(fresh, good)
        field = {k: e["field_encounter"] for k, e in hc.encounters().items()}
        for name, rows in (("likely", fresh), ("likely without `endfire`", {k: r for k, r in fresh.items() if "endfire" not in r["flags"]})):
            n = Counter(field[r["encounter"]] for r in rows.values() if r["stratum"] == "likely")
            print(f"{name}, rows per new encounter: {dict(n)}")
        print("-- by date, as planned")
        for day in sorted({r["encounter"][:10] for r in key.values() if r["stratum"] == "likely"}):
            line(f"   likely, {day}", of(lambda r, d=day: r["encounter"][:10] == d and r["stratum"] == "likely"))
        by_crowd(planned, good)
        by_endfire(planned, good)
        return None
    if sample:
        by_crowd(key, good)
        by_endfire(key, good)
        for s in ("many likely", "few likely", "many unlikely", "few unlikely"):
            line(s, of(lambda r, s=s: r["stratum"] == s))
        for name in sorted({r["encounter"] for r in key.values()}):
            line(f"likely, {name}", of(lambda r, n=name: r["encounter"] == n and r["stratum"].endswith(" likely")))
        return whole_table(key, good)
    codas = read("hawaii-codas.csv")
    weight, total = 0, 0
    for s in ("many clean", "many flagged", "few clean", "few flagged"):
        line(s, of(lambda r, s=s: r["stratum"] == s))
    for flag in ("loose", "endfire", "echo", "turning"):
        line(f"with {flag}", of(lambda r, flag=flag: r["class"] == "coda" and flag in r["flags"].split()))
    for name in sorted({r["encounter"] for r in codas}):
        line(f"unflagged, {name}", of(lambda r, n=name: r["encounter"] == n and r["stratum"].endswith("clean")))
    print("-- near misses")
    for kind in ("near clicks", "three", "long", "slow", "burst"):
        line(kind, of(lambda r, kind=kind: r["class"] == "near miss" and r["kind"] == kind))
    counted = []
    listed = {(r["encounter"], r["start"]): int(r["clicks"]) for r in codas}
    for k, r in key.items():
        n = listed.get((r["encounter"], r["start"]))
        if r["class"] == "coda" and n and all(good[k]):
            counted.append([int(s[k]["clicks"]) - n for s in said])
    off = np.abs(counted)
    print(f"clicks per coda, judge against table: same {np.mean(off == 0):.2f}, within one {np.mean(off <= 1):.2f}")


def by_crowd(key, good):
    """Likely rows by the number of directions in their minute."""
    many = {(r["encounter"], int(r["start"])): int(r["directions"]) for r in read("hawaii-codas-minutes.csv")}
    cells = {"0-2": [], "3-5": [], "6+": []}
    for k, r in key.items():
        if "likely" in r["stratum"].split():
            t = float(r["start"])
            n = next(n for (e, s), n in many.items() if e == r["encounter"] and s <= t < s + hc.ac.MINUTE)
            cells["0-2" if n < 3 else "3-5" if n < 6 else "6+"].append(all(good[k]))
    print("likely rows by directions in the minute:", {c: share(sum(v), len(v)) for c, v in cells.items()})


def by_endfire(key, good):
    """Chosen after the judging: likely rows with and without the flag `endfire`."""
    for flag in (False, True):
        some = [all(good[k]) for k, r in key.items() if "likely" in r["stratum"].split() and ("endfire" in r["flags"]) == flag]
        print(f"likely rows {'with' if flag else 'without'} `endfire`, counted afterwards: {share(sum(some), len(some))}")


def whole_table(key, good):
    """Shares from the second sample, weighted by how many rows of each kind the whole development table has."""
    codas = [r for r in read("hawaii-codas.csv") if r["kind"] == "coda" and r["encounter"] in hq.DEVELOPMENT]
    print("-- in the whole development table")
    for part in ("many", "few"):
        real = {}
        for name, likely in (("likely", True), ("unlikely", False)):
            n = sum(hc.whales(r["encounter"], float(r["start"])) == part and (float(r["likely"]) >= 0.5) == likely for r in codas)
            p = np.mean([all(good[k]) for k, r in key.items() if r["stratum"] == f"{part} {name}"])
            real[name] = (n, n * p)
        total = sum(v for _, v in real.values())
        print(f"{part}: {real['likely'][0]} likely rows, about {real['likely'][1]:.0f} real; {real['unlikely'][0]} unlikely, "
              f"about {real['unlikely'][1]:.0f} real; `likely` keeps {real['likely'][1] / total:.2f} of the real ones")  # fmt: skip


def windows():
    places, codas = {r["window"]: r for r in read("hawaii-codas-windows.csv") if not one_second_off(r)}, read("hawaii-codas.csv")
    seen = [read(f"hawaii-codas-judge-windows-{j}.csv") for j in JUDGES]
    seen = [[(r["window"], float(r["time"]), int(r["clicks"]), float(r["height"])) for r in s if r["time"] != "none" and r["window"] in places] for s in seen]
    near = lambda a, b: a[0] == b[0] and abs(a[1] - b[1]) < 0.3 and abs(a[3] - b[3]) < 0.06  # noqa: E731
    ratio = {r["encounter"]: float(r["ratio"]) for r in read("hawaii-codas-encounters.csv")}
    rows = []
    for w, p in places.items():
        for r in codas:
            t = float(r["start"]) - float(p["start"])
            if r["encounter"] == p["encounter"] and -float(r["end"]) + float(r["start"]) < t < 10:
                rows.append((w, t, 0, float(r["delay_ms"]) / ratio[p["encounter"]]))
    print("\n== Ten-second windows without marks")
    for part in ("many", "few"):
        a, b = ([x for x in s if places[x[0]]["stratum"] == part] for s in seen)
        both = [x for x in a if any(near(x, y) for y in b)]
        print(f"{part}: judge 1 saw {len(a)}, judge 2 {len(b)}, both {len(both)}; in the table as coda "
              f"{share(sum(any(near(x, r) for r in rows) for x in both), len(both))}")


def spread_and_flags():
    codas = read("hawaii-codas.csv")
    plain = [r for r in codas if set(r["flags"].split()) <= {"turning"}]
    print("== Spread of the delay within unflagged codas (ms), median and 90%, by loudness")
    for low, high in ((7, 12), (12, 16), (16, 22), (22, 60)):
        q = [float(r["delay_sd_ms"]) for r in plain if low <= float(r["level_db"]) < high]
        print(f"{low}-{high} dB: {np.median(q):.3f}, {np.percentile(q, 90):.3f} (n {len(q)})")
    for flag in ("loose", "endfire", "echo", "double", "edge", "turning"):
        print(f"flag {flag}: {sum(flag in r['flags'].split() for r in codas)} of {len(codas)} codas")
    print("== Rows and likely rows")
    new = hq.new_detections()
    hq.check_new(new)
    others = set(hc.encounters()) - set(hq.DEVELOPMENT)
    groups = {"development rows of the encounter table": set(hq.DEVELOPMENT), "45 other detections": others,
              "  of these, development encounters continued": others - new, "  of these, new encounters": new}  # fmt: skip
    for name, keys in groups.items():
        some = [r for r in codas if r["encounter"] in keys]
        crowded = [int(m["directions"]) > 5 for m in read("hawaii-codas-minutes.csv") if m["encounter"] in keys]
        empty = sum(not any(r["encounter"] == k and float(r["likely"]) >= 0.5 for r in some) for k in keys)
        print(f"{name} ({len(keys)}, {empty} without a likely row): {len(some)} rows, {sum(float(r['likely']) >= 0.5 for r in some)} likely, "
              f"{sum(float(r['likely']) >= 0.5 and 'endfire' not in r['flags'] for r in some)} of them without endfire; "
              f"{sum(crowded)} of {len(crowded)} minutes with 6 or more directions")


def main():
    missed()
    spread_and_flags()
    if (HERE / "hawaii-codas-judge-2.csv").exists():
        judged()
        windows()
    if (HERE / "hawaii-codas-judge-second-2.csv").exists():
        judged("-second")
    if (HERE / "hawaii-codas-judge-third-2.csv").exists():
        judged("-third")


if __name__ == "__main__":
    sys.exit(main())
