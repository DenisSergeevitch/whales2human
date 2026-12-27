"""Check membership, errors and field-weighted contrasts without importing score.py."""

from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def read_blob(base, path, digest):
    data = subprocess.check_output(["git", "show", f"{base}:experiments/{path}"])
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected input digest: {path}")
    return list(csv.DictReader(data.decode().splitlines()))


def encode(value, scale):
    return round(Decimal(value) * scale)


def records(base):
    codas = read_blob(base, "hawaii-codas.csv",
                      "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0")
    geometry = read_blob(base, "hawaii-codas-encounters.csv",
                         "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66")
    voices = read_blob(base, "who-clicks/codas-voices.csv",
                        "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc")
    fields = {r["encounter"]: r["field_encounter"] for r in geometry}
    clear = {}
    for voice in voices:
        row = int(voice["row"])
        coda = codas[row]
        front = encode(voice["front_ms"], 1000)
        rear = encode(voice["rear_ms"], 1000)
        if (Decimal(coda["likely"]) >= Decimal(".5")
                and Decimal(voice["quality"]) >= Decimal("1.2")
                and abs(front - rear) <= 100
                and set(coda["flags"].split()).isdisjoint(("double", "endfire", "echo"))):
            clear[row] = (
                coda["encounter"], encode(coda["start"], 10000), encode(coda["end"], 10000),
                encode(voice["spacing_ms"], 1000), encode(coda["delay_ms"], 1000),
            )
    return clear, fields


def reconstruct(clear, fields):
    output = {}
    dropped = {}
    for index, (place, start, end, pulse, delay) in clear.items():
        earlier = []
        later = []
        for ref, (where, begin, finish, spacing, _) in clear.items():
            if where == place and abs(begin - start) <= 600000 and abs(spacing - pulse) <= 50:
                if finish < start:
                    earlier.append((begin, ref))
                if begin > end:
                    later.append((begin, ref))

        if not earlier:
            dropped[index] = "B"
            continue
        tb, b = max(earlier)
        a = max(((begin, ref) for begin, ref in earlier
                 if clear[ref][2] < tb and begin <= tb - 10000), default=None)
        if a is None:
            dropped[index] = "A"
            continue
        if not later:
            dropped[index] = "C"
            continue
        tc, c = min(later)
        db, dc = clear[b][4], clear[c][4]
        age_b, age_c = start - tb, tc - start
        residuals = [
            Fraction(abs((db - delay) * age_c + (dc - delay) * age_b), tc - tb),
            Fraction(abs(db + dc - 2 * delay), 2),
            abs((db if age_b <= age_c else dc) - delay),
            abs(db - delay),
        ]
        output[str(index)] = [a[1], b, c, fields[place], *map(str, residuals)]
    return output, dropped


def contrast(rows, control):
    counts = Counter(row[3] for row in rows)
    totals = Counter()
    for row in rows:
        totals[row[3]] += Fraction(row[control]) - Fraction(row[4])
    return sum(totals[field] / counts[field] for field in counts) / len(counts)


def main(base):
    clear, fields = records(base)
    cases, dropped = reconstruct(clear, fields)
    observed = len(clear), len(cases), Counter(dropped.values()), dropped.get(804)
    expected = 371, 75, Counter({"B": 174, "A": 84, "C": 38}), "B"
    if observed != expected:
        raise ValueError(f"Unexpected T-2936 replay: {observed!r}")

    score = Path(__file__).with_name("score.py")
    reported = json.loads(subprocess.check_output([sys.executable, "-I", str(score), base, "--exact"]))
    if cases != reported:
        disagreements = sorted(k for k in cases.keys() | reported.keys()
                               if cases.get(k) != reported.get(k))
        raise ValueError(f"Independent case errors differ for these rows: {disagreements}")

    controls = ("midpoint", "nearer")
    rows = list(cases.values())
    field_ids = sorted({row[3] for row in rows})
    hits = [sum(Fraction(row[k]) <= 300 for row in rows) for k in range(4, 8)]
    print(f"Independent match: {len(cases)} brackets, anchor IDs and all exact absolute errors.")
    print(f"Hits <=300 us, line/midpoint/nearer/hold B: {hits}")
    for k, name in enumerate(controls, start=5):
        print(f"Field-balanced reduction vs {name}")
        print(f"  all {float(contrast(rows, k)):+.3f} us")
        for field in field_ids:
            value = contrast([row for row in rows if row[3] != field], k)
            print(f"  without {field} {float(value):+.3f} us")
        no_overlap = contrast([row for q, row in cases.items() if q != "803"], k)
        print(f"  without row 803 {float(no_overlap):+.3f} us")


if __name__ == "__main__":
    main(sys.argv[1])
