"""Evaluate the first-result score and the sensitivity to labels and grid."""
from collections import Counter, defaultdict
from math import fsum, log1p
from pathlib import Path
import json
import runpy
import sys

model = runpy.run_path(str(Path(__file__).with_name("margin_model.py")))
W = 10**11  # 100 ms in picoseconds
EPS = model["EPS"]


def section(api, fits, episodes, step, detailed):
    result = Counter(n=0, original=0., gain=0.)
    for seq in episodes:
        for i, (c, ties, p, r) in enumerate(model["forecasts"](api, fits, seq, step)):
            d, a, b = model["repair"](api, c, p, r)
            keep = min(a, b)
            delta = [keep*x for x in d]
            result["n"] += 1
            result["contract"] += int(keep < 1-1e-10)
            result["tick2"] += abs(delta[1])
            result["different"] += int(abs(delta[1]) > 1e-12)
            result["conflict"] += int(abs(p[0]-r[0]) > 1e-12)
            result["tick1"] += abs(p[0]-r[0])
            result["low"] += fsum(ties)+fsum(map(abs, delta))
            result["high"] += fsum(ties)+fsum(c[:-1])-abs(delta[-1])
            if detailed:
                model["witness"](c, ties, p, delta)
                e, x, y = model["repair"](api, c, p, r, 2)
                model["witness"](c, ties, p, [min(x, y)*v for v in e])
                result["two_contract"] += int(min(x, y) < 1-1e-10)
            if i+1 == len(seq):
                result["end"] += 1
                continue
            t, last = seq[i]
            u, who = seq[i+1]
            if who == model["MIX"]:
                result["tie"] += 1
                continue
            j = (u-t)//step-1
            f = 1/p[j] if who == model["O"] else -1/(c[j]-p[j])
            old = log1p(f*(r[j]-p[j]))
            gain = log1p(f*delta[j])
            result["original"] += old
            result["gain"] += gain
            if detailed:
                result["two"] += log1p(f*min(x, y)*e[j])
                result["center"] += log1p(f*d[j])
                result["share_o"] += log1p(f*a*d[j])
                result["share_w"] += log1p(f*b*d[j])
                result["positive"] += int(gain > EPS)
                result["negative"] += int(gain < -EPS)
                result["prior"+str(last)] += gain
                band = "first" if j == 0 else "quick" if u-t <= 5 else "mid" if u-t <= 20 else "long"
                result["n_"+band] += 1
                result[band] += gain
                result["old_"+band] += old
    return result


def summarize(days):
    def average(key):
        return fsum(row[key]/row["n"] for row in days.values())/len(days)

    def omission(key):
        return (len(days)*average(key) - max(row[key]/row["n"] for row in days.values()))/(len(days)-1)

    n = sum(row["n"] for row in days.values())
    assert len(days) == 7
    return dict(n=n, original=average("original"), gain=average("gain"),
                fraction=average("gain")/average("original"), omit=omission("gain"),
                worst=average("worst"), best=average("best"), omit_worst=omission("worst"),
                contract=sum(row["contract"] for row in days.values()))


def evaluate(api, items, step, shift, detailed):
    fits, _ = model["train"](api, items, step, shift)
    panels = {}
    cache = {}
    for panel in ("later", "alt"):
        days = defaultdict(Counter)
        for day, seq, choices in items[panel]:
            variants = []
            for who in choices if detailed else choices[:1]:
                eps = api["src"]["episodes"](seq, who, step, shift)
                key = tuple(tuple((t-ep[0][0], r) for t, r in ep) for ep in eps)
                if key not in cache:
                    cache[key] = section(api, fits, eps, step, detailed)
                variants.append(cache[key])
            assert len({v["n"] for v in variants}) == 1
            days[day].update(variants[0])
            if detailed:
                days[day]["worst"] += min(v["gain"] for v in variants)
                days[day]["best"] += max(v["gain"] for v in variants)
                days[day]["any_contract"] += sum(v["contract"] for v in variants)
        summary = summarize(days)
        if detailed:
            summary["days"] = days
        else:
            for k in ("worst", "best", "omit_worst"):
                del summary[k]
        panels[panel] = summary
    return panels


def emit(**obj):
    print(json.dumps(obj, allow_nan=False, separators=(",", ":")), flush=True)


def run(api, root, mode, start=0, stop=None):
    if mode == "nominal":
        for screened in (True, False):
            items = model["roster"](api, root, screened)
            for step in (1, 2):
                emit(screened=screened, ms=step*100, panels=evaluate(api, items, step, 0, True))
        return
    if mode != "sweep":
        raise ValueError("Choose nominal or sweep")
    items = model["roster"](api, root, True)
    cuts = sorted({t % W for panel in items.values() for _, seq, _ in panel for t, _, _ in seq} | {0, W})
    for i in range(len(cuts)-1)[slice(int(start), int(stop) if stop else None)]:
        emit(index=i, left=cuts[i], right=cuts[i+1], panels=evaluate(api, items, 1, cuts[i], False))


def summary(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows) == 943 and rows[0]["left"] == 0 and rows[-1]["right"] == W
    for i, row in enumerate(rows):
        assert i == row["index"] and row["left"] < row["right"]
        assert i == 0 or rows[i-1]["right"] == row["left"]
    for panel in ("later", "alt"):
        data = [row["panels"][panel] for row in rows]
        assert min(item["original"] for item in data) > 0
        low = {k: min(item[k] for item in data) for k in ("gain", "fraction", "omit")}
        width = sum(row["right"]-row["left"] for row, item in zip(rows, data)
                    if item["fraction"] >= .75)
        emit(panel=panel, minimum=low, retained_width=width/W,
             contractions=sum(item["contract"] for item in data))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if len(sys.argv) == 3 and sys.argv[1] == "summary":
        summary(Path(sys.argv[2]))
    elif 4 <= len(sys.argv) <= 6:
        run(model["helpers"](Path(sys.argv[2])), Path(sys.argv[1]), *sys.argv[3:])
    else:
        raise SystemExit("Pass data_root helper_folder nominal|sweep [start stop] or summary file")
