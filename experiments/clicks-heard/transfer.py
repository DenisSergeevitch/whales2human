"""Score the pulse-spacing split on recordings not used to choose it.

transfer.py DATA_DIR --frame    eligibility only, no outcomes
transfer.py DATA_DIR --score    the frozen test and its checks
DATA_DIR holds S01/retag.csv, Remote/ and S04/ as in remote-shortage-files.tsv.
Voices are told apart by pulse spacing measured in the audio. No role label is read.
"""
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import clicks_heard as c
import remote_shortage as rs
import xlrd

OWN, SEP, WINDOW, MARGIN, MEMORY = .05, .10, 2.0, .1, 60
SEED = 20261223


def shape(gaps):
    s = sum(gaps)
    return [g / s for g in gaps] + [.2 * math.log(s)]


class Types:
    """Nearest labelled S19A coda with the same number of clicks."""
    def __init__(self, path):
        self.by = defaultdict(list)
        for L in c.load(path).values():
            for r in L:
                self.by[len(r["c"])].append((shape(r["gaps"]), r["type"]))

    def __call__(self, gaps):
        v = shape(gaps)
        near = self.by.get(len(gaps) + 1)
        return min((sum((a - b) ** 2 for a, b in zip(v, w)), t) for w, t in near)[1] if near else f"n{len(gaps) + 1}"


def load(data):
    data, typ = Path(data), Types(str(Path(data) / "S01/retag.csv"))
    digests = {}
    for m in ("paired-opening.sha256", "inputs.sha256", "sensor-shape.sha256", "may-audio.sha256"):
        for p, h in rs.manifest(m).items():
            digests.setdefault(p.split("/")[-1], h)
    sheets = sorted((data / "Remote").glob("*.xls")) + [data / f"S04/{t}_Coda_{k}.xls" for t, k in rs.S04_CLIPS]
    recs = {}
    for f in sheets:
        remote = f.parent.name == "Remote"
        sheet = xlrd.open_workbook(rs.checked(f, digests[f.name])).sheet_by_index(0)
        audio = f.with_suffix(".WAV" if remote else ".flac")
        y, rate = rs.prep(rs.checked(audio, digests[audio.name]))
        seen, L = set(), []
        for r in range(0 if remote else 1, sheet.nrows):
            t = [float(v) for v in sheet.row_values(r)[0 if remote else 4:] if v != ""]
            if len(t) < 3 or tuple(t) in seen or any(b <= a for a, b in zip(t, t[1:])):
                continue
            seen.add(tuple(t))
            z = rs.coda(y, rate, t)
            gaps = [b - a for a, b in zip(t, t[1:])]
            L.append(dict(line=r + 1, c=t, gaps=gaps, type=typ(gaps), count=str(len(t)),
                          ipi=z["ipi"] if z["reliable"] else None))
        recs[("remote" if remote else "tag 2018", rs.encounter(f.stem) if remote else f.stem.split("_")[0], f.stem)] = \
            sorted(L, key=lambda q: (q["c"][0], q["line"]))
    return recs


def frame(recs, own=OWN, sep=SEP, margin=MARGIN, label="type"):
    joins, lone, drop = [], [], Counter()
    for key, L in sorted(recs.items()):
        for b in L:
            if b["ipi"] is None:
                drop["B spacing unreliable"] += 1
                continue
            t = b["c"][0]
            prev = [z for z in L if z["ipi"] is not None and abs(z["ipi"] - b["ipi"]) <= own
                    and z["c"][-1] < t and t - z["c"][0] < MEMORY]
            if not prev:
                drop["no own coda in 60 s"] += 1
                continue
            p = prev[-1]
            around = [a for a in L if a is not b and a["c"][0] < t and t - a["c"][-1] < WINDOW]
            near = [a for a in around if a["ipi"] is not None and abs(a["ipi"] - b["ipi"]) > sep]
            if not near:
                if not around:
                    lone.append(dict(tag=key[1], P=p[label], y=b[label]))
                else:
                    drop["only unclear or own codas near"] += 1
                continue
            a = near[-1]
            if c.same_marks(a, b):
                drop["same marks within 5 ms"] += 1
                continue
            if a[label] == p[label]:
                drop["cue equals own previous type"] += 1
                continue
            k = sum(x <= t - margin for x in a["c"])
            joins.append(dict(a=a, b=b, p=p, tag=key[1], date=key[1], rec=key[2], panel=key[0], X=a[label], P=p[label],
                              k=k, full=k == len(a["c"]), y=int(b[label] == a[label]),
                              arm=0 if k <= 1 else 1 if k >= 3 else None, s=(key[0], a[label], p[label])))
    return joins, lone, drop


def expected(joins, lone):
    """Attach q, how often nobody-near codas have the cue's type after the same previous type."""
    ref = defaultdict(Counter)
    for z in lone:
        ref[z["P"]][z["y"]] += 1
    return [dict(j, q=(ref[j["P"]][j["X"]] + .05) / (sum(ref[j["P"]].values()) + 1)) for j in joins if j["arm"] is not None]


def diff(J):
    r = [[j["y"] - j["q"] for j in J if j["arm"] == a] for a in (0, 1)]
    return sum(r[1]) / len(r[1]) - sum(r[0]) / len(r[0]) if all(r) else None


def test(J, rng, n=9999):
    est, arms, hits = diff(J), [j["arm"] for j in J], 0
    for _ in range(n):
        rng.shuffle(arms)
        hits += diff([dict(y=j["y"], q=j["q"], arm=a) for j, a in zip(J, arms)]) >= est - 1e-12
    G = defaultdict(list)
    for j in J:
        G[j["date"]].append(j)
    G = list(G.values())
    v = sorted(x for x in (diff([j for g in rng.choices(G, k=len(G)) for j in g]) for _ in range(1999)) if x is not None)
    big = Counter(j["date"] for j in J).most_common(1)[0][0]
    return est, (hits + 1) / (n + 1), v[int(.05 * len(v))], v[int(.95 * len(v)) - 1], diff([j for j in J if j["date"] != big]), big


def show(joins, lone, drop):
    u = c.usable(joins)
    print("codas set aside", dict(drop), "| lone", len(lone), "| informative joins", len(joins))
    for name, g in (("both panels", u), *((p, [j for j in u if j["panel"] == p]) for p in ("remote", "tag 2018"))):
        print(f"  {name}: usable {len(g)}, blind {sum(j['arm'] == 0 for j in g)}, informed {sum(j['arm'] == 1 for j in g)},",
              f"strata {len({j['s'] for j in g})}, encounters {len({j['date'] for j in g})}, largest", Counter(j["date"] for j in g).most_common(3))
    return u


def main():
    recs, mode = load(sys.argv[1]), sys.argv[2]
    print("recordings", len(recs), "codas", sum(map(len, recs.values())), "with reliable spacing",
          sum(r["ipi"] is not None for L in recs.values() for r in L))
    joins, lone, drop = frame(recs)
    if mode == "--frame":
        show(joins, lone, drop)
        fine = c.usable([dict(j, s=(j["date"],) + j["s"]) for j in joins])
        print("  if strata also held the encounter fixed: usable", len(fine))
        print("  cue and previous types", Counter((j["X"], j["P"]) for j in joins).most_common(12))
    if mode == "--score":
        rng = random.Random(SEED)
        show(joins, lone, drop)
        J = expected(joins, lone)
        est, p, lo, hi, rest, big = test(J, rng)
        v = "REPLICATED" if p <= .05 and est >= .1 and rest > 0 else "NOT REPLICATED" if hi < .1 else "UNRESOLVED"
        for a in (0, 1):
            g = [j for j in J if j["arm"] == a]
            print(("blind", "informed")[a], f"matches {sum(j['y'] for j in g)}/{len(g)}, expected {sum(j['q'] for j in g):.1f}")
        print(f"PRIMARY {est:+.3f} [{lo:+.3f}, {hi:+.3f}] p {p:.4f} without {big} {rest:+.3f} -> {v}")
        lr = sum(math.log((r if j["y"] else 1 - r) / (j["q"] if j["y"] else 1 - j["q"])) for j in J for r in [(.02, .20)[j["arm"]]])
        print(f"likelihood ratio, S19A rates over expected rates: {math.exp(lr):.3g}")
        print("CHECKS (cannot change the verdict)")
        for name, kw in (("own voice within 0.08 ms", dict(own=.08)), ("cue differs by 0.15 ms", dict(sep=.15)),
                         ("0.3 s allowance", dict(margin=.3)), ("click count as type", dict(label="count"))):
            j2, l2, _ = frame(recs, **kw)
            e = test(expected(j2, l2), rng, 999)
            print(f"  {name}: {e[0]:+.3f} [{e[2]:+.3f}, {e[3]:+.3f}] p {e[1]:.3f}")
        for name in ("remote", "tag 2018"):
            g = [j for j in J if j["panel"] == name]
            print(" ", name, [f"{sum(j['y'] for j in g if j['arm'] == a)}/{sum(j['arm'] == a for j in g)}" for a in (0, 1)])
        for name, g in (("unfinished", [j for j in J if j["arm"] and not j["full"]]), ("finished", [j for j in J if j["full"] and j["arm"]])):
            print(f"  informed, cue {name}: {sum(j['y'] for j in g)}/{len(g)}, expected {sum(j['q'] for j in g):.1f}")
        print("LOCATORS recording B-row:A-row:clicks:match")
        print(" ".join(f"{j['rec']} {j['b']['line']}:{j['a']['line']}:{j['k']}:{j['y']}" for j in J))


if __name__ == "__main__":
    main()
