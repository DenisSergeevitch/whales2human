"""Generate two self-contained SVGs directly from the released tables."""

import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, LINE = "#102f42", "#425f70", "#d9e3e7"
LOSS, WIN = "#b3432a", "#00766c"


def rows(path):
    with (HERE / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def label(x, y, value, size=18, color=INK, bold=False, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
        f'fill="{color}" font-weight="{700 if bold else 400}">{escape(str(value))}</text>'
    )


def box(x, y, w, h, fill):
    return f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{fill}"/>'


def save(name, h, title, desc, parts):
    body = "\n".join(parts)
    (HERE / "results" / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{h}" viewBox="0 0 960 {h}" '
        f'role="img" aria-labelledby="title description">\n<title id="title">{escape(title)}</title>\n'
        f'<desc id="description">{escape(desc)}</desc>\n<rect width="960" height="{h}" fill="white"/>\n'
        f'<g font-family="Arial, Helvetica, sans-serif">\n{body}\n</g>\n</svg>\n',
        encoding="utf-8",
    )


def plot_gains():
    folds = rows("results/scores.csv")
    primary = rows("results/comparisons.csv")[0]
    title = "Temperature improved predictions in only three of seven years"
    parts = [
        label(32, 38, "GALÁPAGOS   /   SPERM WHALE CODAS", 15, WIN, True),
        label(32, 82, title, 28, INK, True),
        label(
            32,
            116,
            "Effect on prediction error of adding the previous three days’ mean temperature anomaly",
            18,
            MUTED,
        ),
        label(32, 162, "Test year", 16, MUTED, True),
        label(162, 162, "Days", 16, MUTED, True, "end"),
        label(205, 162, "Higher error", 16, LOSS, True),
        label(777, 162, "Lower error", 16, WIN, True, "end"),
        label(924, 162, "MSE gain", 16, MUTED, True, "end"),
        box(32, 177, 894, 1, LINE),
        box(22, 543, 916, 55, "#edf4f6"),
    ]
    zero = 605
    for tick in (-30, -20, -10, 0, 10):
        x = zero + tick * 12
        parts += [
            box(x, 179, 1.5 if tick == 0 else 1, 417, MUTED if tick == 0 else LINE),
            label(x, 622, f"{tick:+}%" if tick else "0", 16, MUTED, False, "middle"),
        ]
    for j, row in enumerate([*folds, primary]):
        y = 207 + 48 * j if j < 7 else 570
        delta = float(row["relative_pct"])
        end = zero + 12 * delta
        shade = WIN if delta > 0 else LOSS
        parts += [
            label(32, y + 7, row.get("year", "Overall"), 20, INK, True),
            label(
                162,
                y + 7,
                row.get("test_days", sum(int(f["test_days"]) for f in folds)),
                18,
                MUTED,
                False,
                "end",
            ),
            box(min(zero, end), y - 9, abs(end - zero), 18, shade),
            f'<circle cx="{end:.3f}" cy="{y}" r="4" fill="{shade}"/>',
            label(924, y + 7, f"{delta:+.2f}%".replace("-", "−"), 20, shade, True, "end"),
        ]
    parts += [
        label(
            32,
            664,
            "Gain = percentage reduction in mean squared error (MSE) relative to the baseline.",
            17,
            MUTED,
        ),
        label(
            32,
            690,
            "Overall gain compares the two average errors, weighting each survey year equally.",
            17,
            MUTED,
        ),
        label(
            32,
            728,
            "Hersh et al. (2022)  /  NOAA OISST v2.1  /  75 days and 338 overlapping pairs",
            15,
            MUTED,
        ),
    ]
    save(
        "gains.svg",
        750,
        title,
        "The overall mean squared error rose 3.90%. The largest losses were in 1987 and 2013.",
        parts,
    )


def plot_example():
    days = {r["date"]: r for r in rows("data/codas.csv")}
    a, b = days["1999-03-13"], days["1999-04-06"]
    title = "Similar temperature anomalies, different click counts"
    parts = [
        label(32, 38, "GALÁPAGOS   /   SLOW-INCREASING CLAN   /   1999", 15, WIN, True),
        label(32, 82, title, 30, INK, True),
        label(
            32,
            117,
            "The three-day temperature anomalies differed by 0.08 °C. Recording sites were 3.5 km apart.",
            18,
            MUTED,
        ),
        box(32, 147, 19, 19, INK),
        label(61, 163, "13 March   ·   79 codas", 18, INK, True),
        box(345, 147, 19, 19, WIN),
        label(374, 163, "6 April   ·   59 codas", 18, WIN, True),
    ]
    for pct in (0, 25, 50, 75, 100):
        y = 475 - 2.6 * pct
        parts += [
            label(80, y + 6, str(pct) + "%", 16, MUTED, False, "end"),
            box(92, y, 833, 1, LINE),
        ]
    for i, k in enumerate(["2", "3", "4", "5", "6", "7", "8", "9", "10plus"]):
        x = 138 + 92 * i
        for offset, day, color in [(-29, a, INK), (2, b, WIN)]:
            p = 100 * int(day["n" + k]) / int(day["n"])
            if p > 0:
                parts.append(box(x + offset, 475 - p * 2.6, 27, p * 2.6, color))
            if p > 25 or i == 1:
                parts.append(
                    label(x + offset + 13.5, 465 - p * 2.6, f"{p:.0f}%", 16, color, True, "middle")
                )
        parts.append(label(x, 503, k.replace("plus", "+"), 17, INK, True, "middle"))
    parts += [
        label(508, 537, "Clicks per coda", 18, INK, True, "middle"),
        label(
            32,
            582,
            "Each bar shows the share of that day’s recorded codas. The caller identities are unknown.",
            17,
            MUTED,
        ),
        label(
            32,
            616,
            "Hersh et al. (2022)  /  NOAA OISST v2.1  /  Largest prediction error in the sample",
            15,
            MUTED,
        ),
    ]
    save(
        "example.svg",
        638,
        title,
        "Three-click codas accounted for 72 of 79 on 13 March and none of 59 on 6 April.",
        parts,
    )


if __name__ == "__main__":
    plot_gains()
    plot_example()
