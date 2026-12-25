"""POST HOC, after the frozen score in w04_remote.py. Not part of the plan.

Usage: python3 -I experiments/w04_remote_posthoc.py REMOTE_DIR [DOMINICA_CODAS_CSV]

Row locators (file:row) are 0-based xlrd row indices; spreadsheet row = index + 1.

Sections 1-4 were run after the frozen score:
1. Every sharp row: all gaps, and every other row in the same file whose
   span overlaps it, with the time of that row's clicks relative to the
   sharp row's first click.
2. Reach-seven by opening class and overlap, all eligible rows.
3. Raw sharp and mild counts per recording key with a sharp row.
4. Reach-seven by overlap, all kept rows.

Sections 5-7 were added after a self-review:
5. Matched cases grouped by shared mild peers.
6. Click counts of eligible rows by class.
7. Cutoff sweep (exploratory).

Sections 8-13 were added after an independent review. None changes the
frozen verdict, and none is a test:
8. Date-key sensitivity: peers matched within March 2023 dates taken from
   theories/current/coda-sonar.md (T-126), with the undated 203 files kept
   as their own key, put on 13 March or put on 10 March; the two
   cross-key duplicate views with their gaps and dates.
9. The cutoff sweep of section 7 with the frozen verdict at each cutoff,
   and what changes for the matched cases at 0.40.
10. Click counts of all kept rows, the longest row per file and, if the
    S01 DominicaCodas.csv path is given, its click counts.
11. Later gaps (4 onward) of every eligible row reaching seven.
12. S2 matched cases (one peer group), and the frozen rule without rows
    that have any later gap under 70 ms (cutoff chosen after section 11).
13. Base rate of reaching seven among kept rows with at least 5 clicks,
    and one-sided 95% Wilson bounds for O/n (illustration only).

Sections 14-17 were added after a second independent review (same rules):
14. The 0.40 and 0.50 cutoffs with date keys (203 files as their own key),
    and which keys the matched cases come from.
15. The section 13 base rate split by eligibility, and the eligible-mild
    rate on the keys with matched cases.
16. Duplicate views by kind: same sheet (same start or offset), cross-key.
17. Time grid of all click times, rows that a third gap of exactly 160 ms
    would make eligible, and the score if they were counted.

Sections 8-17 reuse the scorer's functions (opening, peers_for, analyse,
score). They have no separate recount in this repository.
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w04_remote as w  # noqa: E402

rows, _, _ = w.build(sys.argv[1])
by_file = {}
for r in rows:
    by_file.setdefault(r["file"], []).append(r)

print("1. sharp rows (gaps in ms; overlapping rows as click times relative to its first click)")
for r in rows:
    if w.opening(r) != "sharp":
        continue
    g = " ".join(f"{x * 1000:.0f}" for x in r["gaps"])
    print(f"  {r['file']}:{r['row']} n={r['n']} gaps [{g}] overlap={r['overlap']}")
    t0 = r["start"]
    own = [t0]
    for x in r["gaps"]:
        own.append(own[-1] + x)
    print("     own clicks  " + " ".join(f"{(t - t0) * 1000:.0f}" for t in own))
    for o in by_file[r["file"]]:
        if o is not r and o["start"] < r["end"] and r["start"] < o["end"]:
            ts = [o["start"]]
            for x in o["gaps"]:
                ts.append(ts[-1] + x)
            print(f"     {o['file']}:{o['row']} n={o['n']} " + " ".join(f"{(t - t0) * 1000:.0f}" for t in ts))

print("2. reach seven by class and overlap (eligible rows)")
c = Counter()
for r in rows:
    k = w.opening(r)
    if k:
        c[k, r["overlap"], r["n"] >= 7] += 1
for k in ("sharp", "mild"):
    for ov in (False, True):
        print(f"  {k:5s} overlap={ov!s:5s}: {c[k, ov, True]}/{c[k, ov, True] + c[k, ov, False]} reached seven")
print("3. per recording key with a sharp row: sharp sevens/sharp, mild sevens/mild (raw, unmatched)")
keys = sorted({w.key_of(r["file"]) for r in rows if w.opening(r) == "sharp"})
for k in keys:
    sh = [r for r in rows if w.key_of(r["file"]) == k and w.opening(r) == "sharp"]
    mi = [r for r in rows if w.key_of(r["file"]) == k and w.opening(r) == "mild"]
    print(f"  {k}: sharp {sum(r['n'] >= 7 for r in sh)}/{len(sh)}, mild {sum(r['n'] >= 7 for r in mi)}/{len(mi)}")
print("4. all kept rows, eligible or not")
allc = Counter((r["overlap"], r["n"] >= 7) for r in rows)
for ov in (False, True):
    print(f"  all rows overlap={ov!s:5s}: {allc[ov, True]}/{allc[ov, True] + allc[ov, False]} reached seven")

# Sections 5-7 were added after the self-review (post hoc). Sections 1-4 are unchanged.
print("5. matched cases grouped by shared peers (connected groups)")
_, cases = w.analyse(rows)
matched = [c for c in cases if c["peers"]]
parent = list(range(len(matched)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for i, a in enumerate(matched):
    for j in range(i):
        if {id(p) for p in a["peers"]} & {id(p) for p in matched[j]["peers"]}:
            parent[find(i)] = find(j)
comps = {}
for i, c in enumerate(matched):
    comps.setdefault(find(i), []).append(c)
peers_all = {id(p): p for c in matched for p in c["peers"]}
print(f"  {len(matched)} matched cases, {len(peers_all)} distinct mild peers, {len(comps)} connected groups")
for members in comps.values():
    ids = ", ".join(f"{c['case']['file']}:{c['case']['row']}" for c in members)
    peers = {id(p): p for c in members for p in c["peers"]}
    pl = ", ".join(f"{p['file']}:{p['row']}={p['n']}" for p in peers.values())
    print(f"  [{ids}] sevens {sum(c['case']['n'] >= 7 for c in members)}/{len(members)}; peers {pl}")

print("6. click counts of eligible rows by class")
for k in ("sharp", "mild"):
    cnt = Counter(r["n"] for r in rows if w.opening(r) == k)
    print(f"  {k}: " + ", ".join(f"{n} clicks x{cnt[n]}" for n in sorted(cnt)))

print("7. sharp cutoff sweep (exploratory; the frozen cutoff is 1/3)")
for cut in (0.25, 0.30, 1 / 3, 0.40, 0.50):
    w.SHARP = cut
    _, cs = w.analyse(rows)
    sh = [c["case"] for c in cs]
    m = [c for c in cs if c["peers"]]
    O = sum(c["case"]["n"] >= 7 for c in m)
    E = sum(sum(p["n"] >= 7 for p in c["peers"]) / len(c["peers"]) for c in m)
    print(f"  cutoff {cut:.3f}: sharp {sum(r['n'] >= 7 for r in sh)}/{len(sh)}, matched {O}/{len(m)} vs {E:.2f}")
w.SHARP = 1 / 3

# Sections 8-13 were added after an independent review (post hoc). Sections 1-7
# and their output are unchanged. Nothing below changes the frozen verdict.
import csv  # noqa: E402
import hashlib  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402

# March 2023 dates of 12 S62R files, as listed on theories/current/coda-sonar.md
# (T-126, joined with S120). Not in the sheets themselves.
T126 = {"070": "03-01", "086": "03-02", "104": "03-03", "109": "03-04", "116": "03-04",
        "157": "03-07", "184": "03-10", "192": "03-10", "205": "03-13", "221": "03-13",
        "225": "03-13", "232": "03-15"}
# Inferred from numbering (it runs in date order in T126): numbered between
# two files of the same date. 203, 203b and 203c fall between 10 and 13 March.
INFERRED = {"190": "03-10", "213": "03-13", "222": "03-13", "223": "03-13", "224": "03-13"}


def analyse_by(keyf, keep=lambda r: True, op=None):
    """w.analyse with any grouping key: same eligibility, peers and order.
    op replaces w.opening (used only in section 17)."""
    op = op or w.opening
    groups = {}
    for r in rows:
        if keep(r) and op(r):
            groups.setdefault(keyf(r["file"]), {"sharp": [], "mild": []})[op(r)].append(r)
    out = []
    for key in sorted(groups):
        for c in groups[key]["sharp"]:
            out.append(dict(key=key, case=c, peers=w.peers_for(c, groups[key]["mild"])))
    return out


def date_key(f, amb):
    m = re.fullmatch(r"CETI23-(\d+)[a-z]?", f)
    num = m.group(1) if m else None
    if num in T126:
        return "2023-" + T126[num]
    if num in INFERRED:
        return "2023-" + INFERRED[num]
    if num == "203" and amb:
        return "2023-" + amb
    return w.key_of(f)


def loc(r):
    return f"{r['file']}:{r['row']}"


print("8. date-key sensitivity (post hoc after independent review)")
print("  dates from T-126: " + ", ".join(f"{k} {v}" for k, v in T126.items()))
print("  inferred from numbering: " + ", ".join(f"{k} {v}" for k, v in INFERRED.items())
      + "; 203/203b/203c between 03-10 and 03-13")
for label, amb in (("203 files as their own key", None), ("203 files on 13 March", "03-13"),
                   ("203 files on 10 March", "03-10")):
    cs = analyse_by(lambda f, amb=amb: date_key(f, amb))
    w.score(cs, f"  {label}")
    for c in cs:
        ps = ", ".join(f"{loc(p)}={p['n']}" for p in c["peers"]) or "no peer"
        print(f"    {loc(c['case'])} n={c['case']['n']} key {c['key']}: peers {ps}")
_, dropped, _ = w.build(sys.argv[1])
cross = [(a, b) for a, b in dropped if w.key_of(a.split(":")[0]) != w.key_of(b.split(":")[0])]
times = {f"{f}:{i}": t for f, i, t in w.read_rows(sys.argv[1])}
for a, b in cross:
    ga, gb = ([round((y - x) * 1000) for x, y in zip(times[k], times[k][1:])] for k in (a, b))
    print(f"  cross-key duplicate view {a} ({date_key(a.split(':')[0], None)}) gaps {ga} "
          f"of {b} ({date_key(b.split(':')[0], None)}) gaps {gb}")
mild_all = [r for r in rows if w.opening(r) == "mild"]
for r in rows:
    if w.opening(r) == "sharp" and w.key_of(r["file"]) == "CETI23-104":
        near = [m for m in mild_all
                if all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(r["gaps"][:2], m["gaps"][:2]))]
        print(f"  {loc(r)}: files with a mild row within x1.15 in any file: "
              + ", ".join(sorted({m['file'] for m in near})))

print("9. cutoff sweep with the frozen verdict at each cutoff (exploratory)")
for cut in (0.25, 0.30, 1 / 3, 0.40, 0.50):
    w.SHARP = cut
    _, cs = w.analyse(rows)
    w.score(cs, f"  cutoff {cut:.3f}")
w.SHARP = 0.40
_, cs40 = w.analyse(rows)
w.SHARP = 1 / 3
_, cs33 = w.analyse(rows)
print("  matched cases at 1/3 and their peers at 0.40 (ratio = gap 3 / mean of gaps 1-2):")


def ratio(r):
    return r["gaps"][2] / ((r["gaps"][0] + r["gaps"][1]) / 2)


for c in cs33:
    if not c["peers"]:
        continue
    turned = ", ".join(f"{loc(p)} ({ratio(p):.3f})" for p in c["peers"] if ratio(p) < 0.40) or "none"
    new = next(d for d in cs40 if d["case"] is c["case"])
    now = ", ".join(f"{loc(p)}={p['n']}" for p in new["peers"]) or "none"
    print(f"    {loc(c['case'])} n={c['case']['n']}: peers sharp at 0.40: {turned}; peers at 0.40: {now}")
print("  matched cases at 0.40: " + ", ".join(f"{loc(c['case'])}={c['case']['n']}" for c in cs40 if c["peers"]))

print("10. click counts of all kept rows and longest row per file")
cnt = Counter(r["n"] for r in rows)
print("  kept rows: " + ", ".join(f"{n} clicks x{cnt[n]}" for n in range(min(cnt), max(cnt) + 1)))
longest = {}
for r in rows:
    longest[r["file"]] = max(longest.get(r["file"], 0), r["n"])
has7 = {r["file"] for r in rows if r["n"] == 7}
print(f"  files {len(longest)}: with a 7-click row {len(has7)}; 7 is the longest row in "
      f"{sum(v == 7 for v in longest.values())}; longer rows in "
      + ", ".join(f"{f} ({v})" for f, v in sorted(longest.items()) if v > 7)
      + f"; no row of 7 or more in {sum(v < 7 for v in longest.values())}")
if len(sys.argv) > 2:
    S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"  # SOURCES.md S01
    raw = Path(sys.argv[2]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != S01_SHA:
        raise SystemExit("DominicaCodas.csv differs from the S01 checksum in SOURCES.md")
    recs = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    dc = Counter(int(x["nClicks"]) for x in recs)
    years = sorted({x["Date"][-4:] for x in recs})
    print(f"  S01 DominicaCodas.csv ({len(recs)} codas, {years[0]}-{years[-1]}): "
          + ", ".join(f"{n} clicks x{dc[n]}" for n in sorted(dc)))
else:
    print("  (give the S01 DominicaCodas.csv path as a second argument for its click counts)")

print("11. later gaps of eligible rows reaching seven (ms)")
_, cs33 = w.analyse(rows)
matched_ids = {id(c["case"]) for c in cs33 if c["peers"]}
kinds = Counter()
for r in rows:
    k = w.opening(r)
    if not k or r["n"] < 7:
        continue
    later = r["gaps"][3:]
    shape = "regular" if max(later) / min(later) <= 2 else "irregular"
    kinds[k, shape] += 1
    print(f"  {k:5s} {loc(r)} n={r['n']} gaps 1-2 [{r['gaps'][0] * 1000:.0f} {r['gaps'][1] * 1000:.0f}] "
          f"later [{' '.join(f'{x * 1000:.0f}' for x in later)}] min {min(later) * 1000:.0f} "
          f"max/min {max(later) / min(later):.2f} {shape}{' matched' if id(r) in matched_ids else ''}")
print("  regular = later gaps within x2 of each other: "
      + ", ".join(f"{k} {s} {kinds[k, s]}" for k in ("sharp", "mild") for s in ("regular", "irregular")))

print("12. exclusions: S2 matched cases, and the frozen rule without later gaps under 70 ms")
_, cs = w.analyse(rows, keep=lambda r: not r["overlap"])
for c in cs:
    if c["peers"]:
        print(f"  S2 matched {loc(c['case'])} n={c['case']['n']}: peers "
              + ", ".join(f"{loc(p)}={p['n']}" for p in c["peers"]))
print("  70 ms cutoff chosen after seeing section 11:")


def no_short(r):
    return all(x >= 0.070 for x in r["gaps"][3:])


gone = [r for r in rows if w.opening(r) and not no_short(r)]
print(f"  eligible rows removed: sharp {sum(w.opening(r) == 'sharp' for r in gone)}, "
      f"mild {sum(w.opening(r) == 'mild' for r in gone)}: " + ", ".join(loc(r) for r in gone))
_, cs = w.analyse(rows, keep=no_short)
w.score(cs, "  without later gaps < 70 ms")
for c in cs:
    ps = ", ".join(f"{loc(p)}={p['n']}" for p in c["peers"]) or "no peer"
    print(f"    {loc(c['case'])} n={c['case']['n']}: peers {ps}")

print("13. base rate and one-sided 95% Wilson bounds (illustration only, not a test)")
five = [r for r in rows if r["n"] >= 5]
print(f"  kept rows with >=5 clicks reaching seven: {sum(r['n'] >= 7 for r in five)}/{len(five)} "
      f"= {sum(r['n'] >= 7 for r in five) / len(five):.3f}")
for k in ("CETI23-203", "CETI23-223"):
    f5 = [r for r in five if w.key_of(r["file"]) == k]
    print(f"    {k}: {sum(r['n'] >= 7 for r in f5)}/{len(f5)} = {sum(r['n'] >= 7 for r in f5) / len(f5):.3f}")


def wilson(o, n, z=1.6449):
    p = o / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


for cut in (1 / 3, 0.40, 0.50):
    w.SHARP = cut
    _, cs = w.analyse(rows)
    m = [c for c in cs if c["peers"]]
    o, n = sum(c["case"]["n"] >= 7 for c in m), len(m)
    lo, hi = wilson(o, n)
    print(f"  cutoff {cut:.3f}: O/n {o}/{n} = {o / n:.3f}, one-sided 95% bounds {lo:.3f} (lower), {hi:.3f} (upper)")
w.SHARP = 1 / 3

# Sections 14-17 were added after a second independent review (post hoc).
# Sections 1-13 and their output are unchanged. Nothing below changes the verdict.
print("14. cutoffs 0.40 and 0.50 with date keys (203 files as their own key; exploratory)")
for cut in (0.40, 0.50):
    w.SHARP = cut
    _, cs = w.analyse(rows)
    print(f"  cutoff {cut:.2f} recording keys, matched cases per key: "
          + ", ".join(f"{k} {v}" for k, v in sorted(Counter(c["key"] for c in cs if c["peers"]).items())))
    cs = analyse_by(lambda f: date_key(f, None))
    w.score(cs, f"  cutoff {cut:.2f} date keys")
    print("    matched cases per key: "
          + ", ".join(f"{k} {v}" for k, v in sorted(Counter(c["key"] for c in cs if c["peers"]).items()))
          + "; reaching seven: " + ", ".join(f"{loc(c['case'])} ({c['key']})" for c in cs
                                             if c["peers"] and c["case"]["n"] >= 7))
w.SHARP = 1 / 3

print("15. section 13 base rate split by eligibility (illustration only)")
five = [r for r in rows if r["n"] >= 5]
for label, sel in (("sharp", lambda r: w.opening(r) == "sharp"), ("mild", lambda r: w.opening(r) == "mild"),
                   ("not eligible", lambda r: w.opening(r) is None)):
    x = [r for r in five if sel(r)]
    print(f"  kept rows with >=5 clicks, {label}: {sum(r['n'] >= 7 for r in x)}/{len(x)} reach seven")
for k in ("2023-03-13", "CETI23-203"):
    x = [r for r in rows if w.opening(r) == "mild" and date_key(r["file"], None) == k]
    print(f"  eligible mild rows reaching seven on key {k}: {sum(r['n'] >= 7 for r in x)}/{len(x)}")

print("16. duplicate views by kind")
times = {f"{f}:{i}": t for f, i, t in w.read_rows(sys.argv[1])}
kinds = Counter()
offsets = []
for a, b in dropped:
    fa, fb = a.split(":")[0], b.split(":")[0]
    if fa == fb:
        off = (times[a][0] - times[b][0]) * 1000
        if abs(off) < 10:
            kinds["same sheet, same start (< 10 ms)"] += 1
        else:
            kinds["same sheet, start offset"] += 1
            offsets.append(f"{a} of {b} {off:+.0f} ms")
    elif w.key_of(fa) == w.key_of(fb):
        kinds["other sheet, same key"] += 1
    else:
        kinds["other key"] += 1
print("  " + ", ".join(f"{k}: {v}" for k, v in kinds.items()))
print("  offsets: " + ", ".join(offsets))

print("17. time grid and eligibility boundaries")
allt = [x for t in times.values() for x in t]
print(f"  click times {len(allt)}, not on a 1 ms grid: {sum(abs(x * 1000 - round(x * 1000)) > 1e-6 for x in allt)}")


def opening_le(r):
    g = r["gaps"]
    if len(g) < 3 or g[0] < .220 or g[1] < .220 or not (.015 <= g[2] <= .160):
        return None
    return "sharp" if g[2] / ((g[0] + g[1]) / 2) < w.SHARP else "mild"


added = [r for r in rows if opening_le(r) and not w.opening(r)]
print(f"  rows eligible only if gap 3 = 160 ms counted (frozen rule: < 160 ms): {len(added)}, all "
      + "/".join(sorted({opening_le(r) for r in added})) + ": " + ", ".join(loc(r) for r in added))
frozen_peers = {id(c["case"]): [id(p) for p in c["peers"]] for c in w.analyse(rows)[1]}
cs = analyse_by(w.key_of, op=opening_le)
w.score(cs, "  gap 3 <= 160 ms (not the frozen rule)")
for c in cs:
    if [id(p) for p in c["peers"]] != frozen_peers[id(c["case"])]:
        ps = ", ".join(f"{loc(p)}={p['n']}" for p in c["peers"])
        print(f"    {loc(c['case'])} n={c['case']['n']}: peers {ps}")
