"""POST HOC second count, added 26 December 2026. Covers what check.py leaves out: review.txt and limits.txt.

Usage: python3 -I recount.py --data PATH/TO/dswp-2014-2016-retagged-maor-2025.csv --out recount.txt
Written after limits.py by the same agent, so not blind to it. It imports nothing from this folder, selects cases by
time and not by position, gets the limits from the subsets themselves, and looks up each of its lines in the files.
"""
import argparse, csv, itertools, math, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--out", required=True)
arg = ap.parse_args()
SAVED = {n: (HERE / n).read_text(encoding="utf-8") for n in ("review.txt", "limits.txt")}
LINES = ["POST HOC second count of review.txt and limits.txt"]


def tell(name, text):
    LINES.append(f"[{'in' if text in SAVED[name] else 'NOT in'} {name}] {text}")
    print(LINES[-1])


R = []
for r in csv.DictReader(open(arg.data, encoding="utf-8", newline="")):
    day, month, year = r["Date"].split("-")
    month = {"\u05de\u05e8\u05e5": 3, "\u05de\u05d0\u05d9": 5}.get(month) or int(month)
    gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, min(int(r["nClicks"]), 41)))
    R.append(dict(tag=r["Tag"], rec=r["REC"], a=float(r["TsTo"]), z=float(r["TsTo"]) + float(r["Duration"]), own=r["Focal"],
                  kind=r["guy_coda_type"], tree=r["decision_tree_coda_type"], n=r["nClicks"], gaps=gaps,
                  date=f"{year}-{month:02d}-{int(day):02d}", idn=r["IDN"]))
MINE = [r for r in R if r["own"] == "1.0"]
OTHER = [r for r in R if r["own"] == "0.0"]


def twin(a, b):
    return a["n"] == b["n"] and max((abs(x - y) for x, y in zip(a["gaps"], b["gaps"])), default=0) <= .002


def select(col):
    got = []
    for t in MINE:
        before = [r for r in R if r["rec"] == t["rec"] and r["a"] < t["a"]]
        last = max(before, key=lambda r: r["a"], default=None)
        past = sorted((r for r in before if r["own"] == "1.0"), key=lambda r: r["a"])[-5:]
        if last is None or last["own"] != "0.0" or not 0 <= t["a"] - last["z"] <= 10 or len(past) < 2:
            continue
        known = {r[col] for r in past}
        if last[col] in known:
            continue
        minute = [r[col] for r in before if r["own"] == "0.0" and t["a"] - r["a"] <= 60 and r[col] not in known]
        got.append(dict(t=t, last=last, past=past, known=known, kinds=set(minute) | {last[col]}, minute=minute, col=col))
    return got


def tail(ps, m):
    """Chance of m or more, from the generating function at the roots of unity."""
    k = len(ps) + 1
    pmf = []
    for j in range(k):
        s = 0
        for h in range(k):
            w = complex(math.cos(2 * math.pi * h / k), math.sin(2 * math.pi * h / k))
            f = 1
            for p in ps:
                f *= 1 - p + p * w
            s += f * w ** -j
        pmf.append((s / k).real)
    return sum(pmf[m:])


def chances(c):
    return 1 / len(c["kinds"]) if c["t"][c["col"]] in c["kinds"] else 0


def table(label, cs):
    inf = [c for c in cs if len(c["kinds"]) > 1]
    hit = [c["t"][c["col"]] == c["last"][c["col"]] for c in inf]
    new = [c for c in cs if c["t"][c["col"]] not in c["known"]]
    ps = [chances(c) for c in inf]
    tell("limits.txt", f"{label}: foreign cues {len(cs)}, taken up {sum(c['t'][c['col']] == c['last'][c['col']] for c in cs)}; "
         f"wearer moved to a type outside its last five {len(new)} (informative {sum(c in inf for c in new)}), stayed {len(cs) - len(new)}; informative N={len(inf)} on "
         f"{len({c['t']['date'] for c in inf})} dates, M={sum(hit)}, E={sum(ps):.3f}, p={tail(ps, sum(hit)):.4f}, "
         f"type in the set {sum(p > 0 for p in ps)}")


base = select("kind")
inf = [c for c in base if len(c["kinds"]) > 1]
new = [c for c in base if c["t"]["kind"] not in c["known"]]
into = [c for c in inf if c["t"]["kind"] in c["kinds"]]
up = [c for c in base if c["t"]["kind"] == c["last"]["kind"]]
tell("review.txt", f"informative targets {len(inf)}; target type inside the candidate set S: {len(into)};")
tell("review.txt", f"informative targets whose type is neither the cue's nor any decoy's: {len(inf) - len(into)}")
tell("review.txt", f"foreign-cue targets {len(base)}; wearer's next type new (not in its last 5): {len(new)}; "
     f"of these, the cue's type: {sum(c in up for c in new)}")
alt = []
for t in MINE:
    past = sorted((r for r in MINE if r["rec"] == t["rec"] and r["a"] < t["a"]), key=lambda r: r["a"])[-5:]
    after = sorted((r for r in OTHER if r["rec"] == t["rec"] and t["z"] <= r["a"] <= t["z"] + 60
                    and r["kind"] not in {p["kind"] for p in past}), key=lambda r: r["a"])
    if len(past) >= 2 and after and after[0]["a"] <= t["z"] + 10 and len({r["kind"] for r in after}) > 1:
        alt.append((t["date"], t["kind"] == after[0]["kind"], {r["kind"] for r in after}, t["kind"]))
ps = [1 / len(k) if own in k else 0 for _, _, k, own in alt]
hits = sum(x for _, x, _, _ in alt)
tell("review.txt", f"N={len(alt)} informative on {len({d for d, *_ in alt})} dates; adoptions M={hits}; expected E={sum(ps):.3f}; "
     f"M-E={hits - sum(ps):+.3f}; exact one-sided p={tail(ps, hits):.4f}")

WORN = {}
for line in (HERE.parent / "behaviour-labels" / "deployments.csv").read_text().splitlines()[1:]:
    name, start, stop = line.split(",")[:3]
    WORN["20" + name[2:4] + "sw" + name[5:]] = float(start), float(stop)


def loose(r):
    start, stop = WORN[r["date"][:4] + r["tag"]]
    return not (start <= r["a"] and r["z"] <= stop)


def shared(r):
    return any(w["date"] == r["date"] and w["tag"] != r["tag"] and twin(w, r) for w in MINE)


def echo(c):
    return any(w["tag"] == c["last"]["tag"] and w["date"] == c["last"]["date"] and abs(w["a"] - c["last"]["a"]) <= 2
               and twin(w, c["last"]) for w in MINE)


on = [c for c in base if not any(map(loose, [c["t"], c["last"], *c["past"]]))]
once = [c for c in on if not shared(c["t"])]
clean = [c for c in once if not any(map(shared, c["past"])) and not echo(c)]
table("as scored", base)
table("without tag-off cases", on)
table("without tag-off cases and targets credited twice", once)
table("also without a history coda credited twice or a cue that copies a wearer row", clean)
table("labels of decision_tree_coda_type", select("tree"))
ps = [c["minute"].count(c["t"]["kind"]) / len(c["minute"]) for c in inf]
tell("limits.txt", f"each foreign coda of the minute, not each type, is equally likely to come last: E={sum(ps):.3f}, "
     f"p={tail(ps, sum(c in up for c in inf)):.4f}")

nine = sum(c["t"]["kind"] in c["kinds"] for c in base)
tell("limits.txt", f"the latest or an earlier one: {nine} of {len(base)}")

# connected groups by repeated merging
clusters = []
for tag in {r["tag"] for r in R}:
    keys = {r["date"] for r in R if r["tag"] == tag} | {r["idn"] for r in MINE if r["tag"] == tag and r["idn"] not in ("0", "9999")}
    touch = [c for c in clusters if c[1] & keys]
    clusters = [c for c in clusters if c not in touch] + [({tag}.union(*(c[0] for c in touch)), keys.union(*(c[1] for c in touch)))]


def cluster(c):
    return next(i for i, g in enumerate(clusters) if c["t"]["tag"] in g[0])


def few(sizes, k, q):
    """Chance that the copying units hold at most k cases: sum over the sets of units that fit."""
    small = [s for s in sizes if s <= k]
    total = 0
    for m in range(k + 1):
        ways = sum(sum(pick) <= k for pick in itertools.combinations(small, m))
        total += ways * q ** m * (1 - q) ** (len(sizes) - m)
    return total


def top(sizes, k):
    grid = [i / 20000 for i in range(20001)]
    lo, hi = 0, 20000
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if few(sizes, k, grid[mid]) > .05 else (lo, mid)
    return 100 * grid[hi]


for label, cs in (("as scored", base), ("tag-off cases and double credits removed", clean)):
    for what, part in (("informative cases", [c for c in cs if len(c["kinds"]) > 1]), ("all foreign cues", cs)):
        k = sum(c in up for c in part)
        tell("limits.txt", f"{label}, {what}: {k} of {len(part)}")
        for unit, key in (("excerpt (REC)", lambda c: c["t"]["rec"]), ("tag", lambda c: c["t"]["tag"]), ("connected group", cluster)):
            names = [key(c) for c in part]
            sizes = [names.count(n) for n in set(names)]
            tell("limits.txt", f"one decision per {unit} ({len(sizes)}): chance of so few at a rate of 10% {few(sizes, k, .1):.4f}, at 20% "
                 f"{few(sizes, k, .2):.4f}, at 30% {few(sizes, k, .3):.4f}; one-sided 95% upper limit {top(sizes, k):.1f}%")
        n = len(part)
        low = [sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k + 1)) for q in (.1, .2, .3)]
        found = re.search(rf"{re.escape(label)}, {what}: {k} of {n}\n  one decision per case.*limit ([\d.]+)%", SAVED["limits.txt"])
        q = float(found[1]) / 100
        edge = [sum(math.comb(n, i) * v ** i * (1 - v) ** (n - i) for i in range(k + 1)) for v in (q - .0006, q + .0006)]
        assert edge[0] > .05 > edge[1]
        tell("limits.txt", f"one decision per case ({n}): chance of so few at a rate of 10% {low[0]:.4f}, at 20% {low[1]:.4f}, "
             f"at 30% {low[2]:.4f}; one-sided 95% upper limit {100 * q:.1f}%")

# T-1443's selection: consecutive wearer codas of one tag, 1 to 20 s apart, with a finished coda between
old = set()
for tag in {r["tag"] for r in R} - {"sw133b", "sw114a"}:
    own = sorted((r for r in MINE if r["tag"] == tag), key=lambda r: r["a"])
    rest = [r for r in OTHER if r["tag"] == tag]
    for p, x in zip(own, own[1:]):
        if 1 <= x["a"] - p["z"] <= 20 and any(p["z"] < o["a"] and o["z"] <= x["a"] - .5 for o in rest) \
                and not any(o["a"] < x["a"] and o["z"] > x["a"] - .5 for o in rest):
            old.add((tag, x["a"]))
both = [c for c in base if (c["t"]["tag"], c["t"]["a"]) in old]
tell("limits.txt", f"wearer codas scored in both: {len(both)} of {len(base)} foreign-cue cases, "
     f"{sum(c in inf for c in both)} of {len(inf)} informative")
LINES.append(f"lines not found in the saved files: {sum(x.startswith('[NOT') for x in LINES)}. "
             "Not counted again: the power figures, the limits with one group left out, the row with decoys timed from the cue.")
print(LINES[-1])
pathlib.Path(arg.out).write_text("\n".join(LINES) + "\n", encoding="utf-8")
