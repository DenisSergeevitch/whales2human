import csv, io, itertools, json, math, sys, zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

root = Path(sys.argv[1]).expanduser()
ATTACH = {"sw05_199a": "2005-07-18 13:05:47", "sw05_199b": "2005-07-18 14:43:15", "sw05_199c": "2005-07-18 16:57:12",
          "sw17_182a": "2017-07-01 17:00:35", "sw17_182b": "2017-07-01 17:17:16",
          "sw17_186a": "2017-07-05 17:03:51", "sw17_186b": "2017-07-05 23:08:53"}
GROUPS = {"2005": ["sw05_199a", "sw05_199b", "sw05_199c"], "182": ["sw17_182a", "sw17_182b"], "186": ["sw17_186a", "sw17_186b"]}
ORIGIN = datetime(2000, 1, 1)
stamp = lambda text: (datetime.fromisoformat(text) - ORIGIN).total_seconds()


def spans(day, texts):
    out = []
    for text in texts:
        lo, hi = (stamp(f"2017-07-{day:02d} {t}") for t in text.split("-"))
        if out and lo < out[-1][1]: lo += 86400
        if hi < lo: hi += 86400
        out.append((lo, hi))
    return out


PERIODS = {"2005": [(-math.inf, math.inf)],
           "182": spans(1, ["17:36-22:18", "22:58:01-00:54", "01:34:01-03:28", "04:08:19-05:39"]),
           "186": spans(5, ["23:40-04:12", "04:52:01-08:32", "09:12:01-10:33"])}

tracks = defaultdict(list)
with zipfile.ZipFile(root / "S101B/Data_Sheet_1.zip") as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
    for r in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
        if r["ind"] not in ATTACH or r["sfromtot"] in ("", "NA") or r["duration"] in ("", "NA") or float(r["duration"]) <= 0:
            continue
        t0, s, d = stamp(ATTACH[r["ind"]]), float(r["sfromtot"]), float(r["duration"])
        num = lambda k: math.nan if r[k] in ("", "NA") else float(r[k])
        tracks[r["ind"]].append(dict(key=r[""], start=round(t0 + s, 3), end=round(t0 + s + d, 3), dur=d,
                                     depth=num("depth_mean"), speed=num("vspeed_mean")))
for t in tracks: tracks[t].sort(key=lambda b: b["start"])


def build(group, shift=0.0):
    periods, cases, lost = PERIODS[group], [], Counter()
    where = lambda b: next((i for i, (lo, hi) in enumerate(periods) if b["start"] >= lo and b["end"] < hi), None)
    moved = {t: [dict(b, start=round(b["start"] + shift, 3), end=round(b["end"] + shift, 3)) for b in tracks[t]] for t in GROUPS[group]}
    for tag in GROUPS[group]:
        own = tracks[tag]
        for i, b in enumerate(own):
            lost["b_ends"] += 1
            if i == 0 or not 0 < round(b["start"] - own[i - 1]["end"], 3) <= 600:
                lost["b_no_previous_gap"] += 1; continue
            found = [(a["end"], other, j) for other in GROUPS[group] if other != tag for j, a in enumerate(moved[other])
                     if 30 <= round(b["start"] - a["end"], 3) <= 600]
            if not found:
                lost["no_other_tag_end"] += 1; continue
            _, other, j = min(found, key=lambda f: (-f[0], f[1]))
            a = moved[other][j]
            if j == 0 or not 0 < round(a["start"] - moved[other][j - 1]["end"], 3) <= 600:
                lost["a_no_previous_gap"] += 1; continue
            place = where(b)
            if place is None or any(where(x) != place for x in (own[i - 1], a, moved[other][j - 1])):
                lost["input_outside_period"] += 1; continue
            if not all(map(math.isfinite, (b["depth"], b["speed"], a["depth"], a["speed"]))):
                lost["missing_movement"] += 1; continue
            if i + 1 == len(own):
                lost["next_unobserved"] += 1; continue
            nxt = own[i + 1]
            if nxt["start"] <= b["end"]:
                lost["next_overlaps"] += 1; continue
            if not periods[place][0] <= nxt["start"] < periods[place][1]:
                lost["next_outside_period"] += 1; continue
            wait = round(nxt["start"] - b["end"], 3)
            gb, ga = (math.log1p(round(x["start"] - y["end"], 3)) for x, y in ((b, own[i - 1]), (a, moved[other][j - 1])))
            h = [gb, math.log1p(b["dur"]), b["depth"], b["depth"] ** 2, b["speed"]]
            c = h + [math.log1p(a["dur"]), a["depth"], a["speed"], abs(b["depth"] - a["depth"]), math.log1p(b["start"] - a["end"])]
            cases.append(dict(tag=tag, key=b["key"], source=other, a=a["key"], a_start=a["start"], gb=gb, ga=ga, h=h, c=c,
                              y=math.log1p(min(wait, 600)), capped=wait > 600, prior=own[i - 1]["end"] < a["start"]))
    return cases, lost


def ridge(X, y):
    X, y = np.array(X), np.array(y)
    mean, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = (X - mean) / sd
    beta = np.linalg.solve(Z.T @ Z + 10 * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return lambda new: y.mean() + (np.array(new) - mean) / sd @ beta


train, train_lost = build("2005")
H = ridge([r["h"] for r in train], [r["y"] for r in train])
C = ridge([r["c"] for r in train], [r["y"] for r in train])
clip = lambda p: np.clip(p, 0, math.log(601))


def errors(rows, gaps=None, sign=1):
    y = np.array([r["y"] for r in rows])
    ga = np.array([r["ga"] for r in rows]) if gaps is None else gaps
    c = C([r["c"] for r in rows])
    f = c + sign * 0.1 * (ga - np.array([r["gb"] for r in rows]))
    return {k: (clip(p) - y) ** 2 for k, p in (("H", H([r["h"] for r in rows])), ("C", c), ("F", f))}


def score(rows, **kw):
    if not rows: return None
    tags = np.array([r["tag"] for r in rows])
    return {k: float(np.mean([e[tags == t].mean() for t in np.unique(tags)])) for k, e in errors(rows, **kw).items()}


def rotation(rows):
    used = {s: sorted({(r["a_start"], r["a"], r["ga"]) for r in rows if r["source"] == s}) for s in {r["source"] for r in rows}}
    sources, actual, good, total = sorted(used), score(rows)["F"], 0, 0
    for offsets in itertools.product(*(range(len(used[s])) for s in sources)):
        turned = {}
        for s, k in zip(sources, offsets):
            n = len(used[s])
            for i, u in enumerate(used[s]): turned[u[1]] = used[s][(i + k) % n][2]
        good += score(rows, gaps=np.array([turned[r["a"]] for r in rows]))["F"] <= actual + 1e-12
        total += 1
    return dict(as_good=good, total=total, share=good / total)


results = {"train": dict(rows=len(train), by_tag=dict(Counter(r["tag"] for r in train)), capped=sum(r["capped"] for r in train),
                         lost=dict(train_lost), in_sample=score(train))}
for day in ("182", "186"):
    rows, lost = build(day)
    out = dict(rows=len(rows), by_tag={t: sum(r["tag"] == t for r in rows) for t in GROUPS[day]},
               capped=sum(r["capped"] for r in rows), lost=dict(lost))
    if rows:
        s = score(rows)
        reuse = Counter(r["a"] for r in rows)
        top = min(reuse, key=lambda k: (-reuse[k], next(r["a_start"] for r in rows if r["a"] == k)))
        prior = [r for r in rows if r["prior"]]
        gain = lambda q: q and q["C"] - q["F"]
        out |= dict(scores=s, by_recipient={t: score([r for r in rows if r["tag"] == t]) for t in GROUPS[day]},
                    improvement_over_C=1 - s["F"] / s["C"], improvement_over_H=1 - s["F"] / s["H"], distinct_a=len(reuse),
                    most_reused=[top, reuse[top]], gain_without_most_reused=gain(score([r for r in rows if r["a"] != top])),
                    prior_pace_rows=len(prior), prior_pace_gain=gain(score(prior)), rotation=rotation(rows),
                    opposite_sign=score(rows, sign=-1)["F"],
                    shifted={k: dict(rows=len(q := build(day, k)[0]), scores=score(q), gain=gain(score(q))) for k in (-10, 10)})
    results[day] = out
print(json.dumps(results, indent=1))
