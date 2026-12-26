"""Which of our timing tests notice two birds that answer each other, and which are fooled by two lonely birds? (plan.md)

  score.py made-up [SETS]              invented birds only, no real call is read
  score.py counts DIR                  how many recordings there are, nothing on two birds together
  score.py same                        the sped-up steps against the committed ones, invented birds
  score.py score DIR OUT TEST [SETS]   the frozen score of one test, one line per set into OUT/TEST.jsonl
  score.py whales S19A.csv OUT TEST [SETS]   the same on tagged whales that never met
  score.py table OUT                   the table

DIR holds labelled_vocalization_data.csv and experimental_conditions.csv (figshare 29329889). NumPy, SciPy for T-866.
The nine tests are the committed programs, imported and not changed. Only the number of random draws is lowered (DRAWS).
"""
import collections
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fast  # noqa: E402
SHA = {"labelled_vocalization_data.csv": "e1eb57d11f3228fe4f7f8d478d9edd61e08d95f5fa4cb385f4e0c5c3200f9648",
       "experimental_conditions.csv": "1666c028d45c3227299cbeb5141b4d2f4e221e7dcfd19b26f5a34d30828cd649"}
LENGTH, LEAST, PAIRS, DATES = 900., 10, 16, 7
BIRD = 2.428                      # s, median gap from call to call of one lonely bird, gaps under 30 s
USUAL = {"T-124": 4.444, "T-465": 4.444, "T-548": 4.444, "T-866": 4.444, "T-178": 4.393, "T-1027": 4.393,
         "T-2381": .202, "T-2408": 1., "T-2573": 1.}     # the same number in the recordings each test was made for
KINDS = ("lonely", "strangers", "split", "wrong names", "shared pauses", "planted 10%", "planted 30%",
         "real", "real thinned", "real backwards", "real, seconds kept", "lonely, seconds kept")


def module(path):
    spec = importlib.util.spec_from_file_location(path.replace("/", "_").replace("-", "_")[:-3], HERE / path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str((HERE / path).parent))
    spec.loader.exec_module(m)
    return m


# ---------- birds: a call is (start, end) in s from the start of a 15 min recording ----------

def read(folder):
    """alone: [(bird, phase, session, calls)], real: [(bird, bird, session, calls, calls)], company: like alone."""
    got = {}
    for name, sha in SHA.items():
        raw = (Path(folder) / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == sha, name
        got[name] = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    where = {r[k].strip(): int(r["session"]) for r in got["experimental_conditions.csv"]
             for k in ("partname_pre", "partname_exp", "partname_post")}
    by = collections.defaultdict(list)
    for r in got["labelled_vocalization_data.csv"]:
        if r["type"] == "call":
            by[where[r["part"].strip()], r["phase"], r["id"]].append((float(r["onset"]), float(r["offset"])))
    by = {k: sorted(v) for k, v in by.items() if len(v) >= LEAST}
    alone = [(b, p, s, v) for (s, p, b), v in sorted(by.items()) if p != "F2F"]
    both = collections.defaultdict(list)
    for (s, p, b), v in sorted(by.items()):
        if p == "F2F":
            both[s].append((b, v))
    real = [(v[0][0], v[1][0], s, v[0][1], v[1][1]) for s, v in sorted(both.items()) if len(v) == 2]
    company = [x for a, b, s, u, v in real for x in ((a, "F2F", s, u), (b, "F2F", s, v))]
    return dict(alone=alone, real=real, company=company)


def invented(seed, link=0.):
    """Six invented birds: quick rows of calls between slow gaps, their own pace, a fading interest, no partner."""
    rng = random.Random(seed)
    pace = {b: rng.uniform(6, 25) for b in "abcdef"}

    def bird(b):
        t, out, quick = rng.uniform(0, 20), [], rng.uniform(.2, .6)
        while t < LENGTH - 1:
            out.append((t, t + rng.uniform(.015, .035)))
            t += rng.uniform(.15, .5) if rng.random() < quick else .2 + rng.expovariate(1 / (pace[b] * (1 + t / LENGTH)))
        return out
    alone = [(b, p, s, bird(b)) for s, b in enumerate("abcdef" * 6) for p in ("PRE", "POST")]
    real = []
    for s in range(32):
        a, b = rng.sample("abcdef", 2)
        real.append((a, b, s, *mutual(bird(a), bird(b), link, rng)))
    return dict(alone=alone, real=real, company=[x for a, b, s, u, v in real for x in ((a, "F2F", s, u), (b, "F2F", s, v))])


def spells(path):
    """Tagged sperm whales one by one: runs of 10 or more codas of a wearer, no pause above 60 s. Counted from the first coda."""
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    by, out = collections.defaultdict(list), []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["Focal"] in ("1", "1.0"):
            a = float(r["TsTo"])
            by[r["Tag"], r["Date"].replace("מרץ", "03").replace("מאי", "05")].append((a, a + max(.05, sum(float(r[f"ICI{k}"] or 0) for k in range(1, min(40, int(float(r["nClicks"]))))))))
    for (tag, date), v in sorted(by.items()):
        v, run = tidy(v), []
        for c in v + [(math.inf, math.inf)]:
            if run and c[0] - run[-1][0] > 60:
                if len(run) >= LEAST:
                    out.append((tag, "tag", date, [(a - run[0][0], e - run[0][0]) for a, e in run]))
                run = []
            run.append(c)
    return out


def tidy(calls):
    """In order, and no call of a bird before the end of its last one."""
    out = []
    for a, b in sorted(calls):
        if not out or a > out[-1][1] + .02:
            out.append((a, b))
    return out


def answered(u, v, share, rng):
    """After `share` of the calls of u the next call of v within 30 s is moved to 0.15 to 0.35 s after the end of that call."""
    v = list(v)
    for a, e in u:
        if rng.random() < share:
            j = next((i for i, x in enumerate(v) if x[0] > a), None)
            if j is not None and v[j][0] - a < 30:
                t = e + rng.uniform(.15, .35)
                v[j] = (t, t + v[j][1] - v[j][0])
                v.sort()
    return tidy(v)


def mutual(u, v, share, rng):
    v = answered(u, v, share, rng)
    return answered(v, u, share, rng), v


def glued(trains, rng, want=PAIRS):
    """`want` pairs of different birds from different sessions, both from the same phase, no recording twice."""
    while True:
        pool, out = rng.sample(trains, len(trains)), []
        while pool and len(out) < want:
            x = pool.pop()
            y = next((y for y in pool if y[0] != x[0] and y[2] != x[2] and y[1] == x[1]), None)
            if y:
                pool.remove(y)
                out.append((x[3], y[3]))
        if len(out) == want:
            return out


def thin(calls, n, rng):
    return sorted(rng.sample(calls, n)) if len(calls) > n else calls


def make(data, kind, seed):
    """One set: PAIRS pairs of call lists."""
    base = {"lonely, seconds kept": "lonely", "real, seconds kept": "real"}.get(kind, kind)
    rng = random.Random(f"{base} {seed}")
    if base.startswith("real"):
        rng = random.Random(f"real {seed}")          # the same sessions for all kinds of real pairs
        pairs = [(u, v) if rng.random() < .5 else (v, u) for _, _, _, u, v in rng.sample(data["real"], PAIRS)]
        if base == "real thinned":
            pairs = [(thin(u, len(x), rng), thin(v, len(y), rng)) for (u, v), (x, y) in zip(pairs, glued(data["alone"], rng))]
        if base == "real backwards":
            pairs = [tuple(sorted((LENGTH - e, LENGTH - a) for a, e in x) for x in p) for p in pairs]
        return pairs
    if base == "strangers":
        return glued(data["company"], rng)
    if base == "split":
        out = []
        for x in rng.sample([x[3] for x in data["alone"] if len(x[3]) >= 2 * LEAST], PAIRS):
            coin = [rng.random() < .5 for _ in x]
            out.append(([c for c, k in zip(x, coin) if k], [c for c, k in zip(x, coin) if not k]))
        return out
    pairs = glued(data["alone"], rng)
    if base == "wrong names":
        new = []
        for u, v in pairs:
            swap = [[c for c in x if rng.random() < .1] for x in (u, v)]
            new.append((tidy([c for c in u if c not in swap[0]] + swap[1]), tidy([c for c in v if c not in swap[1]] + swap[0])))
        return new
    if base == "shared pauses":
        new = []
        for u, v in pairs:
            t, holes = rng.uniform(0, 40), []
            while t < LENGTH:
                holes.append((t, t + rng.uniform(10, 30)))
                t = holes[-1][1] + rng.uniform(20, 60)
            new.append(tuple([c for c in x if not any(a <= c[0] < b for a, b in holes)] for x in (u, v)))
        return new
    if base.startswith("planted"):
        return [mutual(u, v, float(base[8:-1]) / 100, rng) for u, v in pairs]
    return pairs


# ---------- the tests. Each gets the pairs in its own time and returns notice (p <= .05, uniform), yes (the page's own
# rule), side (+1 more than chance, -1 fewer), size (its own number) ----------

def two(low, high):
    return min(1., 2 * min(low, high))


def out_of(p, yes, side, size, **more):
    return dict(p=None if p is None else round(float(p), 4), notice=bool(p is not None and p <= .05), yes=bool(yes), side=int(side),
                size=None if size is None or size != size else round(float(size), 4), **more)


def t124(pairs, seed):
    """T-124: quick changes of caller, within 2 s after the end of a call, against each caller's own gaps dealt anew."""
    m = M("reply_direction.py")
    m.DRAWS, tags = 100, {}
    for i, (u, v) in enumerate(pairs):
        tags[f"s{i:02d}"] = sorted([dict(s=a, d=e - a, spk=k, date=f"d{i % DATES}") for x, k in ((u, "W"), (v, "O")) for a, e in x],
                                   key=lambda c: c["s"])
    obs, exp = m.per_date(tags, seed)
    keep = [x for x in sorted(obs) if sum(obs[x]["W"]) >= 10 and sum(obs[x]["N"]) >= 10]
    if len(keep) < 3:
        return out_of(None, False, 0, None)
    r, rng, boot = m.ratios(obs, exp, keep), random.Random(1), {"W": [], "N": []}
    for _ in range(500):
        q = m.ratios(obs, exp, [rng.choice(keep) for _ in keep])
        for d in "WN":
            boot[d].append(q[d][2])
    ci = {d: np.nanquantile(boot[d], (.025, .975)) for d in "WN"}
    lo, hi = ci["W"]
    yes = r["W"][2] < .8 and r["N"][2] < .8 and ci["W"][1] < 1 and ci["N"][1] < 1
    return out_of(.04 if lo > 1 or hi < 1 else 1., yes, 1 if r["W"][2] > 1 else -1, r["W"][2])


def rows(m, pairs, **more):
    out, line = [], 2
    for i, p in enumerate(pairs):
        for x, focal in zip(p, (1, 0)):
            for a, e in x:
                out.append(m.make_row(line, f"s{i:02d}", 2, [f"{e - a:.6f}"], f"{a:.6f}", focal, f"2020-01-{i + 1:02d}"))
                line += 1
    return out


def cycle(path, pairs, want, kw):
    m, text = M(path), []
    if not hasattr(m, "slow"):
        fast.patch(m)
    r = m.analyse(rows(m, pairs), R=99, out=lambda *a: text.append(" ".join(map(str, a))), **kw)
    line = next(x for x in text if x.startswith("rotations"))
    p = {k: float(line.split(k)[1].split()[0].strip(",")) for k in ("p_lower", "p_upper")}
    return out_of(two(p["p_lower"], p["p_upper"]), r["verdict"] == want, np.sign(r["beta"][0]), math.exp(r["beta"][0]))


def t465(pairs, seed):
    """T-465: starts in the 2 s after the other's call ends, given the time since the caller's own last call."""
    return cycle("own_cycle.py", pairs, "supported", {})


def t548(pairs, seed):
    """T-548: starts in the 1 s after the other's call begins, given the time since the caller's own last call."""
    return cycle("join_cycle.py", pairs, "supported", dict(sens=False))


def t178(pairs, seed):
    """T-178: is the wait for the next call longer or shorter when the other called late in the wait?"""
    m, data = M("phase_response.py"), {}
    for i, p in enumerate(pairs):
        calls = sorted(((2 + 10000 * k + j, k, a, e) for k, x in enumerate(p) for j, (a, e) in enumerate(x)), key=lambda c: c[2])
        t0, t1 = calls[0][2] - 1., max(c[3] for c in calls) + 1.
        if t1 - t0 >= m.MIN_SPAN:
            data[f"d{i % DATES}", f"s{i:02d}"] = calls, t0, t1 - t0
    try:
        word, late, _, (lo, hi), _, _ = m.verdict(m.day_cells(*m.collect(data)), dev=False)
    except IndexError:                      # no late cue on too many dates, the program itself stops
        return out_of(None, False, 0, None)
    return out_of(.04 if lo > 0 or hi < 0 else 1., word == "supported", 1 if late > 0 else -1, late)


def t866(pairs, seed):
    """T-866, its timing part: do the other's calls improve a forecast of the next call, second by second?"""
    m, out = M("omnibus_granger.py"), []
    m.DEV = {f"s{i:02d}": f"d{i % DATES}" for i in range(len(pairs))}
    size = collections.Counter()
    for i, p in enumerate(pairs):
        size[f"d{i % DATES}"] += len(p[0])
        for x, own in zip(p, (True, False)):
            out += [dict(row=len(out) + j, tag=f"s{i:02d}", rec="r", date=f"d{i % DATES}", focal=own, start=a, end=e, n=2, dur=e - a)
                    for j, (a, e) in enumerate(x)]
    m.LARGEST = size.most_common(1)[0][0]
    if not hasattr(m, "whole"):          # its third model, on the form of calls, is not asked here and would double the time
        m.whole = m.score
        m.score = lambda o, f, c, a, b, models: (lambda r: {k: r[k if k != "M3" else "M2"] for k in models})(
            m.whole(o, f, c, a, b, [k for k in models if k != "M3"] or ["M2"]) if models != ["M3"] else {"M2": np.zeros(len(o))})
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        v = m.run(out, 39, seed, False)[3]
    f = next(x for x in text.getvalue().splitlines() if x.startswith("timing ")).split()
    return out_of((1 + round(39 * float(f[6]))) / 40, v["timing"].startswith("supported"), 1, float(f[2]))


def t1027(pairs, seed):
    """T-1027: does the pattern of lags between two callers differ from the same callers displaced by 2 to 10 s?"""
    m, ex = M("voice_dependence.py"), {}
    m.FLIPS = 2000
    for i, p in enumerate(pairs):
        x = {str(k): [(a, e - a, 2) for a, e in v] for k, v in enumerate(p) if len(v) >= m.MIN_ROLE_CODAS}
        every = [c[0] for v in x.values() for c in v]
        if len(x) == 2 and max(every) - min(every) >= m.MIN_SPAN:
            ex[f"s{i:02d}"] = f"d{i % DATES}", x
    z, real, twin = m.family(ex, m.SHIFTS["conventional"], 49, seed)
    s = m.held_out_scores(z, ex, m.GROUPS["primary"])
    p, near = m.p_upper(list(s.values())), m.p_upper(list(m.held_out_scores(z, ex, m.GROUPS["control"]).values()))
    day = collections.defaultdict(list)
    for k, v in s.items():
        day[ex[k][0]].append(v)
    big = max(day, key=lambda d: len(day[d]))
    yes = near < .05 and p < .05 and sum(np.mean(v) > 0 for v in day.values()) >= 5 and np.mean([x for d in day if d != big for x in day[d]]) > 0
    return out_of(p, yes, 1, np.mean(list(s.values())), near=bool(near <= .05), ratio=round(real[0] / twin[0], 3) if twin[0] else None)


def t2381(pairs, seed, near=True):
    """T-2381: more changes of caller within 3 s than after moving each caller by 1 to 5 s (near) or anywhere (whole)?"""
    m, rng, hit = M("kogia-alternation/score.py"), random.Random(seed), []
    for u, v in pairs:
        seq = sorted([(a, 0) for a, _ in u] + [(a, 1) for a, _ in v])
        hit.append(m.p_value(seq, LENGTH * USUAL["T-2381"] / BIRD if t2381.scaled else LENGTH, near, rng, 100)[2] <= .05)
    n = sum(hit)       # four or more of 16: 1% by chance if a pair says yes in 5%, 3% if in 8%, as in invented birds
    return out_of(.03 if n >= 4 else 1., n >= len(pairs) / 2, 1, n / len(pairs))


def t2381w(pairs, seed):
    return t2381(pairs, seed, False)


def t2408(pairs, seed):
    """T-2408: does a caller that was quiet for 10 s begin within 5 s of the other's call? Chance: moved by 8 to 16 s."""
    m, hi = M("humpback-reply/reply.py"), LENGTH * (USUAL["T-2408"] / BIRD if t2381.scaled else 1)
    ps = [(str(i), *(np.array([(a, e, 9.) for a, e in x]).reshape(-1, 3) for x in p), 0., hi) for i, p in enumerate(pairs)]
    r = m.score(ps, np.random.default_rng(seed), draws=1000)
    null = np.array([x[4] for x in r["rows"]])
    k = np.random.default_rng(seed).integers(0, null.shape[1], (1000, len(null)))
    low = (1 + (null[np.arange(len(null))[None, :], k].sum(1) <= r["O"]).sum()) / 1001
    return out_of(two(low, r["p"]), r["p"] <= .01 and r["ratio"] >= 1.25, 1 if r["ratio"] > 1 else -1, r["ratio"], starts=int(r["n"]))


def t2573(pairs, seed):
    """T-2573: do runs of calls begin within 4 s after the other's call? Chance: moved by 20 to 120 s. Five groups, as there."""
    import pandas as pd
    m, groups = M("hump-answer/score.py"), {}
    m.rng = np.random.default_rng(seed)
    long = LENGTH * (USUAL["T-2573"] / BIRD if t2381.scaled else 1)
    for g in range(5):                                  # sessions laid end to end, or the shifts would run off the recording
        c = [(a + k * long, e + k * long, w) for k, p in enumerate(pairs[g::5]) for w, x in zip("ab", p) for a, e in x]
        groups[str(g)] = m.trains(pd.DataFrame(sorted(c), columns=["t", "end", "who"]), ["a", "b"], True)
    real, mean, _, p, each = m.score(groups, 1000)
    same = sum(np.sign(a - b) == np.sign(real - mean) for a, b, _ in each.values())
    return out_of(p, p < .05 and same >= 4 and real > mean, 1 if real > mean else -1, real / mean if mean else None)


TESTS = {"T-124": t124, "T-178": t178, "T-465": t465, "T-548": t548, "T-866": t866, "T-1027": t1027,
         "T-2381": t2381, "T-2381 whole": t2381w, "T-2408": t2408, "T-2573": t2573}
_mods = {}


def M(path):
    if path not in _mods:
        _mods[path] = module(path)
    return _mods[path]


def run(test, data, kind, seed):
    t2381.scaled = not kind.endswith("seconds kept")
    f = USUAL[test.split()[0]] / BIRD if t2381.scaled else 1.
    pairs = [tuple([(a * f, e * f) for a, e in x] for x in p) for p in make(data, kind, seed)]
    return TESTS[test](pairs, seed)


def share(rows, key):
    return sum(r[key] for r in rows) / len(rows)


def summary(rows, name):
    d = [r["size"] for r in rows if r["size"] is not None]
    print(f"  {name:22s} sets {len(rows):4d}  notices {share(rows, 'notice'):5.1%}  says yes {share(rows, 'yes'):5.1%}  "
          f"more than chance in {np.mean([r['side'] > 0 for r in rows if r['notice']]) if any(r['notice'] for r in rows) else math.nan:4.0%} of these  "
          f"no answer {np.mean([r['p'] is None for r in rows]):4.0%}  middle size {np.median(d) if d else math.nan:.2f}"
          + (f"  close starts seen {share(rows, 'near'):.1%}" if "near" in rows[0] else ""), flush=True)


def main():
    mode = sys.argv[1]
    if mode == "made-up":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        only = sys.argv[3].split(",") if len(sys.argv) > 3 else TESTS
        for test in only:
            t = time.time()
            print(test, flush=True)
            for kind, link in (("lonely", 0.), ("shared pauses", 0.), ("split", 0.), ("planted 10%", 0.), ("planted 30%", 0.), ("real", .3)):
                summary([run(test, invented(1000 + i, link), kind, i) for i in range(n)], kind + (" (30% answered)" if link else ""))
            print(f"  {(time.time() - t) / (6 * n):.1f} s a set", flush=True)
    elif mode == "same":
        for test in ("T-465", "T-548"):
            for i, kind in enumerate(("lonely", "planted 30%", "split")):
                a = run(test, invented(i), kind, i)
                m = M("own_cycle.py" if test == "T-465" else "join_cycle.py")
                quick, (m.design, m.fit) = (m.design, m.fit), m.slow
                b = run(test, invented(i), kind, i)
                m.design, m.fit = quick
                print(test, kind, "same" if a == b else "DIFFERENT", a, b, flush=True)
    elif mode == "counts":
        d = read(sys.argv[2])
        for k in ("alone", "company"):
            n = [len(x[3]) for x in d[k]]
            print(k, "recordings", len(n), "calls", sum(n), "mean", round(np.mean(n), 1), "median", np.median(n), dict(collections.Counter(x[0] for x in d[k])))
        print("sessions with both birds", len(d["real"]), "pairs of birds", len({tuple(sorted(x[:2])) for x in d["real"]}))
    elif mode == "score":
        data, out, test, n = read(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5])
        with open(out / f"{test.replace(' ', '-')}.jsonl", "w") as f:
            for kind in KINDS:
                for i in range(n if kind in KINDS[:2] + ("real", "real thinned") else n // 2):
                    f.write(json.dumps(dict(kind=kind, seed=i, **run(test, data, kind, i))) + "\n")
                    f.flush()
    elif mode == "whales":
        data, out, test, n = spells(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5])
        print("spells", len(data), "tags", len({x[0] for x in data}), "dates", len({x[2] for x in data}), "codas", sum(len(x[3]) for x in data))
        t2381.scaled = False
        with open(out / f"{test.replace(' ', '-')}-whales.jsonl", "w") as f:
            for i in range(n):
                rng, late = random.Random(f"whales {i}"), 0
                pairs = [(u, [(a + late, e + late) for a, e in v]) for u, v in glued(data, rng, 24) for late in [rng.uniform(0, 10)]]
                f.write(json.dumps(dict(kind="whales that never met", seed=i, **TESTS[test](pairs, i))) + "\n")
                f.flush()
    elif mode == "table":
        for test in [x + y for x in TESTS for y in ("", "-whales")]:
            p = Path(sys.argv[2]) / f"{test.replace(' ', '-')}.jsonl"
            if p.exists():
                by = collections.defaultdict(list)
                for line in open(p):
                    r = json.loads(line)
                    by[r["kind"]].append(r)
                print(test)
                for kind in (*KINDS, "whales that never met"):
                    if by[kind]:
                        summary(by[kind], kind)


if __name__ == "__main__":
    main()
