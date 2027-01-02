"""Independent standard-library recount of exposure matching and directional decisions."""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / "id-pooledlag-features.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
with (HERE / "id-attraction-decisions.csv").open(encoding="utf-8", newline="") as f:
    scored = list(csv.DictReader(f))
with (HERE / "id-pooledlag-decisions.csv").open(encoding="utf-8", newline="") as f:
    old = list(csv.DictReader(f))
assert len(rows) == 231
old_map = {(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"]): r
           for r in old if r["panel"] == "past-all" and r["method"] == "pooled"}

for panel in ("all", "clean"):
    source = [r for r in rows if panel == "all" or r["clean"] == "1"]
    records = [r for r in scored if r["panel"] == panel]
    labels = sorted({r["label"] for r in source})
    dates_by = {k: sorted({r["day"] for r in source if r["label"] == k}) for k in labels}
    expected_keys = set()
    for a, b in combinations(labels, 2):
        ids = f"{a}/{b}"
        common = sorted(set(dates_by[a]) & set(dates_by[b]))
        for enroll, test in combinations(common, 2):
            g_a = sum(r["label"] == a and r["day"] == enroll for r in source)
            g_b = sum(r["label"] == b and r["day"] == enroll for r in source)
            m = min(g_a, g_b)
            training = [r for r in source if r["label"] not in (a, b)
                        and r["day"] not in (enroll, test) and r["day"] < test]
            pair_kinds = set()
            for i, left in enumerate(training):
                for right in training[i + 1:]:
                    if left["day"] != right["day"]:
                        pair_kinds.add(left["label"] == right["label"])
            supported = len(pair_kinds) == 2
            for r in source:
                if r["day"] == test and r["label"] in (a, b) and m > 0 and supported:
                    expected_keys.add((ids, enroll, test, int(r["clip"]), r["label"], g_a, g_b, m))
    actual_keys = set()
    seen = set()
    for r in records:
        key = (r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"],
               int(r["n_a"]), int(r["n_b"]), int(r["m"]))
        actual_keys.add(key)
        uniq = (r["ids"], r["enroll"], r["test"], int(r["clip"]))
        assert uniq not in seen, f"duplicate decision {uniq}"
        seen.add(uniq)
        a, b = r["ids"].split("/")
        assert int(r["m"]) == min(int(r["n_a"]), int(r["n_b"]))
        oldr = old_map[(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"])]
        assert abs(float(r["historical_true"]) - float(oldr["own_score"])) < 1e-8
        assert abs(float(r["historical_other"]) - float(oldr["other_score"])) < 1e-8
        assert 0 <= float(r["score_a"]) <= 1 and 0 <= float(r["score_b"]) <= 1
    assert actual_keys == expected_keys, (panel, len(actual_keys), len(expected_keys),
                                          len(expected_keys - actual_keys), len(actual_keys - expected_keys))

    blocks = defaultdict(lambda: {"Ain": 0, "Aden": 0, "Bin": 0, "Bden": 0,
                                  "oldAin": 0, "oldBin": 0})
    for r in records:
        a, b = r["ids"].split("/")
        q = (r["ids"], r["enroll"], r["test"])
        sa, sb = float(r["score_a"]), float(r["score_b"])
        oa, ob = float(r["historical_true"]), float(r["historical_other"])
        if r["true"] == a:
            blocks[q]["Bden"] += 1
            blocks[q]["Bin"] += int(sb >= .80 and sa < .80)
            blocks[q]["oldBin"] += int(ob >= .80 and oa < .80)
        else:
            blocks[q]["Aden"] += 1
            blocks[q]["Ain"] += int(sa >= .80 and sb < .80)
            blocks[q]["oldAin"] += int(ob >= .80 and oa < .80)
    print(f"[{panel}] input={len(source)} queries={len(records)} pair_dates={len(blocks)} "
          f"pairs={len({q[0] for q in blocks})} query_dates={len({q[2] for q in blocks})}")
    d_bal, d_old = [], []
    by_label = defaultdict(list)
    for q in sorted(blocks):
        z = blocks[q]
        ar = z["Ain"] / z["Aden"] if z["Aden"] else float("nan")
        br = z["Bin"] / z["Bden"] if z["Bden"] else float("nan")
        od_a = z["oldAin"] / z["Aden"] if z["Aden"] else float("nan")
        od_b = z["oldBin"] / z["Bden"] if z["Bden"] else float("nan")
        d_bal.append(ar - br)
        d_old.append(od_a - od_b)
        if z["Aden"] and z["Bden"]:
            a, b = q[0].split("/")
            by_label[a].append((ar - br, od_a - od_b))
            by_label[b].append((br - ar, od_b - od_a))
        print(" ", q[0], q[1], q[2],
              f"A<-B {z['Ain']}/{z['Aden']}={ar:.6f}",
              f"B<-A {z['Bin']}/{z['Bden']}={br:.6f}",
              f"delta_bal={ar-br:.6f}",
              f"delta_hist={od_a-od_b:.6f}")
    print("  Per label: mean incoming minus outgoing wrong-only rate")
    for label, folds in sorted(by_label.items()):
        balanced, historical = zip(*folds)
        print(f"    {label} folds={len(folds)} balanced={sum(balanced)/len(folds):+.6f} "
              f"historical={sum(historical)/len(folds):+.6f}")
    if d_bal:
        keep_bal = [r for r in records
                    if ((r["true"] == r["ids"].split("/")[0]
                         and float(r["score_b"]) >= .80 and float(r["score_a"]) < .80)
                        or (r["true"] != r["ids"].split("/")[0]
                            and float(r["score_a"]) >= .80 and float(r["score_b"]) < .80))]
        keep_old = [r for r in records if float(r["historical_other"]) >= .80
                    and float(r["historical_true"]) < .80]
        print(f"  wrong-only totals: balanced {len(keep_bal)}/{len(records)}; "
              f"historical {len(keep_old)}/{len(records)} (orientation-specific counts above)")
        print(f"  equal-pair-date mean delta balanced={sum(d_bal)/len(d_bal):.6f}; "
              f"historical={sum(d_old)/len(d_old):.6f}")
        dates = sorted({q[2] for q in blocks})
        if len(dates) > 1:
            omitted = []
            for date in dates:
                vals = [v for q, v in zip(sorted(blocks), d_bal) if q[2] != date]
                if vals:
                    omitted.append(sum(vals) / len(vals))
            print(f"  leave-one-query-date-out balanced delta range: "
                  f"{min(omitted):.6f} to {max(omitted):.6f}")
print("PASS: rows, exact gallery exposures, historical score joins, and directional arithmetic independently recounted")
