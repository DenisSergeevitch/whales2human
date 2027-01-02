"""Join the sealed scores and count both pair retrieval and exact pulse order."""

import csv
import hashlib
import itertools
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import choose

METRICS = (
    "primary",
    "best",
    "average",
    "internal",
    "distance",
    "ch3_excess",
    "ch3_best",
    "ch3_mean",
)
HEAD = (*METRICS, "true", "switched", "both")
EPS = 1e-8


def compare(x, y):
    return 0.5 if abs(x - y) <= EPS else float(x > y)


def similarities(a, b):
    # All nine comparisons, independent of any three-pulse assignment.
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    if not norm:
        return 0.0
    return max(abs(np.correlate(a, b, "full")[191:320])) / norm


def metrics(values, row, expected):
    top = max(values)
    avg = mean(values)
    match = values[expected] > max(values[:expected] + values[expected + 1 :]) + EPS
    left, right = choose.packets(row)[:, :, :, 2]
    h, k = (
        mean(similarities(x, y) for x, y in itertools.combinations(p, 2))
        for p in (left, right)
    )
    grid = np.array([[similarities(x, y) for y in right] for x in left])
    mx = max(np.mean(grid[range(3), p]) for p in itertools.permutations(range(3)))
    mu = grid.mean()
    return (top - avg, top, avg, min(h, k), -abs(h - k), mx - mu, mx, mu, int(match))


def write(path, rows):
    with path.open("w", newline="") as out:
        w = csv.DictWriter(
            out, fieldnames=rows[0].keys(), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        for r in rows:
            w.writerow(
                {k: f"{v:.10g}" if isinstance(v, float) else v for k, v in r.items()}
            )


def joined(d):
    arr = np.load(d / "packets.npy", allow_pickle=False, mmap_mode="r")
    questions = defaultdict(dict)
    with (d / "key.tsv").open() as key, (d / "reader.tsv").open() as pred:
        targets = csv.DictReader(key, delimiter="\t")
        outputs = csv.DictReader(pred, delimiter="\t")
        assert outputs.fieldnames == choose.HEADER
        for n, (r, v, packet) in enumerate(zip(targets, outputs, arr, strict=True)):
            assert n == int(r["row"]) == int(v["row"])
            group = tuple(
                r[t] for t in ("label", "day", "file", "case", "link", "adjacent")
            )
            slot = (int(r["u"] == r["j"]), int(r["v"] == r["j"]))
            assert slot not in questions[group]
            scores = [float(v[p]) for p in choose.HEADER[1:]]
            expected = choose.HEADER[1:].index("p" + r["want"])
            questions[group][slot] = metrics(scores, packet, expected)
    pairs = []
    for group in sorted(questions):
        label, day, file, case, link, adj = group
        a, b, c, e = [questions[group][k] for k in itertools.product((0, 1), repeat=2)]
        row = {
            "label": label,
            "day": day,
            "file": file,
            "case": case,
            "link": link,
            "adj": adj,
        }
        for t, k in enumerate(METRICS):
            row[k] = compare(a[t] + e[t], b[t] + c[t])
        row["true"] = (a[-1] + e[-1]) / 2
        row["switched"] = (b[-1] + c[-1]) / 2
        row["both"] = int(a[-1] + e[-1] == 2 and b[-1] + c[-1] == 0)
        pairs.append(row)
    assert len(pairs) == 260
    write(d / "decisions.tsv", pairs)
    return pairs


def summarize(pairs, d):
    reports = []
    dates = []
    for nearby, label in itertools.product((0, 1), "ED"):
        tag = "near" if nearby else "full"
        vals = [
            q for q in pairs if q["label"] == label and (not nearby or q["adj"] == "1")
        ]
        print(
            tag,
            label,
            "raw n primary best mean ch3_mean true switched then balanced primary true switched",
        )
        state = {}
        for link in ("AC", "BD", "AB", "CD"):
            data = [q for q in vals if q["link"] == link]
            state[link] = {r["case"]: r["primary"] for r in data}
            daily = defaultdict(lambda: defaultdict(list))
            for r in data:
                daily[r["day"]][r["file"]].append(r)
            rows = []
            for day, files in sorted(daily.items()):
                rates = {
                    k: mean(mean(p[k] for p in part) for part in files.values())
                    for k in HEAD
                }
                rows.append(
                    dict(
                        set=tag,
                        label=label,
                        link=link,
                        day=day,
                        files=len(files),
                        pairs=sum(map(len, files.values())),
                        **rates,
                    )
                )
            dates.extend(rows)
            scores = {k: mean(r[k] for r in rows) for k in HEAD}
            worst = (
                min(
                    mean(r["primary"] for r in rows if r["day"] != day) for day in daily
                )
                if len(daily) > 1
                else None
            )
            report = dict(
                set=tag,
                label=label,
                link=link,
                days=len(rows),
                files=sum(r["files"] for r in rows),
                pairs=len(data),
                **scores,
                worst=worst if worst is not None else "NA",
            )
            reports.append(report)
            print(
                link,
                len(data),
                *(
                    f"{sum(q[k] for q in data):g}"
                    for k in ("primary", "best", "average", "ch3_mean")
                ),
                *(int(sum(2 * q[k] for q in data)) for k in ("true", "switched")),
                *(f"{scores[k]:.6f}" for k in ("primary", "true", "switched")),
            )
            if label == "E" and not nearby and link == "AC":
                lead = scores["primary"] - max(
                    scores[k] for k in ("internal", "distance", "ch3_excess")
                )
                passes = (
                    len(rows) >= 5
                    and len(data) >= 30
                    and scores["primary"] >= 0.75
                    and lead >= 0.05
                    and worst >= 0.65
                )
                print(
                    "planned diagnostic",
                    passes,
                    "lead",
                    round(lead, 6),
                    "worst omit",
                    round(worst, 6),
                )
        assert set(state["AC"]) == set(state["BD"])
        joint = list(zip(state["AC"].values(), state["BD"].values(), strict=True))
        assert all(t in (0, 1) for pair in joint for t in pair)
        print(
            "AC and BD, AC only, BD only, neither",
            *(joint.count(t) for t in [(1, 1), (1, 0), (0, 1), (0, 0)]),
        )
    write(d / "summary.tsv", reports)
    write(d / "days.tsv", dates)


def main(d):
    for line in (HERE / "stages.sha256").read_text().splitlines():
        digest, name = line.split()
        with (d / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest, name
    summarize(joined(d), d)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
