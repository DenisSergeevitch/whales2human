"""Audit same-sheet, delayed repetitions. See arrival-repeat-plan.md."""

from pathlib import Path
import hashlib
from itertools import combinations
import sys
import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrival_paths as ap
from arrival_scene import strongest, idx, S


def catalogue(root, out):
    summary, all_pairs = [], []
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = root / Path(name).name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        data = {}
        for i in range(1, sh.nrows):
            row = sh.row_values(i)
            t = np.array([round(v * 60000) for v in row[4:] if v != ""])
            assert len(t) == int(row[0])
            if len(t) >= 4:
                data[i + 1] = t
        equal = 0
        pairs = []
        for i, j in combinations(sorted(data, key=lambda q: data[q][0]), 2):
            x, y = data[i], data[j]
            if len(x) != len(y):
                continue
            equal += 1
            d = (y - x) / 60
            if 20 <= d[0] <= 100:
                pairs.append(
                    dict(
                        file=path.stem,
                        i=i,
                        j=j,
                        n=len(x),
                        start=d[0],
                        minimum=d.min(),
                        maximum=d.max(),
                        spread=np.ptp(d),
                        both_nonfocal=sh.cell_value(i - 1, 1) == sh.cell_value(j - 1, 1) == 0,
                    )
                )
        summary.append(
            dict(
                file=path.stem,
                rows=sh.nrows - 1,
                usable=len(data),
                equal=equal,
                close=len(pairs),
                narrow=sum(p["spread"] <= 3 for p in pairs),
                wide=sum(p["spread"] <= 10 for p in pairs),
            )
        )
        all_pairs.extend(pairs)
    assert len(summary) == 27
    for date in ("sw140", "sw143", "sw"):
        subset = [r for r in summary if r["file"].startswith(date)]
        print(
            date,
            len(subset),
            {
                k: sum(int(r[k]) for r in subset)
                for k in ["rows", "usable", "equal", "close", "narrow", "wide"]
            },
        )
    for r in all_pairs:
        if r["spread"] <= 10:
            print(r["file"], r["i"], r["j"], r["n"], round(r["spread"], 3))
    ap.save(out, "sheet_counts.csv", summary)
    ap.save(out, "sheet_pairs.csv", all_pairs)


def pulse(calls, pcm, out):
    a, b = calls["a15"][7], calls["b19"][7]
    observed = calls["a15"][8]
    rows = []
    for k, (p, q) in enumerate(zip(ap.rms(pcm["a15"], a), ap.rms(pcm["b19"], b))):
        x = strongest(p, -2, 2)
        y = strongest(q, -2, 2)
        u = strongest(p, x / S + 40, x / S + 65)
        v = strongest(q, y / S + 40, y / S + 65)
        target = x + v - y

        def value(lag, win=2):
            return p[idx + strongest(p, lag / S - win, lag / S + win)]

        def db(v, ref):
            return 20 * np.log10(v / ref)

        d = observed[k] - a[k]
        other = [value(target + s * S) for s in (-10, -5, 5, 10)]
        echo = p[idx + u]
        later = ap.rms(pcm["a15"], [observed[k]])[0]
        third = strongest(later, (v - y) / S - 2, (v - y) / S + 2)
        row = dict(
            click=k + 1,
            first_a=a[k] + x,
            first_b=b[k] + y,
            predicted_a=a[k] + target,
            actual_a=a[k] + u,
            actual_b=b[k] + v,
            second_a_label=observed[k],
            residual_label=(d - target) / S,
            residual_peak=(u - target) / S,
            delta_a=(u - x) / S,
            delta_b=(v - y) / S,
            relative_a=db(echo, p[idx + x]),
            relative_b=db(q[idx + v], q[idx + y]),
            win=bool(value(target) > max(other)),
            level_over_best_flank=db(value(target), max(other)),
            further_vs_second_db=db(later[idx + third], echo),
        )
        rows.append(row)
        print(
            k + 1,
            "A B delays, label, peak errors ms, vs flank, further dB",
            np.round(
                [
                    row[s]
                    for s in [
                        "delta_a",
                        "delta_b",
                        "residual_label",
                        "residual_peak",
                        "level_over_best_flank",
                        "further_vs_second_db",
                    ]
                ],
                3,
            ),
        )
    for k in ("residual_label", "residual_peak"):
        print(
            k,
            "0,-10,-5,5,10",
            *[sum(abs(r[k] - s) <= 2 for r in rows) for s in (0, -10, -5, 5, 10)],
        )
    ap.save(out, "repeat.csv", rows)


if __name__ == "__main__":
    raw, sheets, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    catalogue(sheets, out)
    calls, _, pcm = ap.load(raw)
    pulse(calls, pcm, out)
