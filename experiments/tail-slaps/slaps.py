"""Do other sperm whales leave the surface after a whale slaps the water or leaps? And does the slapper?

python3 -I slaps.py PHOTOGRAPHS            counts and power. What followed a slap is not computed
python3 -I slaps.py PHOTOGRAPHS --score    the score and the planned checks
Rules: plan.md. PHOTOGRAPHS is the workbook of S1645B. Needs numpy.
"""
import bisect, datetime, hashlib, html, re, sys, zipfile
from collections import Counter, defaultdict
import numpy as np

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF", "NNF FCF", "NNFFCF"}   # codes of a dive (T-2511)
SLAP, LEAP = {"LOB", "LOBTAIL", "F - LOB", "F- LOB", "FCLOB"}, {"BREACH", "JAW OPEN BREACH"}
SIDE = {"SF", "RSF", "LSF", "NNSF", "FCSF", "ESCSF", "SFSF", "NNSFFCSF", "D SF", "D/SF", "FCRSF", "SF?", "SIDE"}
HEAD = {"HEAD", "HEADS", "HEAD??", "D HEAD", "FCHEAD", "CALF HEAD", "SPYHOP", "ROLL", "NNROLL", "FCROLL"}
TWO = lambda d: "2015-02" <= d < "2015-04" or "2010-02-03" <= d <= "2010-02-11" or d == "2009-03-18"      # days with two camera clocks
W, DRAWS = 900, 20000                                                                                       # the window in seconds
named = lambda w: w not in ("", "0", "UNID")


def sheet(path):
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == SHA, "another workbook"
    z = zipfile.ZipFile(path); text = lambda n: z.read(n).decode("utf-8"); head = None; out = []
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", text("xl/sharedStrings.xml"), re.S)]
    for r in re.findall(r"<row[^>]*?>(.*?)</row>", text("xl/worksheets/sheet1.xml"), re.S):
        cell = {}
        for c, a, b in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, re.S):
            v = re.search(r"<v>([^<]*)</v>", b or "")
            if v:
                cell[c] = words[int(v.group(1))] if 't="s"' in a else v.group(1)
        if head is None:
            head = cell; continue
        q = {head[c]: v for c, v in cell.items() if c in head}; t = round(float(q["DateTime"]) * 86400)
        out.append(dict(day=(datetime.date(1899, 12, 30) + datetime.timedelta(t // 86400)).isoformat(), s=t % 86400, whale=q.get("IDN", "").strip(),
                        part=q.get("Part", "").upper().strip(), cls=q.get("Class", "").upper().strip(), cluster=q.get("Cluster", "")))
    return sorted(out, key=lambda r: (r["day"], r["s"]))


class Log:
    def __init__(self, path):
        self.rows = sheet(path); self.time = defaultdict(list); self.lift = defaultdict(list); last = {}
        for r in self.rows:
            self.time[r["day"]].append(r["s"])
            if r["part"] in DIVE and r["cls"] in ("A", "AA", "M", "MA"):                   # a dive: photographs of one whale at most 20 s apart
                k = (r["day"], r["whale"] if named(r["whale"]) else "?" + r["cluster"])
                if k not in last or r["s"] - last[k] > 20:
                    self.lift[r["day"]].append((r["s"], k[1], r["cluster"]))
                last[k] = r["s"]

    def bouts(self, codes, gap):
        """Photographs of these codes at most gap seconds apart are one bout. It begins with the first."""
        o = []
        for r in self.rows:
            if r["part"] in codes:
                if not o or o[-1]["day"] != r["day"] or r["s"] - o[-1]["end"] > gap:
                    o.append(dict(day=r["day"], s=r["s"], end=r["s"], who=set(), cls=r["cls"], cluster=r["cluster"], part=r["part"]))
                o[-1]["end"] = r["s"]; o[-1]["who"].add(r["whale"])
        return o

    def watched(self, x):
        t = self.time[x["day"]]; i = bisect.bisect_left(t, x["s"]); return i > 0 and x["s"] - t[i - 1] <= W

    def others(self, x, a, z, apart=False):
        """Number of other whales that leave from a to z seconds after the bout begins."""
        return len({k for t, k, c in self.lift[x["day"]] if a < t - x["s"] <= z and k not in x["who"] and not (apart and c == x["cluster"])})


def cases(log, w=W, loud=SLAP | LEAP, quiet=SIDE | HEAD):
    noise = log.bouts(SLAP | LEAP, W); L = [x for x in log.bouts(loud, W) if log.watched(x)]
    far = lambda x: not any(y["day"] == x["day"] and y["s"] <= x["s"] + W and y["end"] >= x["s"] - W for y in noise)
    Q = [x for x in log.bouts(quiet, W) if log.watched(x) and far(x)]
    for x in L + Q:
        x["before"] = min(log.others(x, -w - 1, -1), 1)
    return L, Q


def shuffle(a, z, layer, rng, draws=DRAWS):
    """a: values, z: True for slaps, layer: compared only within a layer. Sum for slaps, expected sum, two-sided p."""
    a, z, layer = np.asarray(a, float), np.asarray(z, bool), np.asarray(layer); see, null = a[z].sum(), np.zeros(draws)
    for g in np.unique(layer):
        v = a[layer == g]; k = z[layer == g].sum()
        if k:
            null += np.take(v, rng.random((draws, len(v))).argsort(1)[:, :k]).sum(1)
    e = 1e-9; return see, null.mean(), min(1, 2 * (1 + min((null >= see - e).sum(), (null <= see + e).sum())) / (draws + 1))


def own(log, w=W):
    """Bouts of one named adult: does it leave itself within the window?"""
    noise = log.bouts(SLAP | LEAP, W); f = lambda x: len(x["who"]) == 1 and named(next(iter(x["who"]))) and x["cls"] in ("A", "AA")
    far = lambda x: not any(y["day"] == x["day"] and y["s"] <= x["s"] + W and y["end"] >= x["s"] - W for y in noise)
    return [x for x in noise if f(x)], [x for x in log.bouts(SIDE | HEAD, W) if f(x) and far(x)]


gone = lambda log, x, w=W: int(any(0 < t - x["s"] <= w and k in x["who"] for t, k, _ in log.lift[x["day"]]))


def minutes(log, L, rng, w=W, draws=DRAWS):
    """Against random minutes of the same day, watched, away from slaps, and alike in whether others left just before."""
    noise = log.bouts(SLAP | LEAP, W); null = np.zeros(draws); see = n = 0
    for x in L:
        t = log.time[x["day"]]; c = []
        for s in range(t[0] + 60, t[-1], 60):
            y = dict(day=x["day"], s=s, who=set(), cluster="")
            if log.watched(y) and not any(v["day"] == y["day"] and v["s"] <= s + W and v["end"] >= s - W for v in noise) and min(log.others(y, -w - 1, -1), 1) == x["before"]:
                c.append(log.others(y, 0, w))
        if len(c) >= 20:
            see += log.others(x, 0, w); null += rng.choice(c, draws); n += 1
    e = 1e-9; return n, see, null.mean(), min(1, 2 * (1 + min((null >= see - e).sum(), (null <= see + e).sum())) / (draws + 1))


def power(log, L, Q, rng, tries=1000):
    """Slaps get the outcome of quiet acts of the same layer, then more or fewer departures are planted."""
    A = np.array([log.others(x, 0, W) for x in Q]); bq, bl = np.array([x["before"] for x in Q]), np.array([x["before"] for x in L]); mu = np.array([A[bq == b].mean() for b in bl])
    z = np.r_[np.ones(len(L), bool), np.zeros(len(Q), bool)]
    for f in (1, .3, .4, .5, .6, 1.5, 1.75, 2, 2.5):
        hit = 0
        for _ in range(tries):
            a = np.array([rng.choice(A[bq == b]) for b in bl]); q = np.array([rng.choice(A[bq == b]) for b in bq])
            a = rng.binomial(a, f) if f <= 1 else a + rng.poisson(mu * (f - 1)); hit += shuffle(np.r_[a, q], z, np.r_[bl, bq], rng, 400)[2] <= .05
        print(f"  others leave {f:4.2f} times as often: called in {hit / tries:.2f}")
    s, q = own(log); r = np.mean([gone(log, x) for x in q]); z = np.r_[np.ones(len(s), bool), np.zeros(len(q), bool)]
    print(f"  the quiet whale itself leaves within 15 min in {r:.2f}")
    for f in (r, .05, .1, .4, .5, .6):
        hit = np.mean([shuffle(np.r_[rng.random(len(s)) < f, rng.random(len(q)) < r], z, np.zeros(len(z)), rng, 400)[2] <= .05 for _ in range(tries)])
        print(f"  the slapper leaves in {f:.2f}: called in {hit:.2f}")


def line(name, L, Q, f, rng, layer=lambda x: x["before"]):
    if not L or not Q:
        print(f"  {name:46s} no cases"); return None
    X = L + Q; see, e, p = shuffle([f(x) for x in X], [True] * len(L) + [False] * len(Q), [layer(x) for x in X], rng)
    print(f"  {name:46s}{len(L):4d} slaps {len(Q):4d} quiet   left {see:3.0f}, expected {e:5.1f}, ratio {see / e if e else float('nan'):4.2f}, p {p:.3f}"); return see / e, p


if __name__ == "__main__":
    log, rng = Log(sys.argv[1]), np.random.default_rng(20261225); L, Q = cases(log); s, q = own(log); days = lambda X: len({x["day"] for x in X})
    allL = log.bouts(SLAP | LEAP, W)
    print(f"bouts of slaps or leaps {len(allL)} on {days(allL)} days, boat already there {len(L)} on {days(L)} days: {sum(x['part'] in SLAP for x in L)} begin with a slap, {sum(x['part'] in LEAP for x in L)} with a leap")
    print(f"quiet acts, boat already there, no slap within 15 min {len(Q)} on {days(Q)} days: {sum(x['part'] in SIDE for x in Q)} side flukes, {sum(x['part'] in HEAD for x in Q)} heads or rolls")
    print(f"others left in the 15 min before: slaps {np.mean([x['before'] for x in L]):.2f}, quiet {np.mean([x['before'] for x in Q]):.2f} of bouts")
    print(f"whales that began: slaps {dict(Counter(x['cls'] for x in L).most_common(4))}, quiet {dict(Counter(x['cls'] for x in Q).most_common(4))}")
    print(f"others that left in the 15 min after a quiet act: {np.mean([log.others(x, 0, W) for x in Q]):.2f}, any in {np.mean([log.others(x, 0, W) > 0 for x in Q]):.2f}")
    print(f"bouts of one named adult: slaps {len(s)} by {len({next(iter(x['who'])) for x in s})} whales, quiet {len(q)} by {len({next(iter(x['who'])) for x in q})} whales")
    if "--score" not in sys.argv:
        power(log, L, Q, rng); sys.exit()
    print("\nTHE OTHER WHALES"); r, p = line("planned: 15 min, quiet acts", L, Q, lambda x: log.others(x, 0, W), rng)
    n, a, e, pm = minutes(log, L, rng); print(f"  {'against random minutes of the same day':46s}{n:4d} slaps              left {a:3.0f}, expected {e:5.1f}, ratio {a / e:4.2f}, p {pm:.3f}")
    print("  VERDICT", "NOT SHOWN" if p > .05 or (a / e - 1) * (r - 1) <= 0 else "THEY LEAVE MORE" if r > 1 else "THEY LEAVE LESS")
    for w in (300, 600, 1800):
        a, b = cases(log, w); line(f"{w // 60} min", a, b, lambda x: log.others(x, 0, w), rng)
    a, b = cases(log, loud=SLAP); line("tail slaps only", a, b, lambda x: log.others(x, 0, W), rng)
    a, b = cases(log, quiet=SIDE); line("side flukes only as quiet acts", a, b, lambda x: log.others(x, 0, W), rng)
    A = lambda X: [x for x in X if x["cls"] in ("A", "AA")]; line("begun by an adult", A(L), A(Q), lambda x: log.others(x, 0, W), rng)
    line("others from another cluster", L, Q, lambda x: log.others(x, 0, W, True), rng)
    line("without days of two camera clocks", [x for x in L if not TWO(x["day"])], [x for x in Q if not TWO(x["day"])], lambda x: log.others(x, 0, W), rng)
    first = lambda X: list({x["day"]: x for x in reversed(X)}.values()); line("first bout of each day", first(L), first(Q), lambda x: log.others(x, 0, W), rng)
    line("compared within a year only", L, Q, lambda x: log.others(x, 0, W), rng, lambda x: x["day"][:4] + str(x["before"]))
    line("mirror: the 15 min BEFORE", L, Q, lambda x: log.others(x, -W - 1, -1), rng, lambda x: 0)
    for y in sorted({x["day"][:4] for x in L}):
        line(f"without {y}", [x for x in L if x["day"][:4] != y], [x for x in Q if x["day"][:4] != y], lambda x: log.others(x, 0, W), rng)
    print("\nTHE WHALE ITSELF, describes only"); line("15 min, one named adult", s, q, lambda x: gone(log, x), rng, lambda x: 0)
    for w in (300, 1800):
        line(f"{w // 60} min", s, q, lambda x: gone(log, x, w), rng, lambda x: 0)
    one = lambda X: list({(x["day"], *x["who"]): x for x in reversed(X)}.values()); line("one bout for each whale and day", one(s), one(q), lambda x: gone(log, x), rng, lambda x: 0)
    line("compared within a year only", s, q, lambda x: gone(log, x), rng, lambda x: x["day"][:4]); line("boat already there", [x for x in s if log.watched(x)], [x for x in q if log.watched(x)], lambda x: gone(log, x), rng, lambda x: 0)
