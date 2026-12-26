"""Second program for the plan "When a tagged sperm whale calls as it comes up, does another whale leave the surface with it later?"
Written from the words of plan.md alone, without along.py or power.txt. Prints counts and probabilities only.
Two rules are not in the plan and were found from its counts and its table of chances, before any call was set against a joint departure. See "covered" and "boat_clock".

python3 -I -B second.py PHOTOGRAPHS CODAS DIVES DEPLOYMENTS [counts]      "counts" stops before any call is set against a joint departure
"""
import csv, datetime, html, re, sys, zipfile
from collections import defaultdict
from math import comb, exp

clock = lambda s: sum(int(x) * m for x, m in zip(s.split(":"), (3600, 60, 1)))
YEAR = {"106": 2014, "114": 2014, "119": 2014, "061": 2015, "078": 2015, "085": 2015, "090": 2015, "091": 2015, "097": 2015, "100": 2015, "133": 2016, "134": 2016}
ZERO = {"sw106a": "10:50:17", "sw106b": "14:25:14", "sw114a": "12:00:31", "sw114b": "13:11:59", "sw119a": "10:09:06", "sw119b": "10:40:15", "sw061b": "11:19:46",
        "sw078a": "8:47:19", "sw078b": "8:47:19", "sw078c": "8:47:19", "sw085a": "8:52:24", "sw090a": "8:54:07", "sw090b": "9:18:17", "sw091a": "9:33:56",
        "sw091b": "10:07:26", "sw097a": "11:56:33", "sw100a": "8:08:32", "sw100b": "8:54:24", "sw133a": "9:46:51", "sw133b": "9:46:51", "sw134a": "12:00:44"}
ZERO = {t: clock(s) + {"sw078b": 1224.22, "sw078c": 2466.84, "sw133b": 109.3}.get(t, 0) for t, s in ZERO.items()}   # copied from photo-departures/sizing.py
GAP = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}      # the other camera of these days reads early by so many seconds
CODES = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC"}
tail = lambda part: part in CODES or bool(re.search(r"NNF|ESCF|ESF|NN\dF|SLOWF", part))
day_of = lambda tag: (datetime.date(YEAR[tag[2:5]], 1, 1) + datetime.timedelta(int(tag[2:5]) - 1)).isoformat()

def photographs(path):
    """One dict per row of the sheet: day, second of the day, whale, body part, class, cluster."""
    z = zipfile.ZipFile(path); read = lambda name: z.read(name).decode("utf-8"); head = None
    text = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", read("xl/sharedStrings.xml"), re.S)]
    for row in re.findall(r"<row[^>]*?>(.*?)</row>", read("xl/worksheets/sheet1.xml"), re.S):
        cell = {}
        for column, kind, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            value = re.search(r"<v>([^<]*)</v>", body or "")
            cell.update({column: text[int(value[1])] if 't="s"' in kind else value[1]} if value else {})
        if head is None:
            head = cell
            continue
        r = {head[c]: v.strip() for c, v in cell.items() if c in head}; t = round(float(r["DateTime"]) * 86400)
        yield dict(day=(datetime.date(1899, 12, 30) + datetime.timedelta(t // 86400)).isoformat(), s=t % 86400, whale=r.get("IDN", ""),
                   part=r.get("Part", "").upper(), cls=r.get("Class", "").upper(), cluster=r.get("Cluster", ""))

def load(photos, codas, dives, deployments):
    P, calls, dive, wearer = defaultdict(list), defaultdict(list), defaultdict(list), {}
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        if r["Tag"] in ZERO:
            wearer.setdefault(r["Tag"], None); own = r["Focal"] not in ("", "0", "0.0")
            calls[day_of(r["Tag"])].append((ZERO[r["Tag"]] + float(r["TsTo"]), own, r["Tag"]))
            if own:
                wearer[r["Tag"]] = r["IDN"]
    on = {"sw" + r["tag"].split("_")[1]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(open(deployments))}
    for r in csv.DictReader(open(dives)):
        t = "sw" + r["tag"].split("_")[1]
        if t in wearer and on[t][0] <= float(r["start_s"]) <= on[t][1]:
            dive[t].append((ZERO[t] + float(r["start_s"]), ZERO[t] + float(r["end_s"]), float(r["max_depth_m"])))
    dive = {t: sorted(v) for t, v in dive.items()}; held = {t: ZERO[t] + on[t][0] for t in dive}      # held: second from which the tag is on the whale
    for r in photographs(photos):
        if r["day"] in {day_of(t) for t in wearer}:
            r["times"] = (r["s"], r["s"] + GAP[r["day"]]) if r["day"] in GAP else (r["s"],); P[r["day"]].append(r)
    return P, calls, dive, wearer, held

def cases(data, covered=600, boat_clock="sheet", boat=1800, stop=0, together=120, window="coming up", who="wearer", up="any dive", company="untagged"):
    """covered: the tag must be on the whale so many seconds before it came up. boat_clock: "sheet" takes the time as written, "either" both possible ones."""
    P, calls, dive, wearer, held = data; leave = defaultdict(list); found = []
    for t in dive:                                                    # every departure below 200 m after a minute or more at the surface
        for i, (start, _, depth) in enumerate(dive[t]):
            before = [e for s, e, m in dive[t][:i] if up == "any dive" or m > 200]
            if t != "sw133b" and depth > 200 and before and start - before[-1] >= 60 and before[-1] - covered >= held[t]:
                leave[day_of(t)].append((start, before[-1], t))
    for d in sorted(leave):
        groups, tagged = [], {w for t, w in wearer.items() if day_of(t) == d and w}
        for x in sorted(leave[d]):                                    # one case: up to two minutes after the first
            if not groups or x[0] - groups[-1][0][0] > 120:
                groups.append([])
            groups[-1].append(x)
        for g in groups:
            first, last_up, own = g[0][0], max(x[1] for x in g), {wearer[x[2]] for x in g}
            seen = lambda rows, a, b, clock="either": any(a <= s <= b for r in rows for s in (r["times"] if clock == "either" else (r["s"],)))
            tails = [r for r in P[d] if tail(r["part"])]; named = [r for r in P[d] if r["whale"].isdigit() and r["whale"] != "0"]
            if not (seen(P[d], first - boat, first - stop, boat_clock) or any(seen([r for r in tails if r["whale"] == wearer[t]], s - 20, s + 20) for s, _, t in g)):
                continue
            others = [r for r in named if r["whale"] not in tagged]
            beside = others if company == "untagged" else [r for r in named if r["whale"] not in own]
            a, b = {"coming up": (last_up - 600, last_up + 60), "before leaving": (first - 600, first), "at the surface": (last_up, first), "after leaving": (first, first + 600)}[window]
            found.append(dict(day=d, joint=seen([r for r in others if tail(r["part"]) and r["cls"] in ("A", "AA", "AC", "CA")], first - together, first + together),
                              call=any(a <= s <= b and (o or who == "any") for s, o, _ in calls[d]), company=seen(beside, first - 1800, first, boat_clock)))
    return found

def counts(C):
    """day: cases, joint, with a call. A day can tell something only if both joint and call vary on it."""
    T = {d: [sum(c["day"] == d for c in C)] + [sum(c[k] for c in C if c["day"] == d) for k in ("joint", "call")] for d in sorted({c["day"] for c in C})}
    tell = [n for n, j, k in T.values() if 0 < j < n and 0 < k < n]
    return T, "%d cases on %d days, %d joint, %d with a call. %d days with %d cases can tell" % (len(C), len(T), sum(c["joint"] for c in C), sum(c["call"] for c in C), len(tell), sum(tell))

def spread(T, odds=1.0):
    """Chance of each number of joint departures after a call, if each day's joint ones are dealt out among its departures at these odds."""
    total = [1.0]
    for n, j, k in T.values():
        ways = [comb(k, x) * comb(n - k, j - x) * odds ** x if 0 <= j - x <= n - k else 0 for x in range(min(j, k) + 1)]
        total = [sum(total[a] * ways[x - a] for a in range(len(total)) if 0 <= x - a < len(ways)) / sum(ways) for x in range(len(total) + len(ways) - 1)]
    return total

def fits(T, hit, upper):
    """The odds at which so many hits or more (or fewer) have a chance of 2.5%."""
    q = spread(T); least, most = next(x for x, v in enumerate(q) if v), len(q) - 1
    if hit == (most if upper else least):
        return float("inf") if upper else 0.0
    lo, hi = -20.0, 20.0
    for _ in range(100):
        mid = (lo + hi) / 2; q = spread(T, exp(mid)); high = sum(q[:hit + 1]) > .025 if upper else sum(q[hit:]) < .025
        lo, hi = (mid, hi) if high else (lo, mid)
    return exp(lo)

def score(C, apart=True):
    T = counts(C if apart else [dict(c, day="all") for c in C])[0]; q = spread(T); hit = sum(c["joint"] and c["call"] for c in C)
    return T, hit, sum(x * v for x, v in enumerate(q)), sum(q[hit:])

def row(name, C, apart=True):
    T, hit, mean, p = score(C, apart); j, k = sum(c["joint"] for c in C), sum(c["call"] for c in C)
    print(f"  {name:52s}{len(C):4d} cases {j:3d} joint {k:3d} with a call   {hit:2d} against {mean:4.1f}   p {p:.3f}   odds {fits(T, hit, False):.2f} to {fits(T, hit, True):.1f}")

def power(T, odds, limit):
    return sum(v for x, v in enumerate(spread(T, odds)) if sum(spread(T)[x:]) <= limit)

if __name__ == "__main__":
    data = load(*sys.argv[1:5]); C = cases(data); T, line = counts(C); near = [c for c in C if c["company"]]
    print("PLAN      67 cases on 12 days, 17 joint, 18 with a call. 6 days with 35 cases can tell\nTHIS      " + line)
    print("LITERAL   " + counts(cases(data, covered=0, boat_clock="either"))[1] + "   (without the two added rules)")
    print("\n".join("  day %2d: %2d cases, %2d joint, %2d with a call" % (i, *n) for i, n in enumerate(T.values(), 1)))
    print("Chance of a yes at odds of 1, 2, 4, 8.5, 36:", ", ".join(f"{power(T, o, .05):.0%}" for o in (1, 2, 4, 8.5, 36)), "  (plan: 4%, 21%, 54%, 85%, 99%)")
    print("Company, " + counts(near)[1] + "\n  chance of p <= .10 at odds of 8.5: %.0f%%, of p <= .05: %.0f%%   (plan: 30%%)" % tuple(100 * power(counts(near)[0], 8.5, a) for a in (.10, .05)))
    if sys.argv[5:] == ["counts"]:
        sys.exit()
    _, hit, mean, p = score(C); yes = hit > mean and p <= .05; rival = score(near)[3]
    print("\nPLANNED TEST"); row("joint after a call, days kept apart", C); print("  after a call %d of %d joint, without %d of %d" % (hit, sum(c["call"] for c in C), sum(c["joint"] for c in C) - hit, sum(not c["call"] for c in C)))
    print("  verdict:", "YES" if yes else "NOT SHOWN"); row("rival, only cases in company", near)
    print("  " + (("not only a matter of company" if rival <= .10 else "not separated from company") if yes else "the rival check decides nothing without a yes"))
    print("\nWHERE THE PLAN LEAVES A CHOICE (not deciding)")
    for name, o in (("literal plan, without the two added rules", dict(covered=0, boat_clock="either")), ("tag need not be on the whale 10 min before", dict(covered=0)),
                       ("boat photographs on either clock", dict(boat_clock="either")), ("a photograph of the last 2 min shows no boat", dict(stop=120)), ("came up from the last dive below 200 m", dict(up="deep"))):
        row(name, cases(data, **o))
    row("rival, tagged companions are company too", [c for c in cases(data, company="any") if c["company"]])
    print("\nCHECKS NAMED IN THE PLAN (not deciding)")
    for name, o in (("together within 1 min", dict(together=60)), ("together within 5 min", dict(together=300)), ("boat there in the last 15 min", dict(boat=900)), ("a call of any whale", dict(who="any")),
                    ("a call in the 10 min before leaving", dict(window="before leaving")), ("a call from surfacing to leaving", dict(window="at the surface")), ("a call in the 10 min after leaving (length chosen here)", dict(window="after leaving"))):
        row(name, cases(data, **o))
    row("days not kept apart", C, False); row("without the days with two cameras", [c for c in C if c["day"] not in GAP])
    for i, d in [(i, d) for i, (d, (n, j, k)) in enumerate(T.items(), 1) if 0 < j < n and 0 < k < n]:
        row(f"without day {i}", [c for c in C if c["day"] != d])
