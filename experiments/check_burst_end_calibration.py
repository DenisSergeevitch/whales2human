"""Independent exact-time verification of burst_end_calibration.py (stdlib only)."""
import argparse
import csv
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def check(src, filename, clean, detail=None):
    rows = read(src / filename)
    starts = defaultdict(list)
    ends = defaultdict(list)
    for i, r in enumerate(rows):
        starts[r["encounter_id"]].append((D(r["t_start_s"]), i))
        ends[r["encounter_id"]].append((D(r["t_end_s"]), i))
    for lookup in (starts, ends):
        for series in lookup.values():
            series.sort()
    result = {}
    counts = defaultdict(Counter)
    for i, a in enumerate(rows):
        enc = a["encounter_id"]
        t = D(a["t_end_s"])
        track = a["source_track"]
        s = starts[enc]
        j = bisect_left(s, (t, -1))
        candidates = []
        while j < len(s) and s[j][0] <= t + 3:
            start, k = s[j]
            if rows[k]["source_track"] != track:
                if candidates and candidates[0][0] != start:
                    break
                candidates.append((start, k))
            j += 1
        if not candidates:
            continue
        assert len(candidates) == 1, (enc, i, candidates)
        start, k = candidates[0]
        b = rows[k]
        delta = start - t
        late = delta > 2
        status = "not_late"
        in_history = False
        label = ""
        if late:
            e = ends[enc]
            lower = bisect_left(e, (t - 3, -1))
            upper = bisect_left(e, (t, -1))
            prior = [(end, rows[m]["source_track"]) for end, m in e[lower:upper]
                     if rows[m]["source_track"] != track]
            in_history = b["source_track"] in {v for _, v in prior}
            if not prior:
                status = "no_history"
            else:
                last = prior[-1][0]
                labels = {v for u, v in prior if u == last}
                if len(labels) != 1:
                    status = "tie"
                else:
                    label = labels.pop()
                    status = "right" if label == b["source_track"] else "wrong"
        ici = json.loads(b["ici_ms"], parse_float=D, parse_int=D)
        assert len(ici) == int(b["n_clicks"]) - 1 >= 2
        assert min(ici) >= 0 and max(ici) <= D("2000.000001")
        assert abs(sum(ici)/1000 - (D(b["t_end_s"])-start)) <= D(".001")
        third = delta + sum(ici[:2])/1000
        result[i, k] = (delta, status, label, in_history, third)
        for group in ("all", "clean") if enc in clean else ("all",):
            c = counts[group]
            c["pairs"] += 1
            c["late"] += late
            c["margin>0.1s"] += delta > D("2.1")
            c["third_by_issue"] += third <= 2
            if late:
                c[status] += 1
                c["target_in_history"] += in_history
                c["third_within"] += third <= 3
    if detail is not None:
        exported = read(src / "burst_response_pairs.csv")
        assert set(result) == {(int(r["antecedent_index"]), int(r["response_index"])) for r in exported}
        assert len(result) == len(exported) == len(detail)
        assert set(result) == {(int(r["ai"]), int(r["bi"])) for r in detail}
        disagreements = []
        for r in detail:
            key = int(r["ai"]), int(r["bi"])
            d, status, label, present, t3 = result[key]
            assert abs(d-D(r["latency"])) < D("1e-8")
            assert abs(d-2-D(r["margin"])) < D("1e-8")
            assert abs(t3-D(r["third_latency"])) < D("1e-8")
            assert status == r["nomination"]
            assert label == r["nominated"]
            assert str(present) == r["target_candidate"]
            for exact, floating, name in [
                (d>2, D(r["margin"])>0, "positive"),
                (d>D("2.1"), D(r["margin"])>D(".1"), "0.1s"),
                (t3<=3, r["third_within"]=="True", "third within"),
                (t3<=2, r["third_at_issue"]=="True", "third at issue")
            ]:
                if exact != floating:
                    disagreements.append((key, name))
        assert not disagreements, disagreements
        print("Verified exported pair indices, exact timing signs, history labels, third-click gates:", len(result))
    for g, c in counts.items():
        print(filename, g, json.dumps(c, sort_keys=True))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("details", type=Path)
    a = parser.parse_args()
    clean = {r["encounter_id"] for r in read(a.folder/"encounters_social_timing.csv")
             if r["time_warning"] == "used_wav_duration"}
    check(a.folder, "coda_analogue_bursts.csv", clean, read(a.details))
    check(a.folder, "all_bursts_revised.csv", clean)

if __name__ == "__main__":
    main()
