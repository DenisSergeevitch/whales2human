import csv
import hashlib
import io
import json
import random
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import combinations

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
DRAWS = 1999
SEED = 10901475


def read(name, digest):
    blob = subprocess.check_output(["git", "show", f"{REVISION}:experiments/{name}"])
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256: {name}")
    return list(csv.DictReader(io.StringIO(blob.decode("utf-8"), newline="")))


@dataclass(frozen=True)
class Coda:
    index: int
    group: str
    leg: str
    start: D
    bearing: D
    gaps: tuple
    times: tuple
    rear: int | None
    front: int | None

    @property
    def bin(self):
        return self.group, self.leg, int(self.start // 120)


def load():
    calls = read("far-groups-codas.csv", "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60")
    acoustic = read("hawaii-within-group-ipis.csv", "409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553")
    out = []
    seen = set()
    for row in acoustic:
        index = int(row["row_idx"])
        if index in seen or not 0 <= index < len(calls):
            raise ValueError("IPI row indices must be unique and in range")
        seen.add(index)
        call = calls[index]
        if int(call["clicks"]) < 3 or int(call["stray"]) > 8:
            continue
        start = D(call["start"])
        gaps = tuple(map(D, call["gaps_ms"].split()))
        if len(gaps) + 1 != int(call["clicks"]):
            raise ValueError("Click count and gap count disagree")
        times = [start]
        for gap in gaps:
            times.append(times[-1] + gap / 1000)
        rear = None
        if row["reliable"] == "1":
            rear = int(D(row["ipi_34_ms"]) * 1000)
        front = None
        if row["ipi_ch2_ms"] and int(row["n_ch2"]) > 0 and D(row["z_ch2"]) >= D("2.5"):
            value = D(row["ipi_ch2_ms"])
            if value.is_finite():
                front = int(value * 1000)
        out.append(Coda(index, row["group"], row["leg"], start, D(row["bearing_deg"]),
                        gaps, tuple(times), rear, front))
    return len(acoustic), out


def screened_pairs(codas):
    grouped = defaultdict(list)
    for coda in codas:
        grouped[coda.group, coda.leg].append(coda)
    counts = Counter()
    pairs = []
    for members in grouped.values():
        for left, right in combinations(members, 2):
            lag = abs(left.start - right.start)
            bearing = abs(left.bearing - right.bearing)
            if not D("0.05") <= lag <= 60 or min(bearing, 360 - bearing) >= D("1.5"):
                continue
            counts["window"] += 1
            if any(abs(a - b) <= D("0.002") for a in left.times for b in right.times):
                counts["shared_click"] += 1
                continue
            if (lag <= 2 and len(left.gaps) == len(right.gaps)
                    and all(abs(a - b) <= 10 for a, b in zip(left.gaps, right.gaps))):
                counts["echo"] += 1
                continue
            if left.rear is None or right.rear is None:
                counts["rear_unavailable"] += 1
                continue
            pairs.append(tuple(sorted((left, right), key=lambda c: c.rear)))
    return counts, pairs


def audit(codas, pairs, threshold, misses):
    front = {c.index: c.front for c in codas if c.rear is not None and c.front is not None}
    bins = defaultdict(list)
    for coda in codas:
        if coda.index in front:
            bins[coda.bin].append(coda.index)
    blocks = [sorted(bins[key]) for key in sorted(bins)]
    by_leg = defaultdict(list)
    missing = 0
    for low, high in pairs:
        if high.rear - low.rear < threshold:
            continue
        if low.front is None or high.front is None:
            missing += 1
            if misses:
                print(low.index, high.index, "front unavailable", file=sys.stderr)
            continue
        by_leg[low.leg].append((low.index, high.index))
        if misses and high.front - low.front < threshold:
            print(low.index, high.index,
                  "reversed" if high.front - low.front <= -threshold else "below threshold",
                  file=sys.stderr)

    counts = {}
    for leg, links in sorted(by_leg.items()):
        diffs = [front[high] - front[low] for low, high in links]
        counts[leg] = [len(diffs), sum(d >= threshold for d in diffs),
                       sum(d <= -threshold for d in diffs), 0]
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        shuffled = {}
        for indices in blocks:
            values = [front[index] for index in indices]
            rng.shuffle(values)
            shuffled.update(zip(indices, values))
        for leg, links in by_leg.items():
            counts[leg][3] += sum(shuffled[high] - shuffled[low] >= threshold for low, high in links)

    total = [sum(row[col] for row in counts.values()) for col in range(4)]
    n, kept, _, null_hits = total
    gain = kept * DRAWS - null_hits
    omit = {leg: [n - row[0], gain - row[1] * DRAWS + row[3]]
            for leg, row in counts.items()}
    if n < 20 or len(counts) < 3:
        verdict = "INCONCLUSIVE"
    elif 2 * kept > n and 10 * gain >= n * DRAWS and all(d > 0 for _, d in omit.values()):
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    return {"missing_front": missing, "total": total, "by_leg": counts,
            "omit": omit, "verdict": verdict}


def main():
    rows, codas = load()
    exclusions, pairs = screened_pairs(codas)
    report = {"rows": rows, "catalogue_gate": len(codas), "pair_flow": dict(exclusions),
              "rear_available_pairs": len(pairs), "draws": DRAWS}
    for threshold in (249, 250, 251):
        report[str(threshold)] = audit(codas, pairs, threshold, "--misses" in sys.argv[1:] and threshold == 250)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
