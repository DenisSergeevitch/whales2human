"""Rescore T-3234 with a loud track from a finished file. Python 3.11+."""
from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
from math import log
from pathlib import Path
import random
import runpy
from statistics import fmean
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = HERE.with_name("recheck-adeon-new-track-directional-pace")
LIFT = {"VAC2018-510": "20190711T134700Z", "VAC2019-510": "20200630T164700Z"}


def parent():
    for name, digest in [
        ("inputs.sha256", "28cc479f2dfbfba1e322216003fc9d176f426019dcc3bc5ffbc22d15c9759c66"),
        ("score.py", "39b24cab5e43edc67af4013964530fba2a9210e5bc766dd27ec22e5d9e9f9c1a"),
    ]:
        if sha256((PARENT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"T-3234 changed: {name}")
    return SimpleNamespace(**runpy.run_path(str(PARENT / "score.py")))


def suspect(device, end, track):
    return device in LIFT and (
        end >= old.time(LIFT[device])
        or (old.value(track, "interval") >= 1.4 and old.value(track, "low") >= .9)
    )


def annotate(panels):
    """Only deployment, UTC start and minute index enter donor lookup."""
    inventory = old.load_inventory(ROOT)
    base = ROOT / old.TABLE
    labels = {(r["recorder"], r["day"]): r["kind"] for r in old.read_rows(base / "days.csv")}
    by_device = defaultdict(list)
    for family, rows in panels.items():
        for r in rows:
            by_device[r["recorder"]].append((family, r))
    for device, cases in by_device.items():
        def table(folder):
            return old.read_rows(base / folder / (device + ".csv.gz"))

        tracks = {(r["recording"], int(r["whale"])): r for r in table("whales")}
        ends = {}
        durations = {}
        for r in table("recordings"):
            key = r["recording"]
            if key in inventory[device] and old.value(r, "fit") >= 70:
                durations[key] = int(r["seconds"])
                ends[key] = old.time(key) + timedelta(seconds=durations[key])

        options = defaultdict(list)
        minutes = {}
        for m in table("minutes"):
            key, i, j = m["recording"], int(m["whale"]), int(m["minute"])
            if key not in ends or not old.pace_usable(m):
                continue
            minutes[key, i, j] = log(float(m["interval"]))
            track = tracks[key, i]
            if (durations[key] >= 60 * (j + 1) and old.value(m, "loud") >= 15
                    and .5 <= old.value(track, "uneven") < 10 and int(track["steady"]) >= 60
                    and not suspect(device, ends[key], track)):
                options[key[:8], j].append((ends[key], key, float(m["loud"]), -i))

        for family, r in cases:
            key, a, i = r["stamp"], r["a"], r["source"]
            r["fault"] = any(suspect(device, ends[key], tracks[key, q])
                             for q in (i, r["recipient"]))
            r["clean"] = (not r["fault"] and r["quality"]
                          and labels.get((device, key[:8])) == "sperm")
            if family == "new":
                r["offset"] = int(tracks[key, i]["first"]) - 30 - 60 * (a - 1)
                r["early"] = minutes.get((key, i, a - 1))
            start = old.time(key)
            pick = max((v for v in options[key[:8], a]
                        if timedelta(0) <= start - v[0] <= timedelta(hours=3)), default=None)
            if pick:
                _, stamp, _, neg_id = pick
                r["donor"] = f"{stamp}/{-neg_id}"
                r["control"] = minutes[stamp, -neg_id, a]


def errors(r):
    x, y, z, c = (r[k] for k in ("x", "y", "cue", "control"))
    d = r["pre"] - r["pre_prev"]
    f = x + old.clip(d, log(1.1))

    def loss(pace):
        return abs(y - f - .25 * old.clip(pace - x, log(1.25)))

    def contrast(b):
        return old.sign(z - b) - old.sign(c - b)

    current, past = loss(z), loss(c)
    r.update(stay=abs(y - x), trend=abs(y - f), current=current, past=past,
             gain=past - current, vs_stay=abs(y - x) - current, vs_trend=abs(y - f) - current,
             opposite=(z - x) * (c - x) < 0, lead=d * contrast(r["pre"]), post=(y - f) * contrast(x))
    if r.get("early") is not None:
        first = loss(r["early"])
        r.update(first=first, reversal=(z - x) * (r["early"] - x) < 0,
                 worst=past - max(first, current), best=past - min(first, current))


def summarize(title, rows, timing=False, detail=False):
    groups = defaultdict(list)
    for r in rows:
        groups[r["recorder"][:3], r["group"]].append(r)
    print(title, len(rows), "cases", len(groups), "groups")
    if not groups:
        return
    fields = "stay trend current past gain vs_stay vs_trend lead post".split()
    if timing:
        fields.extend(("first", "worst", "best"))
    ids = sorted(groups)
    means = {k: [fmean(r[k] for r in groups[g]) for g in ids] for k in fields}
    print(" ".join(f"{k}={fmean(v):.7f}" for k, v in means.items()))
    if detail:
        print("site first-date n gain without")
        for i, g in enumerate(ids):
            gains = means["gain"]
            rest = gains[:i] + gains[i+1:]
            without = f"{fmean(rest):.7f}" if rest else "-"
            print(*g, len(groups[g]), f"{gains[i]:.7f}", without)
    if len(groups) > 1:
        for field in ("gain", "vs_stay", "vs_trend"):
            rng = random.Random(3234)
            draws = sorted(fmean(rng.choices(means[field], k=len(ids))) for _ in range(10000))
            print(field, "95%", f"{draws[250]:.7f}", f"{draws[9749]:.7f}")


def report(family, rows, counts):
    print(family, len(rows), sorted(counts.items()))
    print("matched/status", sorted(Counter(("donor" in r, r["status"]) for r in rows).items()))
    print("fault flags", sum(r["fault"] for r in rows))
    scored = [r for r in rows if r["y"] is not None]
    print("parent", len(scored), old.summarize(scored, ("own", "true"))["effects"])
    paired = [r for r in scored if "control" in r]
    for r in paired:
        errors(r)
    summarize("matched", paired, detail=True)
    summarize("opposing", [r for r in paired if r["opposite"]])
    summarize("quality", [r for r in paired if r["clean"]])
    if family == "new":
        both = [r for r in paired if "first" in r]
        print("offset, usable earlier", sorted(Counter((r["offset"], "first" in r) for r in paired).items()))
        print("reversals", sum(r["reversal"] for r in both))
        summarize("timing", both, timing=True)
    print("device file A B a status donor/id clean opposite stay trend current past first reversal")
    for r in rows:
        print(r["recorder"], r["stamp"], r["source"], r["recipient"], r["a"], r["status"],
              r.get("donor", "-"), int(r["clean"]), int(r.get("opposite", False)) if "gain" in r else "-",
              *(f"{r[k]:.9f}" if k in r else "-" for k in ("stay", "trend", "current", "past", "first")),
              int(r["reversal"]) if "first" in r else "-")


if __name__ == "__main__":
    old = parent()
    cases, attrition, _ = old.collect(ROOT, old.verify_inputs(ROOT))
    annotate(cases)
    for name, panel in cases.items():
        report(name, panel, attrition[name])
