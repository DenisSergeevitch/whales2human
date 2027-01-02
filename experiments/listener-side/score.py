"""Does a tagged whale's coda opening tell a tagged companion that the caller is about to be gone,
beyond what the companion's own movement at that moment tells? Rules: plan.md beside this file.

    python -I experiments/listener-side/score.py DATA --coverage     predictors only, no outcome is read
    python -I experiments/listener-side/score.py DATA --power        invented outcomes on the real predictors, three of the four requirements
    python -I experiments/listener-side/score.py DATA --power-four N the same with the rotated flags, for scene N from 0 to 5
    python -I experiments/listener-side/score.py DATA --out FOLDER   the score

DATA holds S19A/ and S06/ as named in experiments/inputs.sha256. Needs NumPy and SciPy."""
import argparse
import collections
import csv
import hashlib
import itertools
import os
import sys
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")       # small matrices: more threads only slow them down
import numpy as np  # noqa: E402
from scipy.ndimage import median_filter  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
# Seconds to add to a tag's own clock to get the clock of its date. True: measured from shared sound. False: from the written start times only
CLOCK = {"106a": (0, False), "106b": (12898, False), "114a": (0, False), "114b": (4286, False), "119a": (0, True), "119b": (1870.16, True),
         "061b": (0, True), "061c": (3833.84, True), "078a": (0, True), "078b": (1224.22, True), "078c": (2466.84, True),
         "090a": (0, True), "090b": (1449.71, True), "091a": (0, True), "091b": (2000.20, True), "100a": (0, False), "100b": (2751, False)}
SKIP_091A, LOST = 6432.0, 11.23   # the record of 091a leaves out 11.23 s here; its clock above holds after the gap
STOP_078C = 16316.0               # the record of 078c skips 9 to 17 s at 16,346 s. The tag stayed on: see the note of 2 January in plan.md
FS, SHALLOW, VISIT = 10, 10.0, 5.0
DELAY, HORIZON = 60.0, 1200.0
FAST = 0.5
BLOCK = 600.0
RIDGE, DATE_WEIGHT = 1.0, 10.0
STATE = ["log_depth", "speed", "change60", "shallow", "log_since_visit"]


def checked(data, name):
    want = {p: h for h, p in (l.split() for l in (ROOT / "experiments/inputs.sha256").read_text().splitlines() if l.strip())}[name]
    path = data / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != want:
        sys.exit(f"{name} is not the pinned file")
    return path


class Tag:
    def __init__(self, data, name):
        year = {"1": "14", "0": "15"}[name[0]] if name[:3] != "100" else "15"
        m = s06.loadmat(checked(data, f"S06/sw{year}_{name}prh10.mat"))
        fs = float(np.squeeze(m["fs"]))
        assert fs == FS, name
        p = np.asarray(m["p"], float).ravel()
        end = s06.END.get(f"sw{year}_{name}", len(p) / FS)
        if name == "078c":
            end = min(end, STOP_078C)
        self.n = min(len(p), int(end * FS))
        self.depth = np.full(self.n, np.nan)
        self.depth[4:] = median_filter(p[:self.n], 5, mode="nearest")[2:-2]     # sample i uses i-4 to i, nothing later
        up = np.r_[False, self.depth <= SHALLOW, False]
        edge = np.flatnonzero(up[1:] != up[:-1])
        self.visits = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if b - a >= VISIT * FS]   # samples a to b-1

    def i(self, t):
        return int(np.floor(t * FS + 1e-6))

    def state(self, t):
        """What the whale's own record up to t says. None without 65 s of record"""
        i = self.i(t)
        if i - 650 < 4 or i >= self.n:
            return None
        d = self.depth
        since = next((max(0, i - b + 1) / FS for a, b in reversed(self.visits) if a + VISIT * FS - 1 <= i), i / FS)
        return dict(depth=d[i], speed=(d[i] - d[i - 50]) / 5, change60=(d[i] - d[i - 600]) / 60, since=since)

    def covers(self, t):
        return self.i(t + DELAY + HORIZON + VISIT) < self.n

    def gone(self, t):
        """No visit of 5 s or more at 10 m or less begins, or goes on, from 60 s to 21 min after t"""
        a, b = self.i(t + DELAY), self.i(t + DELAY + HORIZON)
        return int(not any(min(y, b) > max(x, a) and y - max(x, a) >= VISIT * FS for x, y in self.visits if x < b))


def to_date(tag, t):
    return t - LOST + CLOCK[tag][0] if tag == "091a" and t < SKIP_091A else t + CLOCK[tag][0]


def from_date(tag, t):
    t = t - CLOCK[tag][0]
    return t + LOST if tag == "091a" and t + LOST < SKIP_091A else t


def cases(data, tags, count, outcome=True):
    rows = {n: r for n, r in enumerate(csv.DictReader(checked(data, TABLE).open(encoding="utf-8-sig", newline="")), 2)}
    both, heard = set(), collections.defaultdict(set)
    for r in csv.DictReader((ROOT / "tools/coda-pairs.csv").open()):
        if r["table"] != "S19A":
            continue
        a, b = int(r["line"]), int(r["other_line"])
        heard[a].add(r["other_tag"][2:]), heard[b].add(r["tag"][2:])
        if rows[a]["Focal"] == rows[b]["Focal"] == "1.0":
            both |= {a, b}
    out = []
    for line, r in rows.items():
        a = r["Tag"][2:]
        if a not in CLOCK or r["Focal"] != "1.0":
            continue
        count["codas credited to the wearer of a paired tag"] += 1
        gaps = [float(r[f"ICI{k}"]) for k in range(1, 5)]
        if int(float(r["nClicks"])) < 5 or min(gaps) < .001:
            count["- under five clicks or a click entered twice"] += 1
            continue
        if line in both:
            count["- credited to both wearers"] += 1
            continue
        t1 = float(r["TsTo"])
        t5 = t1 + sum(gaps)
        if t1 < 65 or not tags[a].covers(t5):
            count["- caller's record too short"] += 1
            continue
        count["caller codas"] += 1
        own = tags[a].state(t1 - 1)
        for b in sorted(CLOCK):
            if b[:3] != a[:3] or b == a:
                continue
            s = tags[b].state(from_date(b, to_date(a, t1)) - 1)
            if s is None:
                count["- companion's tag not on"] += 1
                continue
            out.append(dict(line=line, caller=a, listener=b, date=a[:3], t=t5, block=int(t5 // BLOCK), fast=int(sum(gaps) < FAST), span=sum(gaps),
                            type=r["guy_coda_type"], measured=int(CLOCK[a][1] and CLOCK[b][1]), listed=int(b in heard[line]),
                            caller_depth=own["depth"], caller_speed=own["speed"],
                            **s, log_depth=np.log1p(max(0, s["depth"])), shallow=int(s["depth"] <= SHALLOW), log_since_visit=np.log1p(s["since"]),
                            gone=tags[a].gone(t5) if outcome else None))
    count["caller-listener cases"] = len(out)
    return out


def weights(cs):
    """Every date weighs the same, in it every ten-minute block of a caller, in that every case"""
    block = collections.Counter((c["caller"], c["block"]) for c in cs)
    dates = collections.Counter(d[0][:3] for d in block)
    return np.array([1 / block[c["caller"], c["block"]] / dates[c["date"]] for c in cs])


def fit(x, y, w, ridge):
    """Logistic regression with a ridge on all but the constant. Newton steps with halving"""
    x = np.c_[np.ones(len(x)), x]
    pen = np.r_[0, np.full(x.shape[1] - 1, ridge)]
    b = np.zeros(x.shape[1])

    def loss(b):
        e = x @ b
        return np.sum(w * (np.logaddexp(0, e) - y * e)) + .5 * np.sum(pen * b * b)
    now = loss(b)
    for _ in range(100):
        p = 1 / (1 + np.exp(-x @ b))
        step = np.linalg.solve((x * (w * p * (1 - p))[:, None]).T @ x + np.diag(pen + 1e-9), x.T @ (w * (y - p)) - pen * b)
        size = 1.0
        while loss(b + size * step) > now + 1e-12 and size > 1e-6:
            size /= 2
        b = b + size * step
        new = loss(b)
        if now - new < 1e-10:
            break
        now = new
    return b


def forecast(cs, x, y, ridge=RIDGE):
    """Each date foretold from the other dates"""
    date, w, out = np.array([c["date"] for c in cs]), weights(cs) * DATE_WEIGHT, np.zeros(len(cs))
    for d in np.unique(date):
        tr, te = date != d, date == d
        mean = np.average(x[tr], axis=0, weights=w[tr])
        sd = np.sqrt(np.average((x[tr] - mean) ** 2, axis=0, weights=w[tr]))
        sd[sd < 1e-9] = 1
        b = fit((x[tr] - mean) / sd, y[tr], w[tr], ridge)
        out[te] = 1 / (1 + np.exp(-(b[0] + (x[te] - mean) / sd @ b[1:])))
    return np.clip(out, 1e-6, 1 - 1e-6)


def bits(p, y):
    return -(y * np.log2(p) + (1 - y) * np.log2(1 - p))


def by_date(cs, v):
    w, date = weights(cs), np.array([c["date"] for c in cs])
    return {d: float(np.sum((w * v)[date == d]) / np.sum(w[date == d])) for d in np.unique(date)}


def flips(g):
    """One-sided exact p of the mean over whole dates"""
    g = np.array(list(g))
    signs = np.array(list(itertools.product([1, -1], repeat=len(g))))
    return float(np.mean(signs @ g >= g.sum() - 1e-12))


def matrix(cs, names):
    return np.array([[c[n] for n in names] for c in cs], float)


def gain(cs, y=None, state=STATE, cue="fast", ridge=RIDGE, base=None):
    y = np.array([c["gone"] for c in cs], float) if y is None else y
    if base is None:
        base = bits(forecast(cs, matrix(cs, state), y, ridge), y)
    return by_date(cs, base - bits(forecast(cs, matrix(cs, state + [cue]), y, ridge), y)), base


def turned(cs, rng):
    """The flags of each caller's codas moved along its own sequence, every caller by its own step. All listeners of a coda keep one flag"""
    flag = {}
    for a in sorted({c["caller"] for c in cs}):
        lines = sorted({(c["t"], c["line"], c["fast"]) for c in cs if c["caller"] == a})
        for (_, line, _), f in zip(lines, np.roll([q[2] for q in lines], rng.integers(len(lines)))):
            flag[line] = int(f)
    return [dict(c, fast=flag[c["line"]]) for c in cs]


def coverage(cs):
    print("\ndate  cases caller codas blocks | fast: B shallow, sinking, other deep | slower: the same | measured clock, listed on B")
    for d in sorted({c["date"] for c in cs}):
        g = [c for c in cs if c["date"] == d]
        cell = collections.Counter((c["fast"], "up" if c["shallow"] else "sink" if c["speed"] >= .5 else "deep") for c in g)
        print(d, f"{len(g):5d} {len({c['line'] for c in g}):5d} {len({(c['caller'], c['block']) for c in g}):4d} |",
              *(cell[f, s] for f in (1, 0) for s in ("up", "sink", "deep")), "|", sum(c["measured"] for c in g), sum(c["listed"] for c in g))


SCENES = [(name, fast, slow, sink) for name, fast, slow in (("nothing", .5, .5), ("half of W02", .75, .4), ("W02 as published for deep first calls", .95, .08))
          for sink in (0, 1.5)]


def invented(cs, rng, p_fast, p_slow, sink):
    """One invented outcome for each case. The cases of a ten-minute block of a caller share one random draw, but each case has its own threshold,
    from its own opening and its companion's own sinking. So two cases of one block can end differently: the draw is shared, the fate is not"""
    draw = {k: rng.random() for k in sorted({(c["caller"], c["block"]) for c in cs})}
    shift = {k: rng.normal(0, .5) for k in sorted({c["date"] for c in cs})}
    y = []
    for c in cs:
        p = p_fast if c["fast"] else p_slow
        e = np.log(p / (1 - p)) + sink * (1 if c["speed"] >= .5 else -.3) + shift[c["date"]]
        y.append(float(draw[c["caller"], c["block"]] < 1 / (1 + np.exp(-e))))
    return np.array(y)


def three(v):
    """The requirements of the plan without the fourth, the rotated flags"""
    return v.mean() >= .02 and flips(v) <= .05 and np.sort(v)[:-1].mean() > 0


def power(cs, rounds=2000):
    """How often invented outcomes on the real predictors meet THREE of the four requirements. The rotations are not run here, see power_four"""
    flags = collections.defaultdict(set)
    for c in cs:
        flags[c["caller"], c["block"]].add(c["fast"])
    print(f"\nTHREE OF THE FOUR REQUIREMENTS: size, whole dates, without the best date. Rotated flags are not run. {rounds} rounds")
    print(f"{sum(len(f) > 1 for f in flags.values())} of {len(flags)} blocks hold fast and slower openings")
    rng = np.random.default_rng(20270101)
    for name, p_fast, p_slow, sink in SCENES:
        hit = pos = split = 0
        for _ in range(rounds):
            y = invented(cs, rng, p_fast, p_slow, sink)
            ends = collections.defaultdict(set)
            for c, q in zip(cs, y):
                ends[c["caller"], c["block"]].add(q)
            v = np.array(list(gain(cs, y)[0].values()))
            hit, pos, split = hit + three(v), pos + (v.mean() > 0), split + any(len(e) > 1 for e in ends.values())
        print(f"{name}; B's sinking moves the log odds by {sink}: three requirements met {hit / rounds:.2f}, gain above zero {pos / rounds:.2f}, "
              f"rounds with both outcomes in a block {split}", flush=True)


def power_four(cs, number, rounds=200, turns=99):
    """The same with the fourth requirement, for one scene with its own seed: fewer rounds, and 99 rotations in place of 999"""
    name, p_fast, p_slow, sink = SCENES[number]
    rng = np.random.default_rng([20270102, number])
    some = both = 0
    for _ in range(rounds):
        y = invented(cs, rng, p_fast, p_slow, sink)
        g, base = gain(cs, y)
        v = np.array(list(g.values()))
        if not three(v):
            continue
        some += 1
        above = 0
        for _ in range(turns):
            above += np.mean(list(gain(turned(cs, rng), y, base=base)[0].values())) >= v.mean() - 1e-12
            if (1 + above) / (turns + 1) > .05:
                break
        else:
            both += 1
    print(f"ALL FOUR REQUIREMENTS, {rounds} rounds, {turns} rotations · {name}; B's sinking moves the log odds by {sink}: "
          f"three met {some / rounds:.3f}, all four met {both / rounds:.3f}")


def report(cs, name, say, **kw):
    g, _ = gain(cs, **kw)
    v = np.array(list(g.values()))
    if len(v) < 2:
        return say(f"{name}: {len(cs)} cases on {len(v)} date, nothing to hold out")
    line = f"{name}: {len(cs)} cases, {len(g)} dates, mean gain {v.mean():+.3f} bits, {int((v > 0).sum())} dates above zero, p {flips(v):.4f}, without the best date {np.sort(v)[:-1].mean():+.3f}"
    say(line)
    return g


def table(cs, say, name):
    """Share of calls after which the caller was gone, every ten-minute block of a caller counted alike"""
    say(f"\n{name}")
    for d in [*sorted({c["date"] for c in cs}), "all"]:
        text = []
        for f in (1, 0):
            g = [c for c in cs if c["fast"] == f and d in (c["date"], "all")]
            b = {(c["caller"], c["block"]) for c in g}
            text.append(f"{sum(c['gone'] for c in g)}/{len(g)} cases in {len(b)} blocks")
        say(f"  {d}: fast {text[0]}; slower {text[1]}")


def previous(cs):
    """Was the caller's listed coda before this one, within ten minutes, fast? Was there one at all?"""
    seen = {}
    for a in {c["caller"] for c in cs}:
        q = sorted({(c["t"], c["line"], c["fast"]) for c in cs if c["caller"] == a})
        for k, (t, line, _) in enumerate(q):
            near = k > 0 and t - q[k - 1][0] <= 600
            seen[line] = (int(near), int(near and q[k - 1][2]))
    return [dict(c, before=seen[c["line"]][0], before_fast=seen[c["line"]][1]) for c in cs]


def bent(cs):
    return [dict(c, d2=c["log_depth"] ** 2, v2=c["speed"] ** 2, dv=c["log_depth"] * c["speed"], dc=c["log_depth"] * c["change60"]) for c in cs]


def score(cs, count, folder, tags, data, rounds=999):
    folder.mkdir(parents=True, exist_ok=True)
    lines = []

    def say(x):
        print(x, flush=True)
        lines.append(x)
    for k, v in count.items():
        say(f"{k}: {v}")
    say("")
    g, base = gain(cs)
    y = np.array([c["gone"] for c in cs], float)
    v = np.array(list(g.values()))
    p = flips(v)
    low = np.sort(v)[:-1].mean()
    rng = np.random.default_rng(20270102)
    null = np.array([np.mean(list(gain(turned(cs, rng), base=base)[0].values())) for _ in range(rounds)])
    turn = (1 + np.sum(null >= v.mean() - 1e-12)) / (rounds + 1)
    say(f"DECIDES: mean gain {v.mean():+.4f} bits over {len(v)} dates, whole-date p {p:.4f}, without the best date {low:+.4f}, rotated flags p {turn:.4f} (their mean {null.mean():+.4f})")
    say(f"companion's state alone {np.mean(list(by_date(cs, base).values())):.4f} bits, a coin 1")
    for d, x in g.items():
        say(f"  {d}: state {by_date(cs, base)[d]:.3f} bits, gain {x:+.4f}")
    passed = v.mean() >= .02 and p <= .05 and low > 0 and turn <= .05
    say("VERDICT: " + ("the opening tells more than the companion's own state" if passed else "not shown"))
    table(cs, say, "All cases")
    still = [c for c in cs if c["speed"] < .5]
    table(still, say, "The companion was not sinking at 0.5 m/s: here the two explanations part")
    table([c for c in cs if c["shallow"]], say, "The companion was at 10 m or less")
    table([c for c in cs if c["speed"] >= .5], say, "The companion was sinking")
    say("\nAttempts to break it (none decides alone)")
    report(still, "companion not sinking", say)
    report(bent(cs), "state with squares and products", say, state=STATE + ["d2", "v2", "dv", "dc"])
    report(previous(cs), "state and the caller's coda before", say, state=STATE + ["before", "before_fast"])
    report([c for c in cs if c["measured"]], "measured clocks only", say)
    report([c for c in cs if c["date"] != "061"], "without 061, the date with most cases", say)
    report([c for c in cs if c["listed"]], "codas listed on the companion's tag too", say)
    first = {}
    for c in sorted(cs, key=lambda c: c["t"]):
        first.setdefault((c["caller"], c["block"], c["listener"]), c)
    report(list(first.values()), "first coda of each ten-minute block", say)
    for r in (.1, 10):
        report(cs, f"ridge {r}", say, ridge=r)
    for limit in (.4, .6):
        report([dict(c, fast=int(c["span"] < limit)) for c in cs], f"fast means under {limit} s", say)
    report([dict(c, fast=int(c["type"] == "5R1")) for c in cs], "cue: type 5R1", say)
    report([c for c in cs if c["type"] != "10i"], "without type 10i", say)
    report([dict(c, own_depth=np.log1p(max(0, c["caller_depth"]))) for c in cs], "the caller's depth and speed known too (no listener has them)", say,
           state=STATE + ["own_depth", "caller_speed"])
    global DELAY, HORIZON
    keep = DELAY, HORIZON
    for DELAY, HORIZON in ((0, 1200), (30, 1200), (120, 1200), (60, 600)):
        report(cases(data, tags, collections.Counter()), f"gone from {DELAY} s for {HORIZON / 60:.0f} min", say)
    DELAY, HORIZON = keep
    (folder / "output.txt").write_text("\n".join(lines) + "\n")
    with (folder / "cases.csv").open("w", newline="") as f:
        names = ["line", "caller", "listener", "date", "block", "fast", "gone", "measured", "listed"]
        w = csv.writer(f, lineterminator="\n")
        w.writerow(names + ["state_bits"])
        w.writerows([*(c[n] for n in names), f"{b:.5f}"] for c, b in zip(cs, base))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--power-four", type=int, choices=range(len(SCENES)))
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    tags = {t: Tag(a.data, t) for t in CLOCK}
    count = collections.Counter()
    blind = a.coverage or a.power or a.power_four is not None
    cs = cases(a.data, tags, count, outcome=not blind)
    if blind:
        if a.power_four is not None:
            return power_four(cs, a.power_four)
        for k, v in count.items():
            print(f"{k}: {v}")
        coverage(cs)
        if a.power:
            power(cs)
        return
    if not a.out:
        sys.exit("--out FOLDER")
    score(cs, count, a.out, tags, a.data)


if __name__ == "__main__":
    main()
