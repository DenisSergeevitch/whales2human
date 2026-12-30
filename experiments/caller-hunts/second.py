"""A second count of both questions, written from the rules of plan.md in plain loops. It shares nothing with callers.py but its tables. Here p is exact, not drawn.

python3 second.py FOLDER HOSTS.csv     the calls and all rows laid into other recordings (columns recorder, recording, host, seconds; `callers.py hosts` writes such a file)
python3 second.py FOLDER               the calls where they are. Refused before 29 December 2026, 12:00 UTC"""
import bisect, collections, csv, datetime, math, pathlib, statistics, sys
if "--help" in sys.argv or len(sys.argv) not in (2, 3): print(__doc__); raise SystemExit
import duckdb
HERE, FOLDER = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1])


def way(bearing, height): b, h = math.radians(bearing), math.radians(height); return math.cos(h) * math.cos(b), math.cos(h) * math.sin(b), math.sin(h)
def norm(v): long = math.sqrt(sum(x * x for x in v)); return tuple(x / long for x in v)
def within(u, v, degrees): return u[0] * v[0] + u[1] * v[1] + u[2] * v[2] > COS[degrees]
COS = {d: math.cos(math.radians(d)) + 1e-9 for d in (3, 6, 10, 13, 16)}                                         # exactly so many degrees are outside

rows = [dict(where=(r["recorder"], r["recording"]), a=float(r["first"]), z=float(r["last"]), u=way(float(r["bearing"]), float(r["height"])), asked=r["asked"] == "1", caller=r["caller"], seconds=float(r["seconds"] or 0), gap=float(r["gap"])) for r in csv.DictReader(open(HERE / "rows.csv"))]

# rule 1
calls = []
for r in sorted(rows, key=lambda r: (r["where"], r["a"])):
    for c in calls:
        if c["where"] == r["where"] and r["a"] - c["z"] < 60 and within(c["rows"][-1], r["u"], 10): c["z"] = max(c["z"], r["z"]); c["rows"].append(r["u"]); c["asked"] |= r["asked"]; c["pulses"] |= r["caller"] in ("own pulses", "as its neighbour"); break
    else: calls.append({**r, "rows": [r["u"]], "pulses": r["caller"] in ("own pulses", "as its neighbour"), "forth": True, "back": True})
calls = [{**c, "u": norm([sum(u[j] for u in c["rows"]) for j in range(3)])} for c in calls if c["asked"]]

# rule 2
marked, made, unmade = [{**r, "pulses": r["caller"] == "own pulses", "forth": False, "back": False} for r in rows if r["asked"]], [], []
for r in sorted(marked, key=lambda r: r["z"]):
    if not any(m["where"] == r["where"] and r["a"] - m["z"] < 30 and within(m["u"], r["u"], 10) for m in made): r["forth"] = True; made.append(r)
for r in sorted(marked, key=lambda r: -r["a"]):
    if not any(m["where"] == r["where"] and m["a"] - r["z"] < 30 and within(m["u"], r["u"], 10) for m in unmade): r["back"] = True; unmade.append(r)

if len(sys.argv) == 3: host = {(r["recorder"], r["recording"]): (r["host"], float(r["seconds"])) for r in csv.DictReader(open(sys.argv[2]))}
elif datetime.datetime.now(datetime.timezone.utc) < datetime.datetime(2026, 12, 29, 12, tzinfo=datetime.timezone.utc): raise SystemExit("Not before 29 December 2026, 12:00 UTC, and only after the outputs of T-3198 are public.")
else: host = {r["where"]: (r["where"][1], r["seconds"]) for r in rows if r["asked"]}


# rule 3
def heard(where):
    """Every click: its time, its direction, and if it belongs to rows, when the first of them is over and when the last of them began."""
    recorder, name = where[0], host[where][0]; con = duckdb.connect(); con.sql("set memory_limit='400MB'"); con.sql("set threads=1")
    for file, only in ((recorder, "true"), ("blake-codas-clicks", f"recorder = '{recorder}'")):
        got = con.execute(f"select second, bearing, height, khz, echo from '{FOLDER / file}.parquet' where recording = ? and {only} order by second", [name]).fetchall()
        if got: break
    else: return None
    here, out = [r for r in rows if r["where"] == where], []
    for t, b, h, khz, echo in got:
        if round(khz, 3) < 4.6 and not echo:                                  # the tables keep 4.6 as 4.5999999
            out.append((float(t), way(b, h)))
    if len(sys.argv) == 3:                                                      # the rows are laid in, their clicks evenly spaced
        for r in here: n = round((r["z"] - r["a"]) / r["gap"]); out += [(round(r["a"] + i * (r["z"] - r["a"]) / n, 6), r["u"]) for i in range(n + 1)]
        out.sort(key=lambda x: x[0])
    own = lambda t, v: [r for r in here if r["a"] - .01 <= t <= r["z"] + .12 and within(v, r["u"], 6)]
    return [(t, v, min((r["z"] for r in own(t, v)), default=None), max((r["a"] for r in own(t, v)), default=None)) for t, v in out]


# rules 4 and 5
def is_steady(here, u):
    others = [sum(within(v, w, 3) for _, w in here) - 1 for _, v in here]; left = list(range(len(here)))
    while left:
        k = max(left, key=lambda i: (others[i], -i))
        if others[k] < 6: return False
        near = [w for _, w in here if within(here[k][1], w, 3)]; whale = norm([statistics.median(w[j] for w in near) for j in range(3)])
        if within(whale, u, 10):
            times = [t for t, v in here if within(v, whale, 3)]; times = [t for i, t in enumerate(times) if i == 0 or t - times[i - 1] > .12]; gaps = [y - x for x, y in zip(times, times[1:])]; good = 0
            for i, g in enumerate(gaps): m = statistics.median(gaps[max(0, i - 5):i + 6]); good += .4 < m < 2 and abs(g / m - 1) < .25
            if good >= 6: return True
        left = [i for i in left if i != k and not within(here[i][1], whale, 6)]
    return False


def steady(clicks, u, end):
    near = [(t, v) for t, v, over, _ in clicks if over is None and within(v, u, 13)]; at = [t for t, _ in near]; out = []
    for s in range(int(end) - 14):
        i, j = bisect.bisect_left(at, s), bisect.bisect_left(at, s + 15)
        if j - i > 6 and is_steady(near[i:j], u): out.append(s)
    return out


# rules 6 to 8
def lies(on, x, y): i = bisect.bisect_left(on, x); return i < len(on) and on[i] + 15 <= y             # a window between x and y
def begins(on, x, y): i = bisect.bisect_left(on, x); return i < len(on) and on[i] <= y
def between(c, x, y): return c["near"][bisect.bisect_left(c["at"], x):bisect.bisect_left(c["at"], y)]      # the clicks from x to y


def slow(here, u, x, y):
    """Is there a click from x to y, within 10 degrees of u, that has no other of those here within 6 degrees of it more than 0.12 and up to 0.4 s before or after?"""
    return any(x <= t < y and within(v, u, 10) and not any(.12 < abs(s - t) <= .4 and within(v, w, 6) for s, w, *_ in here) for t, v, *_ in here)


def hunting(c, here, first, last):
    """Is one of the windows steady that begin at the whole seconds from first to last, with the clicks here?"""
    return any(is_steady([(t, v) for t, v, *_ in here if s <= t < s + 15 and within(v, c["u"], 13)], c["u"]) for s in range(math.ceil(first), math.floor(last) + 1))


def forth(c, a, z):
    """Known 3 s after the call: the clicks before that moment, without those of rows that are over by z. The clicks of other rows count like any."""
    here = [k for k in between(c, z - 5, z + 3) if k[2] is None or k[2] > z]
    if slow(here, c["u"], z, z + 3): return False, False
    odd = min((k[0] for k in here if k[2] is not None), default=z + 3)
    if lies(c["on"], a - 45, odd): return False, False                                                                  # windows that end before a row that is not over
    if odd < z + 3 and hunting(c, [k for k in between(c, odd - 15, z + 3) if k[2] is None or k[2] > z], max(a - 45, math.floor(odd - 15) + 1), z - 12): return False, False
    return True, begins(c["on"], z + 3, z + 30)


def back(c, a, z):
    """The same with time running backwards. Known are the clicks from a - 3 s on, without those of rows that began at a or later."""
    here = [k for k in between(c, a - 3, a + 5) if k[2] is None or k[3] < a]
    if slow(here, c["u"], a - 3, a): return False, False
    odd = max((k[0] for k in here if k[2] is not None), default=None)
    if begins(c["on"], a - 3 if odd is None else math.floor(odd) + 1, z + 30): return False, False                      # windows that begin after a row that is not over
    if odd is not None and hunting(c, [k for k in between(c, a - 3, odd + 16) if k[2] is None or k[3] < a], a - 3, min(odd, z + 30)): return False, False
    return True, lies(c["on"], a - 45, a - 3)


def shifted(c, d, end): a = round((c["a"] + d) % end if d else c["a"], 3); return a, round(a + c["z"] - c["a"], 3)


def count(some, look, whose=lambda c: True):
    """some: the calls of one recording that are asked. How many come out of silence, how many hunts are beside them, and how many would be at every allowed place. whose: which of them are counted."""
    end = host[some[0]["where"]][1]; room = lambda a, z: a >= 45 and z + 45 <= int(end)
    kept = [c for c in some if room(c["a"], c["z"]) and look(c, c["a"], c["z"])[0]]; at = []
    for d in range(int(end)) if kept else ():
        hunts = 0
        for c in kept:
            a, z = shifted(c, d, end)
            if not room(a, z): break
            silent, hunt = look(c, a, z)
            if not silent: break
            hunts += hunt and whose(c)
        else: at.append(hunts)
    return sum(whose(c) for c in kept), at


def total(found): return sum(n for n, _ in found), sum(at[0] for _, at in found), sum(sum(at) / len(at) for _, at in found)
def more(found): n, hunts, usual = total(found); return 100 * (hunts - usual) / n if n else float("nan")


def turned(found, days):
    """Rule 8. In every encounter the hunts that begin, less the usual number, less the same of the mirror image. How often is the sum as large if time is turned round in some encounters? All ways are counted, by halves."""
    d = collections.defaultdict(float)
    for name, sign in (("forth", 1), ("back", -1)):
        for (_, at), e in zip(found[name], days[name]): d[e] += sign * (at[0] - sum(at) / len(at))
    d = [x for x in d.values() if x]; ways = [[0.0], [0.0]]
    for i, x in enumerate(d): ways[i % 2] = [y + s for y in ways[i % 2] for s in (x, -x)]
    ways[1].sort(); return sum(len(ways[1]) - bisect.bisect_left(ways[1], sum(d) - 1e-9 - y) for y in ways[0]) / 2 ** len(d)


known = {}
for title, some in (("1. Does a hunt begin where a call ends?", calls), ("2. Can it be foretold after any row?", marked)):
    days = sorted({datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for c in some for d in [c["where"][1]]}); encounter = {d: sum((y - x).days > 2 for x, y in zip(days, days[1:]) if y <= d) for d in days}
    by, found = collections.defaultdict(list), {k: [] for k in ("forth", "back", "pulses")}; group = {"forth": [], "back": []}; room = 0
    for c in some:
        if c["where"] not in host: continue
        if c["where"] not in known: known[c["where"]] = heard(c["where"])
        if known[c["where"]] is None: continue
        end = host[c["where"]][1]; c["on"] = steady(known[c["where"]], c["u"], end); c["near"] = [k for k in known[c["where"]] if within(k[1], c["u"], 16)]; c["at"] = [k[0] for k in c["near"]]; by[c["where"]].append(c); room += c["forth"] and c["a"] >= 45 and c["z"] + 45 <= int(end)
    for where, here in by.items():
        for name, look, asked in (("forth", forth, [c for c in here if c["forth"]]), ("back", back, [c for c in here if c["back"]])):
            if asked and (x := count(asked, look))[0]: found[name].append(x); group[name].append(encounter[datetime.date(int(where[1][:4]), int(where[1][4:6]), int(where[1][6:8]))])
        if (asked := [c for c in here if c["forth"]]) and (x := count(asked, forth, lambda c: c["pulses"]))[0]: found["pulses"].append(x)                 # the places stay those of all calls of the recording
    chance = {0: 1.0}
    for _, at in found["forth"]:
        new = collections.defaultdict(float)
        for h, p in chance.items():
            for x, times in collections.Counter(at).items(): new[h + x] += p * times / len(at)
        chance = new
    n, hunts, usual = total(found["forth"]); m, ended, before = total(found["back"]); p = sum(q for h, q in chance.items() if h >= hunts)
    print(title); print(f"  {sum(c['forth'] for c in some)} asked, with room {room}, out of silence {n}, a hunt begins after {hunts}, usual {usual:.2f}, p {p:.4f} | silent after {m}, a hunt had ended before {ended}, usual {before:.2f}, turned round p {turned(found, group):.4f}")
    print(f"  more by {more(found['forth']):+.1f} in 100, without one encounter {min(more([x for x, g in zip(found['forth'], group['forth']) if g != e]) for e in set(group['forth'])):+.1f} at least, with pulses alone {more(found['pulses']):+.1f}, in the mirror image {more(found['back']):+.1f}")
