"""Audit placement of a fixed probability adjustment, using exact fractions."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

TABLE = Path(__file__).resolve().parents[1] / "rise-clock/results.txt"
DIGEST = "ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808"
D = F(1, 5)


@dataclass(frozen=True)
class Tick:
    tag: str
    time: int
    flag: int
    side: int
    low: int
    prior: int
    p: F
    run: int = 0

    @property
    def date(self):
        return self.tag[:-1]

    @property
    def y(self):
        return int(self.side == 1)


def read():
    raw = TABLE.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected T-5480 table")
    rows = []
    for line in raw.decode().splitlines():
        if line.startswith("case sw"):
            _, tag, t, c, side, low, prior, p, *_ = line.split()
            rows.append(Tick(tag, *map(int, (t, c, side, low, prior)), F(p)))
    assert len(rows) == len({(r.tag, r.time) for r in rows}) == 194
    return sorted(rows, key=lambda r: (r.tag, r.time))


def schedules(rows):
    full, spaced = [], []
    last, run = {}, 0
    for r in rows:
        if not full or full[-1].tag != r.tag or r.time != full[-1].time + 1:
            run += 1
        r = replace(r, run=run)
        full.append(r)
        if r.tag not in last or r.time - last[r.tag] >= 3:
            spaced.append(r)
            last[r.tag] = r.time
    return {"all": full, "low": [r for r in full if r.low], "spaced": spaced}


def forecast(row):
    return row.p * (1 - D * row.flag)


def partition(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return groups


def audit(rows):
    ticks = Counter(r.tag for r in rows)
    tags = Counter(tag[:-1] for tag in ticks)
    weights = {r: F(1, len(tags) * tags[r.date] * ticks[r.tag]) for r in rows}
    assert sum(weights.values()) == 1
    global_rate = sum(weights[r] * r.flag for r in rows)
    by_tag = partition(rows, lambda r: r.tag)
    runs = partition(rows, lambda r: r.run)
    rates = {k: mean(F(r.flag) for r in v) for k, v in (by_tag | runs).items()}
    mixed = [v for k, v in runs.items() if 0 < rates[k] < 1]
    scores = dict.fromkeys("HGETRA", F(0))
    effects = {}
    linear = square = F(0)
    for r, w in weights.items():
        base = (r.p - r.y) ** 2
        a, b = 2 * r.p * (r.y - r.p), r.p ** 2
        cost = D * a + D**2 * b
        probs = dict(H=0, G=global_rate, E=1, T=rates[r.tag], R=rates[r.run], A=r.flag)
        for key, q in probs.items():
            scores[key] += w * (base + q * cost)
        contrast = w * (rates[r.run] - r.flag)
        linear += contrast * a
        square += contrast * b
        effects[r] = contrast * cost
    assert scores["R"] - scores["A"] == sum(effects.values())
    assert scores["A"] == sum(weights[r] * (forecast(r) - r.y)**2 for r in rows)
    support = (len(tags), len(ticks), len(rows), sum(r.flag for r in rows),
               sum(r.y for r in rows), sum(r.flag * r.prior for r in rows),
               len(runs), len(mixed), sum(map(len, mixed)), len({g[0].date for g in mixed}))
    return scores, support, linear, square, effects


def fmt(values):
    return " ".join(f"{float(x):.9f}" for x in values)


def show(name, rows):
    s, support, a, b, effects = audit(rows)
    root = -a/b if b else None
    gains = [s[x] - s[y] for x, y in ("HG", "GT", "TR", "RA", "HA")]
    print(name, *support, fmt(s.values()), fmt(gains), fmt([a, b]),
          fmt([root]) if root and 0 < root <= 1 else "-")
    return support[-1], min(gains[-2:]), effects


def report(name, rows):
    print(name, "dates tags ticks marked rises prior runs mixed ticks_mixed dates_mixed",
          "H G E T R A H-G G-T T-R R-A H-A linear square root")
    count, gain, effects = show("pooled", rows)
    for day, group in partition(rows, lambda r: r.date).items():
        show(day, group)
        _, other, _ = show("omit-" + day, [r for r in rows if r.date != day])
        gain = min(gain, other)
    print("robust", "unsupported" if count < 2 else "pass" if gain > 0 else "fail")
    for subset, group in (("all", rows), ("marked", [r for r in rows if r.flag])):
        for model, fun in (("history", lambda r: r.p), ("adjusted", forecast)):
            counts = Counter((r.y, int(fun(r) >= F(1, 2))) for r in group)
            print(subset, model, "TP FP FN TN", *(counts[k] for k in
                                                   [(1, 1), (0, 1), (1, 0), (0, 0)]))
    for pick in (min, max):
        r = pick(rows, key=effects.get)
        print("extreme", r.tag, r.time, r.flag, r.y, fmt([r.p, forecast(r), effects[r]]))
    if name == "all":
        print("tag tick flag side low prior H A weighted_R-A")
        for r in rows:
            print(r.tag, r.time, r.flag, r.side, r.low, r.prior,
                  fmt([r.p, forecast(r), effects[r]]))


def test():
    x = Tick("testa", 1, 1, 0, 1, 0, F(1, 2))
    y = replace(x, time=2, flag=0, side=1)
    assert sum(audit([x, y])[-1].values()) == F(1, 20)
    assert sum(audit([x, replace(y, flag=1)])[-1].values()) == 0
    assert forecast(x) == forecast(replace(x, side=1))
    assert schedules([x, replace(y, time=3)])["all"][1].run == 2


if __name__ == "__main__":
    test()
    for name, rows in schedules(read()).items():
        report(name, rows)
