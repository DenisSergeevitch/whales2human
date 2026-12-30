"""Visible positive control. Compare the forecast to two ordinary marks after matching."""
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import check
import pulse
import run
import score


def visible(marks):
    trains = {s: list(pulse.trains(m)) for s, m in marks.items()}
    for t, m in marks.items():
        used = set()
        for src in sorted(set(marks) - {t}):
            for w, times, i, j in pulse.link(trains[src], m)[1]:
                if times[1:3] in used:
                    continue
                used.add(times[1:3])
                mid = pulse.classify(m, i, j)
                if len(mid) == 1:
                    yield (t, src, *w, *times, int(mid[0]))


def independent(marks):
    cones = {s: check.neighborhoods(m) for s, m in marks.items()}
    trains = {s: list(check.families(c)) for s, c in cones.items()}
    for t, c in cones.items():
        used = set()
        for src in sorted(set(marks) - {t}):
            for w, (p, a, b, n) in check.rebuild(trains[src], c)[1]:
                if (a, b) in used:
                    continue
                used.add((a, b))
                mid = check.between(c[a], a, b)
                if len(mid) == 1:
                    yield (t, src, *w, p, a, b, n, mid[0])


def build(cache, folder):
    assert not cache.is_relative_to(HERE.parents[1])
    fields = "target witness wP wA wM wB wN p a b n observed".split()
    rows, counts = [], []
    for day, group in groupby(audio.manifest(folder), lambda r: r["date"]):
        data = {r["device"]: r for r in group}
        marks = {k: pulse.detect(audio.read(cache, data[k])) for k in "ABC"}
        cases = list(visible(marks))
        assert cases == list(independent(marks))
        obs = [dict(date=day, **dict(zip(fields, r, strict=True))) for r in cases]
        blind = [{k: r[k] for k in ("date", "target", "p", "a", "b", "n")} for r in obs]
        d = pulse.detect(audio.read(cache, data["D"]))
        summary, detail = [], []
        for c, readouts in run.third(day, d, blind):
            summary.append(c)
            detail.extend(readouts)
        assert check.check_d([dict(r, keep=1) for r in blind], summary, detail, d) == len(obs)
        for r, m in zip(obs, detail, strict=True):
            assert score.key(r) == score.key(m)
            w = tuple(r["w"+k] for k in "PAMBN")
            times = pulse.predictions(w, tuple(r[k] for k in "pabn"))
            other = check.times(r)
            assert all(times[k] == round(other[k]) for k in score.BASE)
            r.update({"at_"+k: times[k] for k in score.BASE})
            rows.append(dict(r, **m))
        counts.extend(summary)
    run.save(cache / "visible.csv", rows, ["date"] + fields + ["at_"+k for k in score.BASE]
             + run.THIRD_FIELDS[4:])
    run.save(cache / "visible-d.csv", counts)

def report(root):
    cases = score.load(root, "visible")
    counts = score.load(root, "visible-d")
    pairs = score.load(root, "pairs")
    days = sorted({r["date"] for r in counts})
    assert len(cases) == score.totals(pairs, ("visible",))[0] == len(set(map(score.key, cases)))
    fields = "unique minus5 plus5 missing ambiguous zero single crowded".split()
    links, minus, plus, *rest = score.totals(counts, fields)
    print("visible", len(cases), *fields, links, minus, plus, *rest)
    d_only, joint = [], []
    for r in cases:
        if r["state"] != "single":
            continue
        t, u = int(r["observed"]), int(r["r"])
        times = {k: int(r["at_"+k]) for k in score.BASE}
        d_only.append(dict(r, **{k: int(abs(v-u) <= 64) for k, v in times.items()}))
        agree = {k: int(max(abs(v-u), abs(v-t)) <= 64) for k, v in times.items()}
        joint.append(dict(r, **agree, close=int(abs(t-u) <= 64)))
    score.show("D only", d_only)
    gain, n, robust = score.compare(joint, days, score.BASE + ("close",))
    once = {}
    for r in sorted(joint, key=score.key):
        once.setdefault((r["date"], r["m"]), r)
    score.show("one use of D", list(once.values()))
    enough = (len(joint) >= 20 and len({r["date"] for r in joint}) >= 4 and
              n >= 5 and links > 2*max(minus, plus))
    passes = gain >= 10 and robust and 2*score.totals(joint, ["q"])[0] > len(joint)
    print("visible control", score.verdict(enough, passes))


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    if len(sys.argv) > 2:
        build(root, Path(sys.argv[2]).resolve())
    report(root)
