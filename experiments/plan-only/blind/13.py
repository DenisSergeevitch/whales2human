import sys, json, hashlib, warnings
import numpy as np, rdata
warnings.filterwarnings("ignore")

PATH = sys.argv[1].rstrip("/") + "/S160W/Supplementary_data.Rdata"
SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
assert hashlib.sha256(open(PATH, "rb").read()).hexdigest() == SHA
DOUBLE = {"248": ("sw19_248a", "sw19_248b"), "250": ("sw19_250a", "sw19_250b")}
DISTINCT = {"241": ("sw19_241a", "sw19_241b"), "244/245": ("sw19_244a", "sw19_245a"),
            "255": ("sw19_255b", "sw19_255c"), "259": ("sw19_259a", "sw19_259b")}

raw = rdata.read_rda(PATH)
table = raw["mtab"]
base = np.asarray(raw["fitBool_baseline"], bool)
ind = table.ind.astype(str).values
tags = {}
for g in set(ind):
    m = ind == g
    tags[g] = dict(ms=np.round(table.datetime.values[m] * 1000).astype(np.int64),
                   buzz=table.BUZZ_pres.values[m].astype(float),
                   depth=table.depth_first.values[m].astype(float), base=base[m])
    assert (np.diff(tags[g]["ms"]) > 0).all()


def latest(ms, limit, max_age):
    """Index of the last A row ending at or before limit, no older than max_age."""
    i = np.searchsorted(ms, limit - 60000, side="right") - 1
    return i if i >= 0 and limit - (ms[i] + 60000) < max_age else None


def nearest(ms, t):
    i = np.searchsorted(ms, t)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(ms) and abs(ms[j] - t) <= 30000 and (best is None or abs(ms[j] - t) < abs(ms[best] - t)):
            best = j
    return best


def cases(a, b, mask_b=False):
    A, B = tags[a], tags[b]
    why = dict(b_rows=len(B["ms"]), masked=0, no_overlap=0, no_b_previous=0, a_window_missing=0,
               b_flag_missing=0, a_flag_missing=0)
    rows, depth_all = [], []
    ok = lambda T, i: T["buzz"][i] in (0.0, 1.0) and np.isfinite(T["depth"][i])
    for j, t in enumerate(B["ms"]):
        if mask_b and not B["base"][j]:
            why["masked"] += 1; continue
        n = nearest(A["ms"], t)
        if n is None:
            why["no_overlap"] += 1; continue
        depth_all.append(abs(A["depth"][n] - B["depth"][j]))
        if j == 0 or t - B["ms"][j - 1] != 60000:
            why["no_b_previous"] += 1; continue
        c, g = latest(A["ms"], t, 60000), latest(A["ms"], t - 60000, 60000)
        if c is None or g is None:
            why["a_window_missing"] += 1; continue
        if not (ok(B, j) and ok(B, j - 1)):
            why["b_flag_missing"] += 1; continue
        if not (ok(A, n) and ok(A, c) and ok(A, g)):
            why["a_flag_missing"] += 1; continue
        rows.append((t, B["buzz"][j], B["buzz"][j - 1], A["buzz"][n], A["buzz"][c], A["buzz"][g],
                     abs(A["depth"][n] - B["depth"][j]), (A["ms"][n] - t) / 1000))
    return np.array(rows, float).reshape(-1, 8), why, depth_all


def score(r):
    y = r[:, 1]
    pos = y == 1
    err = {k: float(np.mean(r[:, i] != y)) for k, i in
           (("previous", 2), ("nearest", 3), ("completed", 4), ("guarded", 5))}
    hit = {k: float(np.mean(r[pos, i])) if pos.any() else None for k, i in
           (("previous", 2), ("nearest", 3), ("completed", 4), ("guarded", 5))}
    return err, hit, float(np.median(r[:, 6]))


def shift_null(r, draws=999):
    rng = np.random.default_rng(164)
    y, near = r[:, 1], r[:, 3]
    runs = np.split(np.arange(len(r)), np.where(np.diff(r[:, 0]) != 60000)[0] + 1)
    out = np.empty(draws)
    for d in range(draws):
        s = near.copy()
        for run in runs:
            if len(run) > 1:
                s[run] = np.roll(near[run], rng.integers(1, len(run)))
        out[d] = np.mean(s != y)
    obs = np.mean(near != y)
    return dict(runs=len(runs), mean=float(out.mean()), p=float((1 + (out <= obs).sum()) / (draws + 1)))


def run(mask_b):
    res, counts, store = {}, {}, {}
    for cls, groups in (("double", DOUBLE), ("distinct", DISTINCT)):
        for g, (x, z) in groups.items():
            for a, b in ((x, z), (z, x)):
                key = f"{a}->{b}"
                r, why, dall = cases(a, b, mask_b)
                why.update(complete=len(r), b_positive=int(r[:, 1].sum()) if len(r) else 0)
                counts[key] = why
                store[key] = r
                if not len(r):
                    continue
                err, hit, med = score(r)
                off = r[:, 7]
                res[key] = dict(cls=cls, group=g, error=err, wrong={k: int(round(v * len(r))) for k, v in err.items()},
                                hit_on_B_positive=hit, median_depth_diff=med,
                                median_depth_diff_all_nearest_rows=float(np.median(dall)),
                                offset_s=sorted(set(np.round(off, 3))), overlap_s=float(60 - abs(off[0])),
                                shift_null=None if mask_b else shift_null(r))
    return res, counts, store


main, counts, store = run(False)
masked, mcounts, _ = run(True)
for key, v in main.items():
    print(key, json.dumps(counts[key]))
    print("   ", json.dumps(v))
print("\nMask on B only")
for key in mcounts:
    print(key, json.dumps(mcounts[key]), json.dumps(masked.get(key, {}).get("error")))

print("\nPooled wrong counts dropping one group (first->second direction)")
for cls, groups in (("double", DOUBLE), ("distinct", DISTINCT)):
    for drop in [None, *groups]:
        r = np.concatenate([store[f"{a}->{b}"] for g, (a, b) in groups.items() if g != drop])
        print(cls, "drop", drop, len(r), score(r))

parts = {"depth": {}, "nearest_beats_completed": {}, "enough": {}, "lead_nearest": {}, "lead_completed": {}, "lead_guarded": {}}
for g, (x, z) in DOUBLE.items():
    for way in (0, 1):
        key = f"{x}->{z}" if way == 0 else f"{z}->{x}"
        others = [main[f"{p[way]}->{p[1 - way]}"]["median_depth_diff"] for p in DISTINCT.values()]
        e = main[key]["error"]
        parts["depth"][key] = main[key]["median_depth_diff"] < min(others)
        parts["nearest_beats_completed"][key] = e["nearest"] < e["completed"]
        parts["enough"][key] = counts[key]["complete"] >= 100 and counts[key]["b_positive"] >= 10
        for k in ("nearest", "completed", "guarded"):
            parts["lead_" + k][key] = e["previous"] - e[k]
print("\n", json.dumps(parts, indent=1))
print("\nIndividual nearest-start misses, double deployments, first->second (UTC s, B, A, depth difference)")
for g, (a, b) in DOUBLE.items():
    r = store[f"{a}->{b}"]
    for q in r[r[:, 1] != r[:, 3]]:
        print(b, q[0] / 1000, int(q[1]), int(q[3]), round(q[6], 1))
if not all(parts["enough"].values()):
    verdict = "inconclusive"
elif all(parts["depth"].values()) and all(parts["nearest_beats_completed"].values()):
    verdict = "supported or holds"
else:
    verdict = "fails"
false_lead = all(v >= .05 for v in parts["lead_nearest"].values()) and all(v <= 0 for v in parts["lead_guarded"].values())
print("VERDICT", verdict, "| false lead shown:", false_lead)
tot = {"rows_file": len(ind), "baseline_rows_authors": {g: int(tags[g]["base"].sum()) for g in sorted(tags)}}
json.dump(dict(counts=dict(tot, all_rows=counts, mask_on_B_only=mcounts),
               scores=dict(all_rows=main, mask_on_B_only={k: v["error"] for k, v in masked.items()}),
               verdict=verdict, parts=parts, false_lead=false_lead), open("raw.json", "w"), indent=1, default=float)
