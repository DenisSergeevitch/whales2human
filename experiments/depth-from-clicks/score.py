import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
H = ("gap0", "gap", "count0", "count", "level0", "level", "n", "sin", "cos")
E = H + ("height0", "height")
MODELS = {"H": H, "P": H + ("A",), "E": E, "Q": E + ("A",)}


def table(name, rec=None):
    if rec is None:
        stream = (DATA / f"{name}.csv").open()
    else:
        stream = gzip.open(DATA / name / f"{rec}.csv.gz", "rt")
    with stream:
        return list(csv.DictReader(stream))


def valid(x):
    return x and int(x["clicks"]) >= 15 and all(x[k] for k in ("interval", "loud", "height", "bearing"))


def separate(x, y):
    p, q = (math.radians(float(r["height"])) for r in (x, y))
    d = math.radians(float(x["bearing"]) - float(y["bearing"]))
    return math.sin(p)*math.sin(q) + math.cos(p)*math.cos(q)*math.cos(d) <= math.cos(math.pi/12)


def depth(r):
    return int(r["depth"]) if r and r["depth"] else None


def nominate(data, first, m, start, counts):
    t = 60*(m+1)
    phase = math.tau * ((start + t) % 86400) / 86400
    ready = {i: x for i, x in data.get(m, {}).items()
             if valid(x) and i in first and first[i]+150 <= t}
    rows = []
    for i, b in sorted(ready.items()):
        old = data.get(m-1, {}).get(i)
        if not valid(old):
            continue
        peers = sorted(j for j, a in ready.items() if j != i and a["depth"] and separate(a, b))
        counts["histories"] += 1
        if not peers:
            counts["no peer"] += 1
            continue
        rows.append(dict(m=m, B=i, peers=" ".join(map(str, peers)), n=len(peers),
                         gap0=float(old["interval"]), gap=float(b["interval"]),
                         count0=int(old["clicks"]), count=int(b["clicks"]),
                         level0=float(old["loud"]), level=float(b["loud"]),
                         height0=int(old["height"]), height=int(b["height"]),
                         sin=math.sin(phase), cos=math.cos(phase),
                         A=fmean(depth(ready[j]) for j in peers)))
    return rows


def sample(develop):
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in table("days")}
    counts = Counter()
    rows = []
    for rec in sorted(r["recorder"] for r in table("recorders") if r["recorder"].startswith("BLE")):
        files = {r["recording"]: r for r in table("recordings", rec)
                 if (r["recording"] < "2019") == develop}
        if not files:
            continue
        first = defaultdict(dict)
        for r in table("whales", rec):
            if r["recording"] in files and int(r["steady"]) >= 60 and .5 <= float(r["uneven"] or -1) < 10:
                first[r["recording"]][int(r["whale"])] = int(r["first"])
        data = defaultdict(lambda: defaultdict(dict))
        for r in table("minutes", rec):
            if r["recording"] in files:
                data[r["recording"]][int(r["minute"])][int(r["whale"])] = r
        for file, minutes in sorted(data.items()):
            info = files[file]
            kind = kinds[rec, file[:8]]
            counts["files with tracks"] += 1
            if float(info["fit"] or -1) < 70 or kind == "other":
                counts["excluded files"] += 1
                continue
            stamp = datetime.strptime(file, "%Y%m%dT%H%M%SZ")
            start = stamp.hour*3600 + stamp.minute*60 + stamp.second
            length = int(info["seconds"]) // 60
            for m in range(1, length-1):
                group = nominate(minutes, first[file], m, start, counts)
                prefix = {k: v for k, v in minutes.items() if k <= m}
                assert group == nominate(prefix, first[file], m, start, Counter())
                prefix[m+1] = {i: dict(x, depth="1", height="89", clicks="100")
                               for i, x in minutes.get(m, {}).items()}
                assert group == nominate(prefix, first[file], m, start, Counter())
                for r in group:
                    b = r["B"]
                    known = any(minutes.get(k, {}).get(b, {}).get("depth") for k in range(m+1))
                    rows.append(dict(rec=rec, file=file, day=stamp.toordinal(), kind=kind, **r,
                                     current=depth(minutes[m][b]), cold=not known,
                                     y=depth(minutes.get(m+1, {}).get(b)),
                                     late=depth(minutes.get(m+2, {}).get(b)) if m+2 < length else None))
    groups = {}
    prev = 0
    for d in sorted({r["day"] for r in rows}):
        if d-prev > 1:
            block = datetime.fromordinal(d).strftime("%Y%m%d")
        groups[d] = block
        prev = d
    for r in rows:
        r["block"] = groups[r["day"]]
    print("development" if develop else "evaluation", counts, "issued", len(rows))
    return rows


def recording(r):
    return r["rec"], r["file"]


def weights(rows):
    counts = Counter(map(recording, rows))
    return [1 / (len(counts)*counts[recording(r)]) for r in rows]


def dot(x, y):
    return math.fsum(a*b for a, b in zip(x, y))


def solve(a, b):
    n = len(b)
    for i in range(n):
        for j in range(i+1, n):
            factor = a[j][i] / a[i][i]
            for k in range(i, n):
                a[j][k] -= factor * a[i][k]
            b[j] -= factor * b[i]
    for i in reversed(range(n)):
        b[i] = (b[i]-dot(a[i][i+1:], b[i+1:])) / a[i][i]
    return b


def fit(rows, keys, penalty):
    w = weights(rows)
    y = [r["y"] for r in rows]
    center = dot(w, y)
    y = [v-center for v in y]
    means, scales, columns = [], [], []
    for k in keys:
        col = [r[k] for r in rows]
        mu = dot(col, w)
        x = [v-mu for v in col]
        sd = math.sqrt(dot(w, [v*v for v in x])) if min(col) != max(col) else 0
        means.append(mu)
        scales.append(sd)
        columns.append([v/sd if sd else 0 for v in x])
    weighted = [[a*b for a, b in zip(col, w)] for col in columns]
    gram = [[dot(x, z) + (penalty if i == j else 0) for i, z in enumerate(columns)]
            for j, x in enumerate(weighted)]
    beta = solve(gram, [dot(x, y) for x in weighted])
    slopes = [v/s if s else 0 for v, s in zip(beta, scales)]
    return center-dot(means, slopes), dict(zip(keys, slopes))


def predict(train, test, penalty):
    cue = {}
    for model, keys in MODELS.items():
        intercept, coef = fit(train, keys, penalty)
        for r in test:
            r[model] = intercept + math.fsum(r[k]*coef[k] for k in keys)
        if "A" in coef:
            cue[model] = coef["A"]
    return cue


def observed(rows):
    return [r for r in rows if r["y"] is not None]


def loss(r, target="y"):
    return [(r[k]-r[target])**2 for k in MODELS]


def average(rows, target="y"):
    w = weights(rows)
    return [dot(col, w) for col in zip(*(loss(r, target) for r in rows))]


def effects(errors):
    h, p, e, q = errors
    return (h-p)/h, (h-p-e+q)/h, (e-q)/e


def show(name, rows, target="y"):
    if not rows:
        print(name, "empty")
        return
    errors = average(rows, target)
    print(name, len(rows), len(set(map(recording, rows))), len({r["block"] for r in rows}),
          *(round(math.sqrt(v), 3) for v in errors), *(round(v, 6) for v in effects(errors)))
    return errors


def develop(train):
    scores = []
    blocks = sorted({r["block"] for r in train})
    for penalty in (.01, .1, 1):
        for b in blocks:
            predict([r for r in train if r["block"] != b],
                    [r for r in train if r["block"] == b], penalty)
        h, p, e, q = show(f"cv {penalty}", train)
        scores.append((h+e, -penalty))
    choice = -min(scores)[1]
    print("chosen", choice, "A slopes", predict(train, [], choice))
    return choice


def vector_mean(values):
    return [fmean(c) for c in zip(*values)]


def intervals(rows):
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["block"], recording(r)].append(loss(r))
    by_block = defaultdict(list)
    for (b, _), vals in by_file.items():
        by_block[b].append(vector_mean(vals))
    keys = sorted(by_block)
    sums = [[len(by_block[b]), *(sum(c) for c in zip(*by_block[b]))] for b in keys]
    print("equal blocks", effects(vector_mean([vector_mean(by_block[b]) for b in keys])))
    print("equal rows", effects(vector_mean(list(map(loss, rows)))))
    def pooled(draw):
        n, *errors = map(sum, zip(*draw))
        return effects([v/n for v in errors])
    leave = [pooled(sums[:i]+sums[i+1:])[0] for i in range(len(keys))]
    print("leave one", keys[leave.index(min(leave))], min(leave), max(leave))
    rng = random.Random(2331)
    draws = [pooled(rng.choices(sums, k=len(keys))) for _ in range(20000)]
    bounds = [(v[499], v[19499]) for v in map(sorted, zip(*draws))]
    print("intervals S T over_E", bounds)
    return min(leave), bounds


def decoys(rows, beta):
    donor = defaultdict(list)
    for r in rows:
        donor[r["rec"], r["day"]].append(r["A"])
    moments = {}
    for rec, day in donor:
        values = [v for (k, d), vals in donor.items() if k == rec and abs(d-day) >= 7 for v in vals]
        if values:
            mu = fmean(values)
            moments[rec, day] = mu, fmean((v-mu)**2 for v in values)
    matched = []
    for r in rows:
        key = r["rec"], r["day"]
        r["other_day_mse"] = None
        if key in moments and r["y"] is not None:
            mu, var = moments[key]
            error = r["P"] - r["y"] + beta*(mu-r["A"])
            r["other_day_mse"] = error**2 + beta**2*var
            matched.append(r)
    actual = average(matched)[1]
    other = dot(weights(matched), [r["other_day_mse"] for r in matched])
    print("decoy rows, actual and other RMSE", len(matched), math.sqrt(actual), math.sqrt(other))
    return actual < other


def evaluate(train, penalty, path):
    if penalty != 1:
        raise ValueError("development choice changed")
    rows = sample(False)
    slopes = predict(train, rows, penalty)
    scored = observed(rows)
    print("coverage (deeper, observed)", sorted(Counter((r["A"] >= 500, r["y"] is not None) for r in rows).items()))
    for part in (rows, scored):
        print("rows, times, tracks, files, dates", len(part),
              *(len({(recording(r), r[k]) for r in part}) for k in ("m", "B")),
              len(set(map(recording, part))), len({r["day"] for r in part}))
    s, t, _ = effects(show("test", scored))
    for k in ("rec", "block"):
        for label in sorted({r[k] for r in scored}):
            show(label, [r for r in scored if r[k] == label])
    show("sperm", [r for r in scored if r["kind"] == "sperm"])
    show("loud", [r for r in scored if r["level"] >= 20])
    show("omit tilt months", [r for r in scored if r["file"][:6] not in ("201910", "201911")])
    show("missing", [r for r in scored if r["current"] is None])
    show("no earlier depth", [r for r in scored if r["cold"]])
    known = [r for r in scored if r["current"] is not None]
    show("known", known)
    print("repeat current RMSE", math.sqrt(dot(weights(known), [(r["y"]-r["current"])**2 for r in known])))
    show("two ahead", [r for r in rows if r["late"] is not None], "late")
    leave, bounds = intervals(scored)
    beats = decoys(rows, slopes["P"])
    for r in rows:
        r["gain"] = None if r["y"] is None else loss(r)[0] - loss(r)[1]
    for fn in (min, max):
        r = fn(scored, key=lambda x: x["gain"])
        print(fn.__name__, *(r[k] for k in ("rec", "file", "m", "B", "peers", "A", "H", "P", "y", "gain")))
    lead = s >= .05 and bounds[0][0] > 0 and leave > 0 and slopes["P"] > 0 and beats
    print("depth", "lead" if lead else "retire" if s <= 0 else "inconclusive")
    print("attenuation", "passes" if lead and t > 0 and bounds[1][0] > 0 else "not established")
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["develop", "evaluate"])
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if hashlib.sha256((HERE.parents[1] / name).read_bytes()).hexdigest() != sha:
            raise ValueError(name)
    print("rows files blocks RMSE(H P E Q) S T gain_over_E")
    train = observed(sample(True))
    penalty = develop(train)
    if args.step == "evaluate":
        if not args.rows:
            parser.error("evaluation needs --rows")
        evaluate(train, penalty, args.rows)


if __name__ == "__main__":
    main()
