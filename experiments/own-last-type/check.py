"""Second count for T-5543, written from the text of plan.md. It shares no code with score.py and after.py.
The types come from a logistic regression solved here by Newton's method, the rest is plain Python.

python3 -IB check.py DATA"""

import csv
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("1+1+3", "2+3", "5R1", "5R2")


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [dict(r, row=i) for i, r in enumerate(csv.DictReader(f), 2)]


def shape(r):
    gaps = [float(r["ICI%d" % k]) for k in (1, 2, 3, 4)]
    return [g / sum(gaps) for g in gaps] + [float(r["Duration"])]


def learn(x, y):
    """Smallest of  sum of weighted log losses + half the squared slopes, balanced classes, intercepts free"""
    mid, wide = x.mean(0), x.std(0)
    z = np.hstack([(x - mid) / wide, np.ones((len(x), 1))])
    k, m = len(KINDS), z.shape[1]
    w = len(y) / (k * np.bincount(y, minlength=k))[y]
    hit = np.eye(k)[y]
    beta = np.zeros((k, m))
    ridge = np.diag([1.0] * (m - 1) + [0.0])
    for _ in range(60):
        e = z @ beta.T
        p = np.exp(e - e.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        slope = ((p - hit) * w[:, None]).T @ z + beta @ ridge
        curve = np.zeros((k * m, k * m))
        for i in range(k):
            for j in range(k):
                v = w * p[:, i] * ((i == j) - p[:, j])
                curve[i * m : (i + 1) * m, j * m : (j + 1) * m] = (z * v[:, None]).T @ z + (i == j) * ridge
        step = np.linalg.lstsq(curve, slope.ravel(), rcond=1e-12)[0].reshape(k, m)
        beta -= step
        if abs(step).max() < 1e-10:
            break

    def name(v):
        if any(a < lo or a > hi for a, lo, hi in zip(v, x.min(0), x.max(0))):
            return None
        e = beta @ np.append((np.array(v) - mid) / wide, 1.0)
        p = np.exp(e - e.max())
        p /= p.sum()
        return KINDS[int(p.argmax())] if p.max() >= 0.95 else None

    return name


def bits(pairs):
    """Mutual information in nats of a list of (first, second)"""
    n, both = len(pairs), Counter(pairs)
    one, two = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    return sum(c / n * math.log(c * n / (one[a] * two[b])) for (a, b), c in both.items())


def deal(cases, key, times, rng):
    boxes = defaultdict(list)
    for i, c in enumerate(cases):
        boxes[key(c)].append(i)
    first, second = [c["first"] for c in cases], [c["second"] for c in cases]
    seen = bits(list(zip(first, second)))
    alike = sum(a == b for a, b in zip(first, second))
    high, total, same = 1, 0.0, 0
    for _ in range(times):
        new = second[:]
        for box in boxes.values():
            if len(box) > 1:
                v = [second[i] for i in box]
                rng.shuffle(v)
                for i, x in zip(box, v):
                    new[i] = x
        m = bits(list(zip(first, new)))
        high += m >= seen - 1e-12
        total += m
        same += sum(a == b for a, b in zip(first, new))
    return seen, total / times, high / (times + 1), alike, same / times


def orders(left, n):
    """every different row of n letters out of the stock `left`"""
    if n == 0:
        yield ()
        return
    for k in list(left):
        if left[k]:
            left[k] -= 1
            for rest in orders(left, n - 1):
                yield (k, *rest)
            left[k] += 1


def every_way(cases):
    """exact share of all ways to deal the second types inside one whale and own last call that tell at least as much"""
    box = defaultdict(list)
    for c in cases:
        box[c["one"]].append((c["first"], c["second"]))
    fixed, sums = Counter(), Counter({(): 1})
    for v in box.values():
        if len({a for a, _ in v}) < 2 or len({b for _, b in v}) < 2:
            fixed.update(v)
            continue
        mine = Counter(tuple(sorted(Counter(zip((a for a, _ in v), o)).items())) for o in orders(Counter(b for _, b in v), len(v)))
        new = Counter()
        for x, n in sums.items():
            for y, m in mine.items():
                z = Counter(dict(x))
                z.update(dict(y))
                new[tuple(sorted(z.items()))] += n * m
        sums = new

    def tells(free):
        q = Counter(fixed)
        q.update(dict(free))
        n = sum(q.values())
        one, two = Counter(), Counter()
        for (a, b), k in q.items():
            one[a] += k
            two[b] += k
        return sum(k / n * math.log(k * n / one[a] / two[b]) for (a, b), k in q.items() if k)

    real = Counter((c["first"], c["second"]) for c in cases)
    n = sum(real.values())
    one, two = Counter(c["first"] for c in cases), Counter(c["second"] for c in cases)
    seen = sum(k / n * math.log(k * n / one[a] / two[b]) for (a, b), k in real.items())
    high = sum(m for x, m in sums.items() if tells(x) >= seen - 1e-12)
    return high, sum(sums.values()), len(sums)


def main(folder):
    folder, rng = Path(folder), random.Random(5543)
    people = [r for r in read(folder / "DominicaCodas.csv") if r["Clan"] == "EC1" and "noise" not in r["CodaType"].lower()]
    pupils = [r for r in people if r["CodaType"] in KINDS]
    name = learn(np.array([shape(r) for r in pupils]), np.array([KINDS.index(r["CodaType"]) for r in pupils]))

    talk = defaultdict(list)
    for r in read(folder / "sperm-whale-dialogues.csv"):
        talk[r["REC"].split("_")[0]].append({"row": r["row"], "who": r["Whale"], "at": float(r["TsTo"]), "over": float(r["TsTo"]) + float(r["Duration"]), "kind": name(shape(r)) if r["nClicks"] == "5" else None, "n": int(r["nClicks"]), "gap": float(r["ICI1"])})
    print("learned from", len(pupils), "of", len(people), "· typed", sum(c["kind"] is not None for v in talk.values() for c in v))

    again = set()
    for r in read(ROOT / "tools/coda-pairs.csv"):
        if r["table"] == "dialogues":
            a, b = int(r["line"]), int(r["other_line"])
            again.add(a if r["click_twice"] == str(a) else b)

    stage = defaultdict(list)
    for r in read(ROOT / "experiments/behaviour-labels/bouts.csv"):
        stage["sw" + r["tag"].split("_")[1]].append((int(r["start_s"]), int(r["end_s"]), r["phase"], r["tag"]))

    listed = defaultdict(list)  # calls of S19A by tag, for the conversations of the review
    for r in read(folder / "retag.csv"):
        listed[r["Tag"]].append((float(r["TsTo"]), int(r["nClicks"]), float(r["ICI1"]), r["Bout"]))

    def conversation(call, tag):
        at = call["at"] - (7446.3355 if tag == "sw133a" else 0)
        near = [(abs(t - at), b) for t, n, g, b in listed[tag] if abs(t - at) < 0.05 and n == call["n"] and abs(g - call["gap"]) < 1e-6]
        return min(near)[1] if near else None

    cases, everything = [], []
    for file, calls in sorted(talk.items()):
        calls.sort(key=lambda c: c["at"])
        tag = file[:6]
        year = 2000 + int(stage[tag][0][3][2:4])
        day = str(date(year, 1, 1) + timedelta(days=int(tag[2:5]) - 1))
        found = [conversation(c, tag) for c in calls]
        for i, c in enumerate(calls):
            left = next((b for b in found[i::-1] if b), None)
            right = next((b for b in found[i:] if b), None)
            c["bout"] = found[i] or (left if left == right else None)
        said = {}  # last call of each number in each conversation of S19A
        number, last = 0, {}  # last call of each whale in this conversation, before the first call of the pair
        for i, c in enumerate(calls):
            if i and c["at"] - calls[i - 1]["at"] > 20:
                number, last = number + 1, {}
            if i and calls[i - 1]["who"] != c["who"] and calls[i - 1]["kind"] and c["kind"] and -2 <= c["at"] - calls[i - 1]["over"] <= 5:
                at = c["at"] - (7446.3355 if tag == "sw133a" else 0)
                phase = next((p for a, b, p, _ in stage[tag] if a <= at < b), "")
                case = {"first": calls[i - 1]["kind"], "second": c["kind"], "own": last.get(c["who"], "none") or "another", "file": file, "who": c["who"], "talk": number, "day": day, "phase": phase}
                wears = c["who"] == "1"
                case["one"] = (file, "1", case["own"]) if wears else (tag, c["bout"], c["who"], said.get((c["bout"], c["who"]), "none") or "another")
                case["lost"] = not wears and c["bout"] is None
                case["copy"] = calls[i - 1]["row"] in again or c["row"] in again
                everything.append(case)
                if not (calls[i - 1]["row"] in again and c["row"] in again):
                    cases.append(case)
            last[c["who"]] = c["kind"]
            said[c["bout"], c["who"]] = c["kind"]
    print("pairs", len(everything), "· both-copies rule", len(cases), "· dates", len({c["day"] for c in cases}))

    keys = {
        "mix": lambda c: (c["file"], c["who"]),
        "own": lambda c: (c["file"], c["who"], c["own"]),
        "own+down": lambda c: (c["file"], c["who"], c["own"], c["phase"] == "descent"),
        "own+talk": lambda c: (c["file"], c["talk"], c["who"], c["own"]),
        "own+stage": lambda c: (c["file"], c["who"], c["own"], c["phase"]),
    }
    for title, some in (("as in the preprint", everything), ("both-copies rule", cases)):
        for k, key in keys.items():
            seen, mean, p, alike, same = deal(some, key, 4000, rng)
            print(f"{title:20} {k:10} seen {seen:.4f} · shuffled {mean:.4f} · p {p:.4f} · alike {alike} · expected {same:.1f}", flush=True)
    worst = max((deal([c for c in cases if c["day"] != d], keys["own"], 2000, rng)[2], d) for d in sorted({c["day"] for c in cases}))
    print("own, largest p without one date", worst)
    clear = [c for c in cases if c["own"] in KINDS]
    apart = [c for c in clear if c["own"] != c["first"]]
    print("own and other differ", len(apart), "· repeats its own", sum(c["second"] == c["own"] for c in apart), "· takes the other's", sum(c["second"] == c["first"] for c in apart))
    print("own and other agree", len(clear) - len(apart), "· leaves it", sum(c["second"] != c["own"] for c in clear if c["own"] == c["first"]))
    print("\nAfter the review: numbers of whales without the tag hold inside one conversation of S19A")
    held = [c for c in cases if not c["lost"]]
    for title, some in (("all", held), ("second whale wears the tag", [c for c in held if c["who"] == "1"]), ("second whale is another", [c for c in held if c["who"] != "1"])):
        box = defaultdict(list)
        for c in some:
            box[c["one"]].append(c)
        free = sum(len(v) for v in box.values() if len({c["first"] for c in v}) > 1 and len({c["second"] for c in v}) > 1)
        seen, mean, p, alike, same = deal(some, lambda c: c["one"], 4000, rng)
        print(f"{title:28} pairs {len(some)} · can change {free} · seen {seen:.4f} · shuffled {mean:.4f} · p {p:.4f} · alike {alike} · expected {same:.1f}", flush=True)
    print("\nAfter the second review: every way to deal the types")
    for title, some in (("both-copies rule", held), ("stricter, either copy", [c for c in everything if not c["lost"] and not c["copy"]])):
        high, all_ways, tables = every_way(some)
        seen, mean, p, alike, same = deal(some, keys["own"], 4000, rng)
        print(f"{title:28} pairs {len(some)} · alike {alike} · {high} of {all_ways} ways, {tables} tables, exact p {high / all_ways:.5f} · own as planned p {p:.4f}", flush=True)


main(sys.argv[1])
