"""Common versus separate BLE choices. Published minute summaries only."""
from collections import defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys

BASE = Path("experiments")
GRID = ("280", "89.037")
TILTS = ("old", "new")
PINS = {
    "ble-stable-pairs/shortlist": "2c2f8112232d6cdb4d8d510d92f4b81f5621c53fbbaa9f10b223d92306e475cb",
    "ble-stable-pairs/decisions": "2678187001fad2740d346b11e91dca7b92c363cc516cc7faea6c0c8a606e73d9",
    "ble-link-crosswalk/crosswalk": "1f0028942e626a661d618523af895e52c7558f88536336152f697c0d1ec2d339",
    "ble-link-crosswalk/exchange": "0225bd35483051a032d6cd3f8a2acc98acf722444f8661b6ca1d7722cfcc8116",
    "ble-joint-assignment/assignments": "d8131c9a848e7d092bf80e58f097953e77fc9813395e598a510cb4740c085862",
    "ble-ray-closure/geometry": "f702fde4cdca2c40d6cdef1ea4f8833b1d94dd1309363c7447ce7736b6801480",
    "ble-track-forecast/forecasts": "99360c104e0e0af850f0321a92475ac62f1a26c138d5601227958a3c22b2c151",
    "retest": "2f26a866afd3d81c6ffac3a81072bbcf1257841349c12889c369d7b13a0adc18",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(retest):
    tables = {}
    for path, pin in PINS.items():
        if path == "retest":
            text = sys.stdin.read() if retest == "-" else Path(retest).read_text(encoding="utf-8")
        else:
            text = (BASE / (path + ".csv")).read_text(encoding="utf-8")
        text = text.strip()
        require(sha256(text.encode()).hexdigest() == pin, "hash mismatch " + path)
        name = path.split("/")[-1]
        selected = defaultdict(list)
        for row in DictReader(text.splitlines()):
            t = row["utc"]
            if name == "decisions" and row["accepted"] != "1":
                continue
            if name == "assignments" and row["panel"] != "short":
                continue
            if name == "geometry" and row["short"] != "1":
                continue
            if name in ("crosswalk", "exchange") and t not in tables["shortlist"]:
                continue
            selected[t].append(row)
        tables[name] = selected
    times = tables["shortlist"]
    require(len(times) == 17 and len({t[:10] for t in times}) == 6, "shortlist")
    require(len({(v[0]["A"], v[0]["B"]) for v in times.values()}) == 15, "pairs")
    for name, table in tables.items():
        require(set(table) == set(times), name)
        for t, records in table.items():
            if name not in ("crosswalk", "geometry", "forecasts"):
                require(len(records) == 1, "duplicate " + name)
            for r in records:
                require(all(r[k] == times[t][0][k] for k in ("A", "m", "B") if k in r), "key")
    for t in times:
        yield {name: tab[t] for name, tab in tables.items()}


def edges(group):
    if not group:
        return ()
    values = tuple(map(int, group.strip("()").replace("-", ",").split(",")))
    require(len(values) == 4 and values[0] != values[2] and values[1] != values[3], "quartet")
    return values[:2], values[2:]


def timing(s, decision, cross, exchange):
    reference = edges(s["original_group"])
    original, options, sizes = [], [], []
    for tilt in TILTS:
        key = "raw_" + tilt
        rows = sorted((r for r in cross if r["vertical"] == key), key=lambda r: r["link"])
        require([r["link"] for r in rows] == ["1", "2"], "two links per tilt")
        require(tuple(tuple(map(int, r["original_pair"].split(":"))) for r in rows)
                == reference, "reference changed")
        original.append(tuple(D(r["ms"]) for r in rows))
        raw = edges(s[key+"_group"])
        first = int(decision[tilt+"_first"])
        require(first in (0, 1), "link index")
        ordered = [raw[first], raw[1-first]]
        lags = list(map(D, exchange[key+"_ms"].split()))
        sizes.append(len(lags))
        choices = []
        for pair in combinations(lags, 2):
            restored = pair if ordered[0] < ordered[1] else pair[::-1]
            if all(abs(a-b) <= 15 for a, b in zip(restored, original[-1])):
                choices.append(restored)
        options.append(choices)
    require(original[0] == original[1], "original lag changed")
    counts = dict.fromkeys(GRID, 0)
    for x, y in product(*options):
        all_lags = original[0] + x + y
        for length in GRID:
            # Scale time by 1.5 to avoid repeating decimals.
            span = (max(all_lags)-min(all_lags))*D("1.5")
            bound = D(length) + D("7.5")
            low = max(z*D("1.5")-bound for z in all_lags)
            high = min(z*D("1.5")+bound for z in all_lags)
            require((low <= high) == (span <= 2*bound), "clock intersection")
            counts[length] += low <= high
    return sizes, counts


def check_path(r):
    if r is None:
        return False, False, False, False
    t, i, c = map(D, (r["two"], r["image"], r["constant"]))
    raw = t < min(i, c)
    image_ok = r["image_physical"] == "1" and r["image_cap"] == "0"
    valid = image_ok and r["two_physical"] == "1" and r["two_cap"] == "0"
    margin = i-t > D(".119075")
    return raw, raw and valid and margin, image_ok and not margin, valid


def classify(data):
    s, d, e, a, t = [data[k][0] for k in ("shortlist", "decisions", "exchange",
                                           "assignments", "retest")]
    sizes, counts = timing(s, d, data["crosswalk"], e)
    rays = {r["L"]: r for r in data["geometry"]}
    f = {r["L"]: r for r in data["forecasts"]}
    require(len(rays) == len(data["geometry"]) == 3 and set(rays) == {*GRID, "250"}, "grid")
    require(len(f) == len(data["forecasts"]) and set(f) in (set(rays), {""}), "loss grid")
    paths = {k: check_path(f.get(k)) for k in rays}
    rival = any(v[2] for v in paths.values())
    full = [t["full1"], t["full2"]]
    shifted = any(int(t[k]) for k in ("minus2", "minus1", "plus1", "plus2"))
    sub = any(int(t[k]) for k in ("full_sub1", "full_sub2"))
    cover = all(int(t[k]) for k in ("audio", "original_labels", "followup_labels"))
    missing_early = min(int(t[k]) for k in ("real_hits1", "real_hits2")) < 0
    gate = cover and all(int(t[k]) for k in ("full_dual", "id_only", "real")) and not shifted
    require(int(t["full_dual"]) == (full == ["ok", "ok"] and not sub), "geometry")
    require(int(t["supported"]) == int(t["full_dual"])*int(t["real"]), "support")
    by_length = {}
    for k in GRID:
        prefix = "L" + k.split(".")[0]
        flag = int(a[prefix])
        match = all(set(edges(s["raw_"+v+"_group"])) == set(edges(a[prefix+"_"+v]))
                    for v in TILTS)
        r = rays[k]
        yaws = [int(r[col]) > 0 if int(r["bins"]) >= 3 else None for col in ("ok10", "ok20")]
        by_length[k] = dict(delay=counts[k], flag=flag, link=flag and match,
                            ray10=yaws[0], ray20=yaws[1], raw=paths[k][0], guard=paths[k][1])
    absent = not cover or missing_early or any(k in ("missing", "no_fit") for k in full)
    absent |= any(not p[3] for p in paths.values()) or any(v["ray10"] is None
                                                           for v in by_length.values())
    conflict = not any(v["delay"] and v["link"] and v["ray10"] is not False
                       for v in by_length.values()) or "wrong" in full or sub or shifted
    flags = dict(covered=cover, dual=int(t["full_dual"]), real=int(t["real"]), ids=int(t["id_only"]),
                 supported=int(t["supported"]), gate=gate, missing=absent, conflict=conflict,
                 hold="hold" in full, no_tail=not missing_early and not int(t["real"]),
                 image=rival, lead=not rival and gate and all(
                     v["delay"] and v["link"] and v["ray10"] and v["guard"]
                     for v in by_length.values()))
    # Components of the missing-support flag, plus the same check without the short spacing.
    flags.update(no_fit=any(k in ("missing", "no_fit") for k in full), early_gap=missing_early,
                 no_forecast="" in f, invalid280=not paths["280"][3],
                 invalid250=not paths["250"][3], invalid89=not paths["89.037"][3],
                 no_ray_bins=any(v["ray10"] is None for v in by_length.values()))
    flags["missing_long"] = any((not cover, flags["no_fit"], missing_early, flags["no_ray_bins"],
                                 flags["invalid280"], flags["invalid250"]))
    return s["utc"][:10], sizes, by_length, flags


def compare(rows, ray, hurdle):
    def rule(row):
        table, f = row[2:]
        valid = [{k for k, v in table.items() if v[col]} for col in ("delay", "link", ray, hurdle)]
        separate = all(valid)
        shared = bool(set.intersection(*valid))
        # An independent check via row-wise conjunctions.
        require(shared == any(v["delay"] and v["link"] and v[ray] and v[hurdle]
                              for v in table.values()), "shared lengths")
        return separate, shared, separate and f["gate"], shared and f["gate"]
    return tuple(map(sum, zip(*(rule(row) for row in rows))))


def fmt(v):
    return "-" if v is None else str(int(v))


def main(retest):
    rows = list(map(classify, read(retest)))
    names = list(rows[0][3])
    print("id old-new-list-sizes | 280 / 89.037 each delay-count flag link ray10 ray20 raw guard"
          " |", *names)
    for index, (_, sizes, table, flags) in enumerate(rows, 1):
        print(index, *sizes, "|", *(" ".join(map(fmt, v.values())) for v in table.values()),
              "|", *map(fmt, flags.values()))
    print("L delay-positive flag link ray10 ray20 raw guard")
    for k in GRID:
        totals = [sum(bool(tab[k][name]) for _, _, tab, _ in rows) for name in rows[0][2][k]]
        require(totals[1] == (8 if k == "280" else 1), "T-3311 count")
        print(k, *totals)
    require(sum(f["supported"] for _, _, _, f in rows) == 1, "T-3838 count")
    print("Both lists length two", sum(s == [2, 2] for _, s, _, _ in rows))
    print("Total", *names)
    print("All", *(sum(bool(f[k]) for _, _, _, f in rows) for k in names))
    print("omit n missing conflict both image lead")
    dates = [None, *sorted({d for d, *_ in rows})]
    for date in dates:
        active = [f for d, _, _, f in rows if d != date]
        print(date or "-", len(active), sum(f["missing"] for f in active),
              sum(f["conflict"] for f in active), sum(f["missing"] and f["conflict"] for f in active),
              sum(f["image"] for f in active), sum(f["lead"] for f in active))
    print("omit ray win | separate common separate-with-tail common-with-tail")
    for date in dates:
        active = [r for r in rows if r[0] != date]
        for ray, hurdle in product(("ray10", "ray20"), ("raw", "guard")):
            print(date or "-", ray, hurdle, *compare(active, ray, hurdle))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python -I -B experiments/joint-minutes/check.py retest.csv")
    main(sys.argv[1])
