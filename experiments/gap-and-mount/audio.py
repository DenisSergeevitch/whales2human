"""T-3858. Are stricter trigger losses more frequent at high apparent speed?"""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound

PAIRS = {3: (81356, 3, 4), 4: (81356, 6, 5), 8: (85452, 8, 9), 9: (85452, 11, 10)}


def tracks(events, pictures):
    by_key = defaultdict(list)
    for row in pictures:
        if row["T_H0_clust"]:
            by_key[int(row["session_id"]), D(row["T_H0_clust"])].append(row)
    for scene, (file, a, b) in PAIRS.items():
        def same(r):
            return r["scene_id"].split("_")[0] == f"scene{scene}"

        for track, name, other in sorted([(a, "Ali", b), (b, "Daren", a)]):
            times = sorted(D(r["T_H0"]) for r in events[file] if same(r)
                           and r["track"] and D(r["track"]) == track)
            anchors = {}
            for t in times:
                match = by_key[file, t]
                if len(match) != 1:
                    continue
                r = match[0]
                if (same(r) and r["track"] and D(r["track"]) == track
                        and r["final_ID"] == name and float(r["focal"]) == 1
                        and float(r["optical_subset"]) == 1
                        and abs(D(r["T_H0_loc"]) - t) <= D(".001")):
                    x, y = (float(r[f"ref_anat_{k}_fov"] or "nan") for k in "xy")
                    if abs(x) <= 59 and abs(y) <= 34.5:
                        anchors[t] = complex(x, y)
            yield (scene, track), (file, other, times, anchors)


def opportunities(events, pictures, triggers, lengths):
    data = dict(tracks(events, pictures))
    all_times = {f: sorted(D(r["T_H0"]) for r in rows) for f, rows in events.items()}
    counters = Counter()
    print("scene track marks anchors triples pace crowded no_flanks eligible with_partner")
    for (scene, track), (file, other, ts, anchors) in data.items():
        partner = data[scene, other][3]
        counts = Counter()
        for ordinal, (a, t, b) in enumerate(zip(ts, ts[1:], ts[2:]), 2):
            if not all(D(".05") <= h <= D(".6") for h in (t-a, b-t)):
                counts["pace"] += 1
                continue
            near = sum(abs(u - t) <= D(".002") for u in all_times[file])
            if near != 1:
                counts["crowded"] += 1
                continue
            if a not in anchors or b not in anchors:
                counts["no_flanks"] += 1
                continue
            isolated = sum(abs(u - t) <= D(".01") for u in all_times[file]) == 1
            counts["eligible"] += 1
            shift = anchors[b] - anchors[a]
            corrected = None
            if partner:
                left, right = [min(partner, key=lambda x: (abs(x-u), x)) for u in (a, b)]
                if left < right and max(abs(left-a), abs(right-b)) <= D(".1"):
                    corrected = abs(shift - (partner[right] - partner[left])) / float(b-a)
                    counts["partner"] += 1
            k = sound.sample(t)
            assert k >= 512 and k + 5120 + 256 < lengths[file]
            misses = {}
            for name, edges in triggers[file].items():
                for width in ([256] if name == "5k" else [128, 256, 512]):
                    j = bisect_left(edges, k-width)
                    misses[name + str(width)] = j == len(edges) or edges[j] > k+width
            edges = triggers[file]["main"]
            j = bisect_left(edges, k+5120-256)
            misses["late"] = j == len(edges) or edges[j] > k+5120+256
            yield (scene, track, ordinal, b-a, abs(shift)/float(b-a), corrected,
                   isolated, misses)
        print(scene, track, len(ts), len(anchors), len(ts)-2,
              *(counts[k] for k in ("pace", "crowded", "no_flanks", "eligible", "partner")))
        counters.update(counts)
    print("cuts", sorted(counters.items()))


def score(rows, name, rule="main256", detail=False):
    selected, scenes, miss_counts = defaultdict(list), defaultdict(list), Counter()
    n = 0
    for s, t, i, dt, v, adj, alone, flags in rows:
        if (name == "isolated" and not alone) or (name.startswith("pair") and adj is None):
            continue
        selected[s, t].append((i, dt, adj if name == "pair-adjust" else v, flags[rule]))
        miss_counts[s, t] += int(flags[rule])
        n += 1
    used = comparisons = 0
    example = None
    if detail:
        print("scene track eligible miss matched comparisons score")
    for (s, t), track in selected.items():
        fractions = []
        count = 0
        for i, dt, v, miss in track:
            if not miss:
                continue
            votes = []
            for j, width, w, lost in track:
                if lost or abs(i-j) < 3 or 4*max(width, dt) > 5*min(width, dt):
                    continue
                votes.append(1 if v > w else .5 if v == w else 0)
                if v < w and example is None:
                    example = s, t, i, j
            if votes:
                fractions.append(mean(votes))
                count += len(votes)
        if fractions:
            scenes[s].append(mean(fractions))
        if detail:
            print(s, t, len(track), miss_counts[s, t], len(fractions), count,
                  fmt(mean(fractions)) if fractions else "-")
        comparisons += count
        used += len(fractions)
    if detail:
        print("contrary scene track lost hit (1-based centres)", example)
    avg = {s: mean(vals) for s, vals in scenes.items()}
    drop = [mean(v for k, v in avg.items() if k != s) for s in avg] if len(avg) > 1 else []
    print(name, rule, n, sum(miss_counts.values()), used, comparisons,
          sum(map(len, scenes.values())), len(avg),
          *(fmt(avg.get(s)) for s in PAIRS), fmt(mean(avg.values()) if avg else None),
          fmt(min(drop, default=None)), fmt(max(drop, default=None)))
    return avg


def fmt(x):
    return "-" if x is None else f"{x:.6f}"


def main(root):
    eligible = list(opportunities(*sound.replay(root)))
    print("test detector n miss matched comparisons tracks scenes s3 s4 s8 s9 mean drop_min drop_max")
    for rule in ("main256", "H1256", "5k256", "main128", "main512", "H1128", "H1512"):
        score(eligible, "all", rule, rule in ("main256", "H1256"))
    for subset in ("isolated", "pair-raw", "pair-adjust"):
        score(eligible, subset)
    print("late 20ms hits / eligible", sum(not x[-1]["late"] for x in eligible), len(eligible))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
