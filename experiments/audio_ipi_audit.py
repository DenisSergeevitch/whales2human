"""Table-vs-waveform IPI audit (Parts 2 and 3 of audio-ipi-plan.md), from audio_ipi.py's views.csv.

    python -I experiments/audio_ipi_audit.py compare "$O/views.csv"
    python -I experiments/audio_ipi_audit.py sample  "$O/views.csv" "$O/adjudication"   # writes cases.csv + key.csv
    python -I experiments/audio_ipi_audit.py score   "$O/views.csv" "$O/adjudication"   # needs readings.csv
    # census of the sw061b non-focal |d| > 0.25 ms views on the sequence join (plan addendum):
    python -I experiments/audio_ipi_audit.py census-sample "$Q/views.csv" "$O/adjudication" "$Q/census"
    python -I experiments/audio_ipi_audit.py census        "$Q/views.csv" "$O/adjudication" "$Q/census"
    python -I experiments/audio_ipi_audit.py clipping "$Q/views.csv"   # added in review; reads clicks.csv beside it

No audio is read. Outputs stay in the given folder (outside the repository).
"""
import csv
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SEED = 20261221
PER_STRATUM, PER_CONTROL = 6, 2


def load(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["focal"] not in ("0", "1") or not r["ipi"] or not r["table_ipi"]:
                continue
            r["a"], r["t"] = float(r["ipi"]), float(r["table_ipi"])
            r["d"] = r["a"] - r["t"]
            rows.append(r)
    return rows


def stratum(r):
    d = abs(r["d"])
    size = "control" if d <= 0.03 else "agree" if d <= 0.10 else "small" if d <= 0.25 else "large"
    return (r["source"], r["focal"], size)


def kind(a, t):
    """Shape of a disagreement between two readings a (taken as right) and t."""
    r = t / a
    if abs(t - a) <= max(0.08, 0.03 * a):
        return "match"
    if abs(r - 0.5) <= 0.06:
        return "half"
    if abs(r - 2) <= 0.12:
        return "double"
    if abs(t - a) <= 0.25:
        return "small"
    return "other"


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def compare(views):
    rows = load(views)
    print("## Agreement of the waveform IPI with the table (exploratory: wave 0 saw the prototype's version)")
    print("source focal conf        n  |d|<=.03  <=.10  .10-.25  >.25 (half/double/other by audio as reference)  median d (|d|<=.10)")
    for src in ("S07", "S04"):
        for f in ("1", "0"):
            for conf in ("confident", "low", "all"):
                g = [r for r in rows if r["source"] == src and r["focal"] == f and (conf == "all" or r["conf"] == conf)]
                if not g:
                    continue
                n = len(g)
                a3 = sum(abs(r["d"]) <= .03 for r in g)
                a10 = sum(abs(r["d"]) <= .10 for r in g)
                sm = sum(.10 < abs(r["d"]) <= .25 for r in g)
                lg = [kind(r["a"], r["t"]) for r in g if abs(r["d"]) > .25]
                c = Counter(lg)
                ds = sorted(r["d"] for r in g if abs(r["d"]) <= .10)
                med = ds[len(ds) // 2] if ds else float("nan")
                print(f"{src}   {f}     {conf:10s} {n:4d}  {a3 / n:6.1%}  {a10 / n:6.1%}  {sm:5d}  {len(lg):4d} "
                      f"(half {c['half']}, double {c['double']}, other {c['other'] + c['small'] + c['match']})  {med:+.4f}")
    big = [r for r in rows if abs(r["d"]) > .25]
    print("\n## Ratio table/audio among |d| > 0.25 ms, by source and focal flag")
    for src in ("S07", "S04"):
        for f in ("1", "0"):
            rs = sorted(round(r["t"] / r["a"], 2) for r in big if r["source"] == src and r["focal"] == f)
            if rs:
                print(f"  {src} focal={f}: {len(rs)} ratios {rs}")


def sample(views, outdir):
    rows = load(views)
    by = defaultdict(list)
    for r in rows:
        by[stratum(r)].append(r)
    rng = random.Random(SEED)
    picked = []
    for key in sorted(by):
        if key[2] == "agree":
            continue
        g = sorted(by[key], key=lambda r: r["key"])
        k = PER_CONTROL if key[2] == "control" else PER_STRATUM
        picked += [(key, r) for r in rng.sample(g, min(k, len(g)))]
    rng.shuffle(picked)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "cases.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("case", "key"))
        for i, (_, r) in enumerate(picked, 1):
            w.writerow((i, r["key"]))
    with open(out / "key.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("case", "key", "source", "focal", "size", "conf", "audio", "table"))
        for i, (s, r) in enumerate(picked, 1):
            w.writerow((i, r["key"], s[0], s[1], s[2], r["conf"], f"{r['a']:.4f}", f"{r['t']:.4f}"))
    pop = Counter(stratum(r) for r in rows)
    with open(out / "population.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("source", "focal", "size", "n"))
        for k in sorted(pop):
            w.writerow((*k, pop[k]))
    print(f"sampled {len(picked)} cases from {len(rows)} labelled views; strata: "
          + ", ".join(f"{'/'.join(k)} {pop[k]}" for k in sorted(pop)))


def parse_reading(text):
    """'3.12' -> (3.12, 3.12); '3.0-3.4' -> (3.0, 3.4); 'ambiguous' or '' -> None."""
    text = text.strip()
    if text in ("", "ambiguous"):
        return None
    if "-" in text:
        lo, hi = (float(x) for x in text.split("-"))
        return (lo, hi)
    v = float(text)
    return (v, v)


def right(value, rng):
    lo, hi = rng
    if lo == hi:
        return abs(value - lo) <= max(0.08, 0.03 * lo)
    return lo - 0.03 <= value <= hi + 0.03


def verdict(rng, audio, table):
    if rng is None:
        return "ambiguous"
    ok = lambda v: right(v, rng)
    a, t = ok(audio), ok(table)
    return {(True, True): "both right", (True, False): "table wrong", (False, True): "audio wrong",
            (False, False): "both wrong"}[(a, t)]


def score(views, outdir):
    out = Path(outdir)
    key = {int(r["case"]): r for r in csv.DictReader(open(out / "key.csv", newline=""))}
    reads = {int(r["case"]): r for r in csv.DictReader(open(out / "readings.csv", newline=""))}
    pop = {(r["source"], r["focal"], r["size"]): int(r["n"]) for r in csv.DictReader(open(out / "population.csv"))}
    res = []
    for c, k in sorted(key.items()):
        rng = parse_reading(reads[c]["reading"])
        reading = None if rng is None else round((rng[0] + rng[1]) / 2, 4)
        a, t = float(k["audio"]), float(k["table"])
        v = verdict(rng, a, t)
        tkind = ("match" if right(t, rng) else kind(reading, t)) if rng is not None else "?"
        akind = ("match" if right(a, rng) else kind(reading, a)) if rng is not None else "?"
        res.append(dict(case=c, source=k["source"], focal=k["focal"], size=k["size"], conf=k["conf"], audio=a,
                        table=t, reading=reading, verdict=v, table_kind=tkind, audio_kind=akind))
    print("## Blind adjudication: per case")
    for r in res:
        print(f"  case {r['case']:3d} {r['source']} focal={r['focal']} {r['size']:7s} {r['conf']:9s} "
              f"audio {r['audio']:.3f} table {r['table']:.3f} reading {r['reading']} -> {r['verdict']}"
              f" (table {r['table_kind']}, audio {r['audio_kind']})")
    print("\n## Confusion by stratum (cases)")
    strata = sorted({(r["source"], r["focal"], r["size"]) for r in res})
    for s in strata:
        g = [r for r in res if (r["source"], r["focal"], r["size"]) == s]
        c = Counter(r["verdict"] for r in g)
        print(f"  {'/'.join(s):18s} n={len(g):2d} pop={pop.get(s, 0):4d}  " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    print("\n## Totals over disagreement strata (|d| > 0.10 ms)")
    for f in ("1", "0"):
        for src in ("S07", "S04", "both"):
            g = [r for r in res if r["focal"] == f and r["size"] in ("small", "large") and src in (r["source"], "both")]
            if g:
                c = Counter(r["verdict"] for r in g)
                dec = c["table wrong"] + c["audio wrong"]
                print(f"  focal={f} {src}: {len(g)} cases; table wrong {c['table wrong']}, audio wrong {c['audio wrong']}, "
                      f"both wrong {c['both wrong']}, both right {c['both right']}, ambiguous {c['ambiguous']}; "
                      f"audio right among decisive {c['table wrong']}/{dec}")
    print("\n## Estimated error rates, stratum-weighted over views with both values")
    print("  Agreement strata (|d| <= 0.10 ms) count as right for both sides: all 8 sampled controls were.")
    print("  Ambiguous readings are left out of their stratum's denominator. Bounds use stratum Wilson limits.")
    for side in ("table", "audio"):
        for src in ("S07", "S04"):
            for f in ("1", "0"):
                total = sum(n for (s_, ff, z), n in pop.items() if s_ == src and ff == f)
                if not total:
                    continue
                est = lo_ = hi_ = 0.0
                parts, kinds_w = [], Counter()
                for z in ("small", "large"):
                    n = pop.get((src, f, z), 0)
                    if not n:
                        continue
                    g = [r for r in res if (r["source"], r["focal"], r["size"]) == (src, f, z) and r["reading"] is not None]
                    k = sum(r[side + "_kind"] != "match" for r in g)
                    lo, hi = wilson(k, len(g)) if g else (0.0, 1.0)
                    p_ = k / len(g) if g else float("nan")
                    est += n * p_
                    lo_ += n * lo
                    hi_ += n * hi
                    for r in g:
                        if r[side + "_kind"] != "match":
                            kinds_w[r[side + "_kind"]] += n / len(g)
                    parts.append(f"{z} {k}/{len(g)} decided of pop {n}")
                kw = ", ".join(f"{k} {v / total:.1%}" for k, v in sorted(kinds_w.items()))
                print(f"  {side} {src} focal={f}: {est / total:.1%} of {total} views "
                      f"(bounds {lo_ / total:.1%}-{hi_ / total:.1%}); {'; '.join(parts)}; by kind: {kw}")
    kinds = Counter((r["focal"], r["table_kind"]) for r in res if r["reading"] is not None and r["table_kind"] != "match")
    print("\n## Kinds of table error among adjudicated cases:", dict(kinds))
    akinds = Counter((r["focal"], r["audio_kind"]) for r in res if r["reading"] is not None and r["audio_kind"] != "match")
    print("## Kinds of audio error among adjudicated cases:", dict(akinds))
    with open(out / "scored.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)


def _large_s07_nonfocal(views):
    out = []
    for v in csv.DictReader(open(views, newline="")):
        if v["source"] == "S07" and v["focal"] == "0" and v["ipi"] and v["table_ipi"] \
                and abs(float(v["ipi"]) - float(v["table_ipi"])) > 0.25:
            out.append(v)
    return out


def census_sample(views, first, outdir):
    """Every S07 non-focal view with |d| > 0.25 ms not already in the first sample, coded from 101."""
    done = {r["key"] for r in csv.DictReader(open(Path(first) / "key.csv", newline=""))}
    todo = sorted((v for v in _large_s07_nonfocal(views) if v["key"] not in done), key=lambda v: v["key"])
    random.Random(20261222).shuffle(todo)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "cases.csv", "w") as f:
        f.write("case,key\n")
        for i, v in enumerate(todo, 101):
            f.write(f"{i},{v['key']}\n")
    with open(out / "key.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("case", "key", "source", "focal", "size", "conf", "audio", "table"))
        for i, v in enumerate(todo, 101):
            w.writerow((i, v["key"], "S07", "0", "large", v["conf"], f"{float(v['ipi']):.4f}",
                        f"{float(v['table_ipi']):.4f}"))
    print(f"{len(todo)} census cases")


def census(views, first, outdir):
    """Score the census with the frozen rules and re-estimate the S07 non-focal error rates on this join."""
    keep = {v["key"] for v in _large_s07_nonfocal(views)}
    res = []
    out = Path(outdir)
    reads = {r["case"]: r["reading"] for r in csv.DictReader(open(out / "readings.csv", newline=""))}
    for k in csv.DictReader(open(out / "key.csv", newline="")):
        res.append((k, reads[k["case"]]))
    fr = {r["case"]: r["reading"] for r in csv.DictReader(open(Path(first) / "readings.csv", newline=""))}
    small = []
    for k in csv.DictReader(open(Path(first) / "key.csv", newline="")):
        if k["source"] == "S07" and k["focal"] == "0":
            if k["key"] in keep:
                res.append((k, fr[k["case"]]))
            elif k["size"] == "small":
                small.append((k, fr[k["case"]]))
    if len(res) != len(keep):
        raise SystemExit("census does not cover the stratum")

    def tally(group, label):
        c, kinds = Counter(), Counter()
        for k, reading in group:
            rng = parse_reading(reading)
            a, t = float(k["audio"]), float(k["table"])
            v = verdict(rng, a, t)
            c[v] += 1
            c[f"{v} | {k['conf']}"] += 1
            if v in ("table wrong", "both wrong"):
                kinds["table " + kind((rng[0] + rng[1]) / 2, t)] += 1
            if v in ("audio wrong", "both wrong"):
                kinds["audio " + kind((rng[0] + rng[1]) / 2, a)] += 1
        print(f"  {label}: {len(group)} views; " + ", ".join(f"{x} {c[x]}" for x in
              ("table wrong", "audio wrong", "both wrong", "both right", "ambiguous")))
        print(f"    confident audio: right among decisive {c['table wrong | confident']}/"
              f"{c['table wrong | confident'] + c['audio wrong | confident']}; error kinds {dict(sorted(kinds.items()))}")
        return c

    print("## Census of S07 non-focal views with |d| > 0.25 ms (first-sample cases included)")
    big = tally(res, "large stratum")
    sm = tally(small, "small stratum (first sample)")
    pop = Counter()
    for v in csv.DictReader(open(views, newline="")):
        if v["source"] == "S07" and v["focal"] == "0" and v["ipi"] and v["table_ipi"]:
            d = abs(float(v["ipi"]) - float(v["table_ipi"]))
            pop["agree" if d <= 0.10 else "small" if d <= 0.25 else "large"] += 1
    total = sum(pop.values())
    print(f"\n## S07 non-focal error rates on this join ({total} views with both values: {dict(pop)})")
    for side, wrong in (("table", ("table wrong", "both wrong")), ("audio", ("audio wrong", "both wrong"))):
        est = lo = hi = 0.0
        for c, n in ((big, pop["large"]), (sm, pop["small"])):
            m = sum(c[x] for x in ("table wrong", "audio wrong", "both wrong", "both right"))
            k = sum(c[x] for x in wrong)
            l_, h_ = wilson(k, m)
            est += n / total * k / m
            lo += n / total * l_
            hi += n / total * h_
        print(f"  {side}: {est:.1%} (stratum Wilson bounds {lo:.1%}-{hi:.1%})")


def clipping(views):
    """Added in review: share of located clicks flagged as clipped, per tag and role (needs clicks.csv beside views.csv)."""
    info = {v["key"]: v for v in csv.DictReader(open(views, newline=""))}
    tally = defaultdict(lambda: [0, 0, set(), set()])   # clicks, clipped, views, views with a clipped click
    for c in csv.DictReader(open(Path(views).with_name("clicks.csv"), newline="")):
        v = info.get(c["key"])
        if v is None or c["clipped"] == "":
            continue
        t = tally[(v["source"], v["tag"], v["focal"] or "-")]
        t[0] += 1
        t[1] += c["clipped"] == "1"
        t[2].add(c["key"])
        if c["clipped"] == "1":
            t[3].add(c["key"])
    print("## Clipped clicks (|x| >= 0.995 of full scale or a flat top), located clicks only")
    print("source tag     focal  clicks  clipped  share   views  with a clipped click")
    for (src, tag, f), (n, k, vs, vk) in sorted(tally.items()):
        print(f"{src:6s} {tag:8s} {f:5s} {n:7d} {k:8d} {k / n:6.1%} {len(vs):7d} {len(vk):6d} ({len(vk) / len(vs):.1%})")


if __name__ == "__main__":
    cmd, views = sys.argv[1], sys.argv[2]
    if cmd == "clipping":
        clipping(views)
    if cmd == "census-sample":
        census_sample(views, sys.argv[3], sys.argv[4])
    elif cmd == "census":
        census(views, sys.argv[3], sys.argv[4])
    if cmd == "compare":
        compare(views)
    elif cmd == "sample":
        sample(views, sys.argv[3])
    elif cmd == "score":
        score(views, sys.argv[3])
