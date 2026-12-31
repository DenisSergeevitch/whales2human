"""Post-score diagnostics, audit-plan.md. Earlier scores are never overwritten."""

from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clock
import forecast as f
import inventory
import sound

SIMPLE = ("Aa", "Ab", "Sa", "Sb")


def nearest(n, d):
    lo, mod = np.divmod(n, d)
    return np.clip(lo + ((mod * 2 > d) | ((mod * 2 == d) & (lo % 2 == 1))), 50, 450)


def delay(gap, k, method, value):
    if method[0] == "A":
        return nearest(gap + k * value, k)
    return nearest(gap * value, 1000 * k)


def fit(rows, dest):
    a, b, d = np.asarray([r[2:] for r in rows], dtype=np.int64).T
    results = []
    learned = {}
    for model in SIMPLE:
        last = model.endswith("b")
        values, ref = (
            (range(-150, 151), 0) if model.startswith("A") else (range(250, 2001, 5), 1000)
        )
        fits = []
        for v in values:
            t = delay(b if last else a, 1000, model, v)
            n = int(np.sum(np.abs(1000 * t - d) <= 12000))
            fits.append((-n, abs(v - ref), v))
            results.append(dict(model=model, parameter=v, n=len(rows), hits=n))
        learned[model] = min(fits)[2]
    f.table(dest / "clocks.tsv", results)
    print("chosen parameters", learned)
    return learned


def rows_for(d):
    records = defaultdict(list)
    with (d / "private-events.tsv").open() as stream:
        for r in csv.DictReader(stream, delimiter="\t"):
            if r["mask"] == "primary":
                records[r["file"]].append(
                    {
                        k: v
                        if k in ("key", "file", "mask", "panel", "period")
                        else float(v)
                        if "." in v
                        else int(v)
                        for k, v in r.items()
                    }
                )
    return records


def press(post, pre, d):
    def contrast(field):
        hit, left, right = sound.outcome(field, d)
        return hit - (left + right) / 2

    return int(post[d - 20]), contrast(post), contrast(pre)


def fourth(sheet, line, col, k):
    if col + 3 >= sheet.ncols:
        return None
    t = sheet.cell_value(line - 1, col + 3)
    return round(t * (1000 * k)) if isinstance(t, float) else None


def audit_row(r, sheet, pcm, k, dictionary, params):
    p = sound.Opening(r["x"], r["y"], r["z"], r["noise"], r["weakest"])
    post, pre = sound.scan(pcm, p, k)
    col = 4 if r["panel"] == "May" else 0
    t = sheet.cell_value(r["line"] - 1, col + 1)
    original = r["y"]
    issue = r["third"] + 4 * k
    mark = round(t * (1000 * k)) if isinstance(t, float) else None
    good = mark is not None and mark + 3 * k + k // 2 <= issue and mark > 4 * k
    local = original
    if good:
        energy = sound.energy(pcm[:issue], k, mark - 3 * k, mark + 3 * k)
        y = int(energy.argmax()) + mark - 3 * k
        good = p.x < y < p.z
        if good:
            local = y
    fourth_tick = fourth(sheet, r["line"], col, k)
    valid = fourth_tick is not None and p.z < fourth_tick < len(pcm)
    guesses = {m: r[m + "d"] for m in clock.METHODS}
    alt = dictionary.forecast(local - p.x, p.z - local, k)
    assert alt["M"][0] == guesses["M"]
    guesses.update({"local" + m: v[0] for m, v in alt.items()})
    for s, coef in params.items():
        guesses[s] = int(delay(p.y - p.x if s.endswith("a") else p.z - p.y, k, s, coef))
    result = dict(
        file=r["file"],
        line=r["line"],
        panel=r["panel"],
        key=r["key"],
        period=r["period"],
        rail=r["rail"],
        valid=int(good),
        shift_tick=local - p.y,
        beyond1=int(good and abs(local - p.y) > k),
        beyond3=int(good and abs(local - p.y) > 3 * k),
        mark_tick="na" if mark is None else original - mark,
        k=k,
        hasfourth=int(valid),
    )
    for model, d in guesses.items():
        hit, con, back = press(post, pre, d)
        marked = int(valid and abs(fourth_tick - p.z - k * d) <= 12 * k)
        result[model + "d"] = d
        result[model + "hit"] = hit
        result[model + "f"] = con
        result[model + "b"] = back
        result[model + "marked"] = marked
        if model in clock.METHODS:
            assert (hit, con, back) == (r[model + "fhit"], r[model + "f"], r[model + "b"])
            for offset in (60, 90):
                if 110 <= d <= 390:
                    a = d - 20
                    result[model + str(offset)] = (
                        hit - (int(post[a - offset]) + int(post[a + offset])) / 2
                    )
                else:
                    result[model + str(offset)] = "na"
    return result


def stats(rows, dest):
    summary, offset, split = [], [], []
    for name in ("2018-05-20", "2018-05-23", "May", "2022", "2023", "Remote"):
        xs = [r for r in rows if name in (r["period"], r["panel"])]
        for flag, subset in [
            ("all", xs),
            ("near", [r for r in xs if r["valid"] and not r["beyond3"]]),
            ("misplaced", [r for r in xs if r["beyond3"]]),
            ("near-clean", [r for r in xs if r["valid"] and not r["beyond3"] and not r["rail"]]),
        ]:
            if not subset:
                continue

            def col(key):
                return np.array([r[key] for r in subset])

            days = col("period")

            def avg(x, mask=None):
                use = np.ones(len(x), bool) if mask is None else mask
                if not np.any(use):
                    return "na"
                a = (
                    np.mean([np.mean(x[use & (days == d)]) for d in np.unique(days[use])])
                    if name == "May"
                    else np.mean(x[use])
                )
                return f"{a:.9f}"

            common = dict(sample=name, subset=flag, n=len(subset))
            for m in (*clock.METHODS, *["local" + m for m in clock.METHODS], *SIMPLE):
                hit = col(m + "hit")
                mark = col(m + "marked")
                score = col(m + "f")
                pref = col("Of") - col("Mf")
                summary.append(
                    dict(
                        **common,
                        model=m,
                        hit=avg(hit),
                        score=avg(score),
                        Ominus=avg(col("Of") - score),
                        newOminus=avg(col("localOf") - score),
                        back=avg(col(m + "b")),
                        marked=avg(mark),
                        both=(hit * mark).sum(),
                        other=(hit * (1 - mark)).sum(),
                        only_sheet=((1 - hit) * mark).sum(),
                        neither=((1 - hit) * (1 - mark)).sum(),
                    )
                )
            for rail in (-1, 0, 1):
                take = np.ones(len(subset), bool) if rail < 0 else col("rail") == rail
                if not take.any():
                    continue
                miss = np.abs(
                    np.array(
                        [
                            float(r["mark_tick"]) if r["mark_tick"] != "na" else np.nan
                            for r in subset
                        ]
                    )
                    / col("k")
                )
                split.append(
                    dict(
                        **common,
                        rail=rail,
                        count=take.sum(),
                        bad=sum(1 - col("valid")[take]),
                        beyond1=col("beyond1")[take].sum(),
                        beyond3=col("beyond3")[take].sum(),
                        median_abs_mark=f"{np.nanmedian(miss[take]):.6f}",
                        wins=(pref[take] > 0).sum(),
                        losses=(pref[take] < 0).sum(),
                        o_m=avg(pref, take),
                        new_o_m=avg(col("localOf") - col("Mf"), take),
                    )
                )
            if flag != "all":
                continue
            for m in "UMCLR":
                mask = (
                    (col("Od") >= 110)
                    & (col("Od") <= 390)
                    & (col(m + "d") >= 110)
                    & (col(m + "d") <= 390)
                )
                z = {}
                for key in ("f", "60", "90"):
                    a = np.array(
                        [r["O" + key] - r[m + key] if u else 0 for r, u in zip(subset, mask)]
                    )
                    z["d" + key] = avg(a, mask)
                offset.append(dict(sample=name, rival=m, n=int(mask.sum()), **z))
    f.table(dest / "diagnostic.tsv", summary)
    f.table(dest / "mispicks.tsv", split)
    f.table(dest / "flanks.tsv", offset)


def by_file(rows, dest):
    out = []
    for file in sorted({r["file"] for r in rows}):
        rr = [r for r in rows if r["file"] == file]
        out.append(
            dict(
                file=file,
                n=len(rr),
                rail=sum(r["rail"] for r in rr),
                beyond1=sum(r["beyond1"] for r in rr),
                beyond3=sum(r["beyond3"] for r in rr),
                O_M=sum(r["Of"] - r["Mf"] for r in rr),
                localO_M=sum(r["localOf"] - r["Mf"] for r in rr),
                wins=sum(r["Of"] > r["Mf"] for r in rr),
                losses=sum(r["Of"] < r["Mf"] for r in rr),
            )
        )
    f.table(dest / "files.tsv", out)


def run(s01, may, remote, dest):
    pairs = inventory.sources(s01, may, remote)
    training, _ = clock.read_dictionary(s01)
    dictionary = clock.Dictionary(training)
    params = fit(training, dest)
    records = rows_for(dest)
    events = []
    for table, path in pairs:
        sheet = xlrd.open_workbook(table).sheet_by_index(0)
        pcm, k = f.read_sound(path)
        events.extend(audit_row(r, sheet, pcm, k, dictionary, params) for r in records[table.stem])
    assert len(events) == 1618
    f.table(dest / "private-audit-marks.tsv", events)
    stats(events, dest)
    by_file(events, dest)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
