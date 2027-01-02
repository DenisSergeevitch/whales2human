"""Read the six tables again, verifying reported terms without NumPy."""
import csv
import hashlib
import math
import string
from collections import Counter
from fractions import Fraction
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sources():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = line.split()
        raw = (HERE.parent / path).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest
        yield list(csv.reader(raw.decode().splitlines()))[1:]


def marks(alone, looks, samoa):
    votes = [(d, eye) for d, _, eye in looks] + [("amsam_a_01", r[1]) for r in samoa]
    total = Counter(d for d, _ in votes)
    bad = Counter(d for d, v in votes if v == "not")
    kept = [r for r in alone if total[r[0]] and 3 * bad[r[0]] <= total[r[0]]]
    for i in range(7, 22, 3):
        num = sum(Fraction(r[i + 1]) / int(r[i]) for r in kept if int(r[i]))
        den = sum(Fraction(r[i + 2]) / int(r[i]) for r in kept if int(r[i]))
        yield float(num / den)


def vector(text):
    alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits + "+/"
    v = [alphabet.index(x) for x in text]
    t = sum(v)
    centered = [x * len(v) - t for x in v]
    norm = math.sqrt(sum(x*x for x in centered) + 1e-9 * (20 * len(v))**2)
    return centered, norm


def dot(u, v):
    return sum(a*b for a, b in zip(u[0], v[0])) / (u[1] * v[1])


def voice(odd, even):
    a, b = vector(odd), vector(even)
    return a, b, math.sqrt(max(0., dot(a, b)))


def make_pairs(rows, view, k):
    for stream, g in groupby(sorted(rows, key=lambda r: (r[0], float(r[1]))), lambda r: r[0]):
        calls = list(g)
        for i, r in enumerate(calls):
            if (stream, r[1]) not in view:
                continue
            a, b, v = view[(stream, r[1])]
            for j in range(i + 1, len(calls)):
                q = calls[j]
                pause = float(q[1]) - float(r[2])
                if pause >= 300:
                    break
                if not (pause >= 60 or (j == i+1 and .6 <= pause < 10)):
                    continue
                distance = abs(float(q[4]) - float(r[4]))
                name = (stream, q[1])
                if .3 < distance < 1 or name not in view:
                    continue
                c, d, u = view[name]
                level = k[sum(pause >= limit for limit in (1.5, 2.5, 4, 6))]
                band = 2 if pause >= 60 else int(pause >= 2.5)
                yield (stream[:10], band, distance < 1, v*u, (dot(a, d) + dot(b, c))/2, level)


def score(pairs):
    later = [r for r in pairs if r[1] == 2]
    o = math.fsum(r[4] for r in later) / math.fsum(r[3] for r in later)
    for band in (0, 1):
        ring = [r for r in pairs if r[1] == band]
        w = math.fsum(r[3] for r in ring)
        shift = math.fsum(r[5]-o for r in ring) / len(ring)
        # Sum directly on the fraction scale, recording individual contributions.
        terms = []
        for _, _, z, a, b, k in ring:
            d = int(z) / len(ring)
            vis = a * z / w
            model = a * (k-o) / (w * shift)
            observed = (b - a * o) / (w * shift)
            delta = observed - z * model
            terms.append([d, vis, model * z, observed, model, vis-d, model*z-vis,
                          delta*z, delta*(not z), observed*(a == 0), delta, observed-d])
        yield [100 * math.fsum(c) for c in zip(*terms)]


def main():
    detections, _, voices, alone, looks, samoa = sources()
    view = {(d, t): voice(a, b) for d, t, a, b in voices}
    k = list(marks(alone, looks, samoa))
    report = (HERE / "result.txt").read_text().splitlines()
    assert "upper marks " + " ".join(f"{v:.8f}" for v in k) in report
    rows = [r for r in detections if "double" not in r[15].split()]
    likely = [r for r in rows if float(r[14] or "0") >= .5]

    def percentile(col, frac):
        items = sorted(float(r[col]) for r in likely)
        i, t = divmod((len(items) - 1) * frac, 1)
        a, b = items[int(i):int(i) + 2]
        return a + t * (b-a)

    power, scatter = percentile(12, .1), percentile(9, .9)
    clear = [r for r in rows if float(r[12] or "0") >= power and float(r[9]) <= scatter]
    for label, selected in [("likely", likely), ("clear", clear)]:
        pairs = list(make_pairs(selected, view, k))
        begin = report.index("percent or points | short long step", report.index(label))
        short, long = score(pairs)
        for i, (s, t) in enumerate(zip(short, long)):
            values = map(float, report[begin+i+1].split()[-3:])
            assert all(abs(v-x) < .00000501 for v, x in zip(values, (s, t, t-s)))
        print(label, "12 rows verified, residual step", f"{long[10]-short[10]:+.5f}")
        checked = 0
        for item in report[begin+14:]:
            if not item or not item.startswith(("170", "all_July")):
                break
            codes = item.split()[0]
            drop = {r[0] for r in pairs if r[0].startswith("2017-07")} if codes == "all_July" else set(codes.split("+"))
            left = [r for r in pairs if r[0] not in drop]
            s, t = score(left)
            assert [sum(r[1] == j for r in left) for j in range(3)] == list(map(int, item.split()[1:4]))
            assert abs((t[10] - s[10]) - float(item.split()[-2])) < .0000501
            checked += 1
        assert checked == 9
        print("reported date deletion contrasts verified")


if __name__ == "__main__":
    main()
