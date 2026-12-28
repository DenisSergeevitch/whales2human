"""Independent arithmetic recount for T-2058; no imports from the primary scorer."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


def observations(path):
    data = defaultdict(list)
    content = Path(path).read_bytes()
    got = hashlib.sha256(content).hexdigest()
    assert got == EXPECTED, got
    for row in csv.DictReader(content.decode("utf-8-sig").splitlines()):
        try:
            if row["experiment"].strip().lower().startswith("post"):
                continue
            item = (float(row["sfromtot"]), float(row["depth"]), int(row["state"]), int(row["buzz"]))
            assert all(math.isfinite(x) for x in item[:2])
            assert item[2] in range(1, 7) and item[3] in (0, 1)
        except (ValueError, AssertionError):
            continue
        data[row["tagid"]].append(item)
    return data


def eligible(rows):
    rows.sort(key=lambda r: r[0])
    result = []
    for i in range(1, len(rows)):
        earlier, later = rows[i-1], rows[i]
        if not (59 <= later[0] - earlier[0] <= 61):
            continue
        result.append((later[2], earlier[2], [later[1], later[1]-earlier[1], later[3]]))
    return result


def score(source):
    per_tag = {tag: eligible(rows) for tag, rows in source.items()}
    per_tag = {tag: rows for tag, rows in per_tag.items() if rows}
    answer = {}
    matrix = [[0 for _ in range(6)] for _ in range(6)]
    for target in sorted(per_tag):
        training = [r for tag, batch in per_tag.items() if tag != target for r in batch]
        test = per_tag[target]
        means, scales = [], []
        for axis in (0, 1):
            vals = [r[2][axis] for r in training]
            mean = sum(vals)/len(vals)
            sd = math.sqrt(sum((v-mean)**2 for v in vals)/len(vals)) or 1.0
            means.append(mean)
            scales.append(sd)
        means_by_class = {}
        for klass in range(1, 7):
            cls = [r[2] for r in training if r[0] == klass]
            if cls:
                means_by_class[klass] = [sum((v[axis]-means[axis])/scales[axis] for v in cls)/len(cls) for axis in range(2)] + [sum(v[2] for v in cls)/len(cls)]
        correct_model = correct_keep = n = 0
        for actual, prior, feature in test:
            z = [(feature[axis]-means[axis])/scales[axis] for axis in range(2)] + [feature[2]]
            estimate = min(means_by_class, key=lambda klass: (sum((z[j]-means_by_class[klass][j])**2 for j in range(3)), klass))
            correct_model += estimate == actual
            correct_keep += prior == actual
            matrix[actual-1][estimate-1] += 1
            n += 1
        answer[target] = (n, correct_model, correct_keep)
    return answer, matrix


def main(path):
    per_tag, matrix = score(observations(path))
    print("tag,n,centroid_correct,persistence_correct")
    for tag, v in sorted(per_tag.items()):
        print(tag, *v, sep=",")
    nt = sum(x[0] for x in per_tag.values())
    model = sum(x[1] for x in per_tag.values())
    persist = sum(x[2] for x in per_tag.values())
    macro_m = sum(x[1]/x[0] for x in per_tag.values())/len(per_tag)
    macro_p = sum(x[2]/x[0] for x in per_tag.values())/len(per_tag)
    print(f"total={nt} micro_centroid={model/nt:.9f} micro_persistence={persist/nt:.9f}")
    print(f"macro_centroid={macro_m:.9f} macro_persistence={macro_p:.9f} delta={macro_m-macro_p:.9f}")
    print("confusion rows actual 1..6, columns predicted 1..6")
    for r in matrix:
        print(",".join(map(str, r)))


if __name__ == "__main__":
    main(sys.argv[1])
