"""Upper bound on date-specific signed adjustments to the frozen T-3404 forecasts."""
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

report = Path(__file__).resolve().parents[1] / "theories/failed/paired-effort.md"
raw = report.read_bytes()
if sha256(raw).hexdigest() != "e755cb2c423a747bee117e36ffa7f74ae9ff11d87d5182cfd19cbb0f53ae8291":
    raise ValueError("Use the T-3404 report at 27cff6c5a4")
text = raw.decode()
rows = [line.split("|") for line in text.splitlines() if line.startswith("| ") and " · " in line]
counts = [tuple(map(int, row[2].split("/"))) for row in rows]
if counts != [(111, 434), (34, 138), (88, 301), (88, 203), (232, 436), (187, 335)]:
    raise ValueError("Unexpected exposure or decision counts")

history = [D(row[3]) for row in rows]
gains = [h - D(row[4]) for h, row in zip(history, rows)]
for row, gain in zip(rows, gains):
    print(row[1].strip(), f"{gain:+.6f}")

# For any multiplier t in [-1, 1], t*d <= |d| and t - t*t <= 1/4.
linear = sum(map(abs, gains)) / 6 + D("0.000001")
curve = D(text.split(" h². A small")[0].split()[-1]) + D("0.0000000005")
extra = D("1.05").ln() ** 2 * curve / 4
baseline = sum(history) / 6 - D("0.0000005")
print("Terms", linear, extra, "history floor", baseline)
print("Relative ceiling (%)", 100 * (linear + extra) / baseline)

# Independent integer transcription in millionths. Replacing ln(1.05) by
# 1/20 and the mean curvature by 153/1000 gives a looser rational bound.
pairs = [(104892, 105528), (150804, 148482), (113433, 113599),
         (83728, 84021), (151892, 152191), (88273, 88391)]
numerator = sum(abs(a - b) + 1 for a, b in pairs)
denominator = sum(a for a, _ in pairs) - 3
bound = (numerator + 6 * 10**6 * Fraction(153, 1000 * 400 * 4)) / denominator
print("Rational ceiling (fraction of history)", bound, "or", float(100 * bound), "%")

# Exploratory scenario proposed by @crimeacs. The report gives only the mean.
c = D("1.05").ln() ** 2 * curve
for label, limits in [("signed", (-1, 1)), ("nonnegative", (0, 1)), ("free", None)]:
    savings = []
    for d in gains:
        t = (d + c) / (2 * c)
        if limits:
            t = min(limits[1], max(limits[0], t))
        savings.append(t * d + (t - t * t) * c)
    print(label, "saving (%)", 100 * sum(savings) / sum(history))
    if label == "signed":
        print("1 July share (%)", 100 * savings[1] / sum(savings))
        print("omit 1 July (%)", 100 * (sum(savings) - savings[1]) /
              (sum(history) - history[1]))
