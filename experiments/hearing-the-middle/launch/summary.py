"""Write aggregate alarm, noise and pressure checks, never alarm times."""

from collections import Counter
import numpy as np
from base import forecast


def cut(rows, k, x):
    return [r for r in rows if r[k] == x]


def tab(r):
    return "NA" if r is None else round(float(r), 6)


def detection(head, files, rows):
    hr = sum(r["seconds"] for r in files) / 3600
    size = sum(r["rows"] for r in files)
    hit = sum(r["hit"] for r in rows)
    n = len(rows)
    counts = Counter(r["status"] for r in rows)
    return dict(
        **head,
        hours=tab(hr),
        refs=size,
        issued=n,
        matched=hit,
        recall=tab(hit / size if size else None),
        precision=tab(hit / n if n else None),
        unmatched_h=tab((n - hit) / hr),
        pair=sum(r["pair"] for r in rows),
        raw=sum(r["raw"] for r in rows),
        has4=sum(r["hasfourth"] for r in rows),
        before4=sum(r["before"] for r in rows),
        raw_before4=sum(r["before"] * r["raw"] for r in rows),
        clean_n=sum(1 - r["rail"] for r in rows),
        clean_hit=sum((1 - r["rail"]) * r["hit"] for r in rows),
        clean_raw_before4=sum((1 - r["rail"]) * r["before"] * r["raw"] for r in rows),
        early=counts["early"],
        tail=counts["tail"],
        full=counts["full"],
    )


def predict(head, rs, tag):
    counts = Counter(r["period"] for r in rs)
    eq = head["group"] == "May"
    ok = len(counts) == 2 if eq else bool(rs)
    w = np.array([1 / counts[r["period"]] if eq else 1.0 for r in rs])
    if len(rs):
        w /= sum(w)

    def mean(col):
        if not ok or not all(col in r for r in rs):
            return np.nan
        return float(w @ np.array([r[col] for r in rs]))

    out = dict(**head, subset=tag, n=len(rs), matches=sum(r["hit"] for r in rs))
    val = {}
    for t in "fb":
        for m in "OMR":
            c = m + t
            for suffix in ("hit", "left", "right", ""):
                val[c + suffix] = mean(c + suffix)
        for alt in "MR":
            val[t + "O" + alt] = val["O" + t] - val[alt + t]
    for alt in "MR":
        val["netO" + alt] = val["fO" + alt] - val["bO" + alt]
    return dict(**out, **{k: "NA" if np.isnan(v) else tab(v) for k, v in val.items()})


def report(dest, findings, issues, policies):
    det, pred, loo = [], [], []
    for panel in ["May", "Remote"]:
        panel_files = cut(findings, "panel", panel)
        keys = sorted({r["key"] for r in panel_files})
        periods = sorted({r["period"] for r in panel_files})
        for mode in policies:
            all_rows = cut(cut(issues, "mode", mode), "panel", panel)
            groups = [("panel", panel)] + [("period", d) for d in periods]
            if panel == "Remote":
                groups.extend(("key", d) for d in keys)
                for key in keys:
                    r = [r for r in all_rows if r["key"] != key and r["status"] == "full"]
                    loo.append(predict(dict(group="drop-" + key, mode=mode), r, "full"))
            for field, g in groups:
                head = dict(group=g, mode=mode)
                rs = cut(all_rows, field, g)
                det.append(detection(head, cut(panel_files, field, g), rs))
                full = cut(rs, "status", "full")
                pred.append(predict(head, full, "full"))
                if field == "panel":
                    print(
                        g,
                        mode,
                        len(rs),
                        "hits",
                        det[-1]["matched"],
                        "extra/h",
                        det[-1]["unmatched_h"],
                        "O, OM, OR",
                        *[pred[-1][c] for c in ("Of", "fOM", "fOR")],
                    )
                    tags = dict(
                        matched=cut(full, "hit", 1),
                        other=cut(full, "hit", 0),
                        raw_before=[r for r in full if r["raw"] and r["before"]],
                        no_rail=cut(full, "rail", 0),
                        future=[r for r in rs if r["status"] != "tail"],
                    )
                    for band, lo, hi in [("low", 0, 25), ("mid", 25, 40), ("high", 40, 200)]:
                        tags[band] = [
                            r for r in full if lo <= 10 * np.log10(r["weakest"] / r["noise"]) < hi
                        ]
                    for name, rows in tags.items():
                        pred.append(predict(head, rows, name))
    for name, rows in [("alarms", det), ("pressure", pred), ("omissions", loo)]:
        forecast.table(dest / (name + ".tsv"), rows)


def reference_noise(dest, ref, issues, policies):
    records = []
    for panel in ["May", "Remote"]:
        keys = [key for key, v in ref.items() if v["panel"] == panel]
        noise = np.array([10 * np.log10(float(ref[k]["noise"]) / int(ref[k]["k"])) for k in keys])
        snr = np.array(
            [10 * np.log10(float(ref[k]["weakest"]) / float(ref[k]["noise"])) for k in keys]
        )
        rails = np.array([int(ref[k]["rail"]) for k in keys])
        quartiles = np.searchsorted(np.quantile(noise, [0.25, 0.5, 0.75]), noise, side="right")
        bins = np.searchsorted([25, 40], snr, side="right")
        for mode in policies:
            found = {
                (r["file"], r["line"])
                for r in issues
                if r["panel"] == panel and r["mode"] == mode and r["hit"]
            }
            hit = np.array([k in found for k in keys])
            assert sum(hit) == len(found)
            for name, groups in [("noise_q", quartiles), ("weak_bin", bins), ("rail", rails)]:
                for g in np.unique(groups):
                    subset = groups == g
                    records.append(
                        dict(
                            panel=panel,
                            mode=mode,
                            split=name,
                            group=g,
                            count=subset.sum(),
                            matched=hit[subset].sum(),
                            recall=tab(hit[subset].mean()),
                            median_N=tab(np.median(noise[subset])),
                            median_weak_db=tab(np.median(snr[subset])),
                        )
                    )
    forecast.table(dest / "noise.tsv", records)
    linked = {f"CETI23-{j}" for j in [203, 205, 221, 222, 223, 224, 225]}
    forecast.table(
        dest / "linked.tsv",
        [
            predict(
                dict(group="drop-linked", mode=mode),
                [
                    r
                    for r in issues
                    if r["panel"] == "Remote"
                    and r["status"] == "full"
                    and r["mode"] == mode
                    and r["key"] not in linked
                ],
                "full",
            )
            for mode in policies
        ],
    )
