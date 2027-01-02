"""Reapply #5276 at each relative shift, then summarize sets of shifts."""
from pathlib import Path
import contextlib
import hashlib
import io
import json
import sys
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for entry in (HERE/"repo.sha256").read_text().splitlines():
    digest, name = entry.split()
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(HERE.parent/"buzz-window"))
from inputs import load
from forecast import build, evaluate, summarize

api = runpy.run_path(str(HERE/"timing.py"))


def score(tags, shift, age):
    table = build(tags, age, {"259b": shift*1000})
    result = summarize(evaluate(table), True)
    checks = {k: v for k, v in result["gates"].items() if k != "stricter"}
    return dict(n=result["pooled"]["n"], gain=result["equal"]["pct"],
                ok=all(checks.values()), tests=checks,
                folds={k: v["pct"] for k, v in result["folds"].items()},
                omit={k: v["pct"] for k, v in result["omit"].items()})


def summary(name, group, scores):
    if not group:
        print(name, "empty")
        return
    for model, runs in scores.items():
        rows = [runs[s] for s in group]
        v = [r["gain"] for r in rows]
        print(name, model, len(rows), f"{min(v):+.6f}", f"{max(v):+.6f}",
              sum(x > 0 for x in v), sum(r["ok"] for r in rows))


def extra(path):
    # Added after scoring. Vary only the event padding or one sighting.
    times, marks = api["read"](path)
    both = []
    for g in api["FOCUS"][2:]:
        time, dist, shallow = times[g]
        t, d = map(api["integer"], (time, dist))
        clauses, _ = api["interior"](t, api["solve"](t, d))
        above = [x for x, yes in zip(t, shallow) if yes]
        offsets = {p: api["screen"](clauses, above, marks[g], p)[0] for p in range(61)}
        if not both:
            assert len(clauses) == 2 and all(len(c) == 1 for c in clauses)
            for i, c in enumerate(sorted(clauses, key=min)):
                offsets["keep_"+str(i+1)] = api["screen"]({c}, above, marks[g], 15)[0]
        both.append(offsets)
    return {k: api["differences"](v, both[1].get(k, both[1][15])) for k, v in both[0].items()}


def run(raw, sw):
    with contextlib.redirect_stdout(io.StringIO()):
        groups = api["run"](raw)
    more = extra(raw)
    for k in (0, 15, 30, 60):
        assert groups[f"both{k}"] == more[k]
    offsets = set.union(*groups.values(), *more.values())
    tags = load(sw, ROOT)
    expected = json.loads((HERE.parent/"buzz-window/expected.json").read_text())["clock_joint"]
    scores = {}
    primary = groups["both15"]
    for name, age in [("native", None), ("aligned", 30000)]:
        results = {k: score(tags, k, age) for k in sorted(offsets)}
        scores[name] = results
        target = expected[name+"_published"]
        prior = [results[k] for k in groups["original"]]
        values = [r["gain"] for r in prior]
        assert len(values) == target["n"]
        assert sum(r["ok"] for r in prior) == target["passes"]
        assert sum(x < 0 for x in values) == target["negative"]
        assert max(abs(x-y) for x, y in zip([min(values), max(values)], target["pct"])) < 1e-8
        assert abs(results[0]["gain"]-target["at_zero"]["pct"]) < 1e-8
        print(name, "zero", results[0]["n"], f'{results[0]["gain"]:+.6f}')
        print("15 s, numbers passing each original requirement")
        for key in results[0]["tests"]:
            print(key, sum(results[k]["tests"][key] for k in primary))
        for field in ("folds", "omit"):
            for pair in results[0][field]:
                vals = [results[k][field][pair] for k in primary]
                print(field, pair, f"{min(vals):+.6f}", f"{max(vals):+.6f}")
    print("screen model shifts minimum_pct maximum_pct positive passes")
    for key, group in groups.items():
        summary(key, group, scores)
    print("after scoring, keep only one 259a candidate")
    for key in ("keep_1", "keep_2"):
        print(key, api["span"](more[key]))
        summary(key, more[key], scores)
    for p in range(61):
        shifts = more[p]
        if shifts and (p == 0 or not more[p-1]):
            print("first nonempty padding", p, api["span"](shifts))
        if any(scores["native"][k]["gain"] <= 0 for k in shifts):
            print("first nonpositive native padding", p, api["span"](shifts))
            summary("threshold", shifts, scores)
            break


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
