"""Summarize the sound-only issues before and after the retrospective join."""

from collections import defaultdict, Counter
import csv
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forecast
import clock


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def join(marked, events):
    files = defaultdict(list)
    for r in marked:
        if r["mask"] == "primary":
            files[r["file"]].append(r)
    counts, matched = Counter(), defaultdict(set)
    for r in events:
        period = r["period"]
        for field in ("pair", "triple"):
            r[field] = False
        for m in files.get(r["file"], ()):
            assert m["k"] == r["k"]

            def near(c):
                return abs(int(r[c]) - int(m[c])) <= 3 * int(r["k"])

            if near("x") and near("z"):
                for field in ("pair", "triple") if near("y") else ("pair",):
                    r[field] = True
                    matched[(period, field)].add((m["file"], m["line"]))
        counts[period, "issues"] += 1
        for field in ("pair", "triple"):
            counts[period, field] += int(r[field])
    counts_m = Counter(m["period"] for v in files.values() for m in v)
    return [
        dict(
            period=p,
            sheet=counts_m[p],
            issues=counts[p, "issues"],
            rows_pair=len(matched[p, "pair"]),
            issues_pair=counts[p, "pair"],
            rows_triple=len(matched[p, "triple"]),
            issues_triple=counts[p, "triple"],
        )
        for p in sorted(counts_m)
    ]


def groups(events):
    by_panel = defaultdict(list)
    for row in events:
        by_panel[row["panel"], row["phone"]].append(row)
    for (panel, phone), records in sorted(by_panel.items()):
        yield panel, phone, "future", records
        rs = [r for r in records if r["status"] == "full"]
        if rs:
            yield panel, phone, "both", rs
        if panel in ("May", "Remote"):
            for t in sorted({r["period"] for r in rs}):
                yield panel, phone, t, [r for r in rs if r["period"] == t]
            if panel == "Remote":
                for t in sorted({r["key"] for r in rs}):
                    yield panel, phone, t, [r for r in rs if r["key"] == t]
            for field in ("triple", "pair"):
                for test in (False, True):
                    sub = [r for r in rs if r[field] == test]
                    if sub:
                        yield panel, phone, ("" if test else "off-") + field, sub


def stats(events):
    for panel, p, tag, rows in groups(events):
        may = panel == "May"
        u = np.array([r["period" if may else "key"] for r in rows])
        counts = Counter(u)
        w = np.array([1 / counts[key] if may else 1.0 for key in u])
        w /= w.sum()

        def col(c):
            return np.array([float(r[c] or "nan") for r in rows])

        def avg(x):
            return f"{np.sum(x * w):.9f}" if np.isfinite(x).all() else "-"

        for method, ref in [(m, None) for m in clock.METHODS] + [
            ("O", m) for m in clock.METHODS[1:]
        ]:

            def delta(c):
                return col(method + c) - (col(ref + c) if ref else 0)

            score, raw = delta("f"), delta("fhit")
            back = delta("b")
            apart = (
                np.abs(col(method + "d") - col(ref + "d")) > 24 if ref else np.ones(len(rows), bool)
            )
            leave = [
                np.average(score[u != key], weights=w[u != key])
                for key in sorted(counts)
                if len(counts) > 1
            ]
            yield dict(
                panel=panel,
                phone=p,
                subset=tag,
                n=len(rows),
                model=method,
                vs=ref or "0",
                hit=avg(raw),
                left=avg(delta("fleft")),
                right=avg(delta("fright")),
                score=avg(score),
                back=avg(back),
                adj=avg(score - back),
                omit_min=f"{min(leave):.9f}" if leave else "-",
                nonoverlap=apart.sum() if ref else "-",
                only1=((raw > 0) & apart).sum(),
                only2=((raw < 0) & apart).sum(),
            )


def report(dest):
    events = read(dest / "private-online.tsv")
    matched = join(read(dest / "private-events.tsv"), events)
    forecast.table(dest / "online-join.tsv", matched)
    s = list(stats(events))
    forecast.table(dest / "online-score.tsv", s)
    print("Primary scores and diagnostic scores")
    for r in s:
        if (r["panel"] in ("May", "Remote") and r["subset"] == "both") or (
            r["panel"] in ("WhAM", "Mauritius")
            and r["subset"] == "future"
            and r["model"] == "O"
            and r["vs"] in ("0", "M")
        ):
            print(
                r["panel"],
                r["phone"],
                r["model"],
                r["vs"],
                r["n"],
                r["score"],
                r["adj"],
                r["omit_min"],
            )
    for row in matched:
        print(row)


if __name__ == "__main__":
    report(Path(sys.argv[1]))
