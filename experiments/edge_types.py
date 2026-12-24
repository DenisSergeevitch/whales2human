"""Classification of labelled S01 codas with a masked endpoint. See edge-types-plan.md."""
import argparse
import csv
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
FOUR = ("1+31", "1+32", "4D", "4R1", "4R2")
FIVE = ("1+1+3", "2+3", "5R1", "5R2", "5R3")
LABELS = sorted(FOUR + FIVE)
MODES = ("mixed", "restricted", "side", "raw")
VIEWS = ("clean", "first", "last")


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S01 SHA-256")
    train, test = [], []
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
            if not 2005 <= date.year <= 2012:
                counts["outside"] += 1
                continue
            block = "train" if date.year < 2010 else "test"
            n, label = int(row["nClicks"]), row["CodaType"]
            if n not in (4, 5):
                counts[block + "_other_lengths"] += 1
                continue
            if label not in (FIVE if n == 5 else FOUR):
                counts[f"{block}_other_label_{n}"] += 1
                continue
            x = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            if min(x) <= 0 or not all(np.isfinite(x)):
                counts[block + "_invalid"] += 1
                continue
            counts[f"{block}_used_{n}"] += 1
            (train if block == "train" else test).append((line, str(date), label, x))
    assert not {r[1] for r in train} & {r[1] for r in test}
    return train, test, counts


def fit(train, raw=False):
    templates = {}
    for name in LABELS:
        xs = np.asarray([x for _, _, y, x in train if y == name])
        if not len(xs):
            raise ValueError(f"Lost training class {name}")
        templates[name] = np.median(xs if raw else np.log(xs), axis=0)
    return templates


def visible(x, view):
    if view == "first":
        return x[:, 1:]
    if view == "last":
        return x[:, :-1]
    return x


def choices(x, templates, mode, edge=None):
    """No original label, onset, duration or count. Edge is explicit only for the oracle."""
    columns = {}
    for name in LABELS:
        t = templates[name]
        if len(t) == 3 and mode in ("side", "restricted"):
            continue
        if len(t) == x.shape[1]:
            candidates = [t]
        elif len(t) == x.shape[1] + 1:
            candidates = [t[1:], t[:-1]]
            if mode == "side":
                assert edge in ("first", "last")
                candidates = [candidates[int(edge == "last")]]
        else:
            continue
        columns[name] = np.minimum.reduce(
            [np.sqrt(np.mean((x-z)**2, axis=1)) for z in candidates])
    names = np.array(list(columns))
    distances = np.column_stack(list(columns.values()))
    order = np.argsort(distances, axis=1, kind="stable")[:, :2]
    d1, d2 = np.take_along_axis(distances, order, axis=1).T
    keep = (d1 <= .25) & (d2 > 0) & (d1 <= .70*d2)
    if mode == "raw":
        keep[:] = True
    return names[order[:, 0]], names[order[:, 1]], d1, d2, keep


def score(train, test, modes=MODES):
    data = {}
    for mode in modes:
        tmpl = fit(train, raw=mode == "raw")
        for n in (5, 4):
            if n == 4 and mode not in ("raw", "mixed"):
                continue
            rows = [r for r in test if len(r[3]) == n-1]
            gaps = np.array([r[3] for r in rows])
            full = gaps if mode == "raw" else np.log(gaps)
            for v in (VIEWS if n == 5 else ("four",)):
                x = visible(full, v)
                ans = choices(x, tmpl, mode, v if mode == "side" else None)
                data[mode, v] = dict(line=np.array([r[0] for r in rows]),
                                     date=np.array([r[1] for r in rows]),
                                     true=np.array([r[2] for r in rows]),
                                     **dict(zip(("pred", "runner", "d1", "d2", "keep"), ans)))
    return data


def group_masks(values):
    for name in np.unique(values):
        yield name, values == name


def by_day(values, dates):
    return np.array([np.mean(values[ix]) for _, ix in group_masks(dates)])


def error(d):
    return d["pred"] != d["true"]


def rate(num, den):
    return num/den if den else ""


def summary(d, clean, ix):
    wrong = error(d)
    old = error(clean)
    keep = d["keep"] & ix
    n, yes = int(ix.sum()), int(keep.sum())
    e, ek = int((ix & wrong).sum()), int((keep & wrong).sum())
    return dict(n=n, dates=len(set(d["date"][ix])), errors=e, risk=e/n,
                flips=int(((d["pred"] != clean["pred"]) & ix).sum()),
                broken=int((ix & wrong & ~old).sum()), repaired=int((ix & ~wrong & old).sum()),
                kept=yes, rejected=n-yes, reject_rate=(n-yes)/n, kept_errors=ek,
                kept_risk=rate(ek, yes), kept_errors_per_input=ek/n)


def confusions(d, clean, exclude=""):
    rows = []
    for a, mask in group_masks(d["true"]):
        mask &= d["date"] != exclude
        n = int(mask.sum())
        if not n:
            continue
        for b in LABELS:
            if b == a:
                continue
            ix = mask & (d["pred"] == b)
            k = int(ix.sum())
            if k:
                rows.append(dict(source=a, target=b, errors=k, n=n, fraction=k/n,
                                 new=int((ix & ~error(clean)).sum()),
                                 kept_errors=int((ix & d["keep"]).sum()),
                                 affected_dates=len(set(d["date"][ix]))))
    return sorted(rows, key=lambda r: (-r["fraction"], -r["errors"], r["source"], r["target"]))


def contrast(data, mode="mixed", exclude=""):
    a, b = data[mode, "first"], data[mode, "last"]
    use = a["date"] != exclude
    dif = error(a).astype(int) - error(b).astype(int)
    return by_day(dif[use], a["date"][use])


def delete_dates(train, test, fixed):
    rows = []
    for phase, block in [("train", train), ("test", test)]:
        for date in sorted({r[1] for r in block}):
            if phase == "train":
                data = score([r for r in train if r[1] != date], test, ("mixed", "restricted", "side"))
            else:
                data = fixed
            row = dict(phase=phase, removed=date, difference=contrast(data, exclude=date).mean())
            for m in ("restricted", "side"):
                row[m + "_difference"] = contrast(data, m, date).mean()
            for m in ("mixed", "restricted"):
                for v in ("first", "last"):
                    pairs = confusions(data[m, v], data[m, "clean"], date)
                    key = f"{m}_{v}"
                    if pairs:
                        top = pairs[0]
                        row[key] = top["source"] + " to " + top["target"]
                        row[key+"_fraction"] = top["fraction"]
                    else:
                        row[key] = row[key+"_fraction"] = ""
            rows.append(row)
    return rows


def save(path, records):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def write_data(out, data):
    cases, totals, details, daily, pairs = [], [], [], [], []
    for (m, v), d in data.items():
        clean = data[m, "four" if v == "four" else "clean"]
        key = dict(mode=m, view=v)
        for line, date, y, p, runner, d1, d2, keep in zip(*d.values()):
            cases.append(dict(line=line, view=v, mode=m, pred=p, keep=int(keep),
                              date=date, truth=y, runner=runner, best=d1, second=d2))
        totals.append(dict(**key, **summary(d, clean, np.ones(len(d["true"]), bool)),
                           date_risk=by_day(error(d), d["date"]).mean()))
        for y, ix in group_masks(d["true"]):
            details.append(dict(**key, label=y, **summary(d, clean, ix)))
        for t, ix in group_masks(d["date"]):
            daily.append(dict(**key, date=t, **summary(d, clean, ix)))
        for row in confusions(d, clean):
            pairs.append(dict(**key, **row))
    for name, rows in (("cases", cases), ("summary", totals), ("by_type", details),
                       ("by_date", daily), ("confusions", pairs)):
        save(out/(name+".csv"), rows)
    return totals


def accounting(data, out):
    """Post-score breakdown. The two forced choices use identical five-label scores."""
    rows = []
    clean = data["mixed", "clean"]
    for v in ("first", "last"):
        full, restricted = data["mixed", v], data["restricted", v]
        assert np.array_equal(full["line"], restricted["line"])
        short = np.isin(full["pred"], FOUR)
        assert np.array_equal(full["pred"][~short], restricted["pred"][~short])
        rows.append(dict(view=v, four_label=int(short.sum()),
                         five_label_error=int((~short & error(full)).sum()),
                         fixed_by_count=int((error(full) & ~error(restricted)).sum()),
                         still_wrong=int((short & error(restricted)).sum())))
    save(out/"accounting.csv", rows)
    both = (~error(clean) & (data["mixed", "first"]["pred"] == "4D") &
            (data["mixed", "last"]["pred"] == "2+3") & (clean["true"] == "1+1+3"))
    print("1+1+3 correct then 4D and 2+3", int(both.sum()), "on",
          len(set(clean["date"][both])), "dates")


def run(path, out):
    train, test, counts = read(path)
    out.mkdir(exist_ok=True, parents=True)
    save(out/"flow.csv", [dict(category=k, n=v) for k, v in sorted(counts.items())])
    inventory = []
    for phase, subset in [("train", train), ("test", test)]:
        for y in LABELS:
            dates = [r[1] for r in subset if r[2] == y]
            inventory.append(dict(phase=phase, label=y, rows=len(dates), dates=len(set(dates))))
    save(out/"inventory.csv", inventory)
    data = score(train, test)
    totals = write_data(out, data)
    accounting(data, out)
    removed = delete_dates(train, test, data)
    save(out/"deletions.csv", removed)
    vals = contrast(data)
    bootstrap = np.random.default_rng(20261221).choice(vals, (20000, len(vals))).mean(axis=1)
    limits = np.quantile(bootstrap, [.025, .975])
    a, b = (error(data["mixed", v]) for v in ("first", "last"))
    disc = int((a != b).sum())
    minimum = min(r["difference"] for r in removed)
    verdict = ("inconclusive" if len(vals)<20 or disc<20 else
               "pass" if vals.mean() >= .05 and minimum>0 else "fail")
    s2010 = [r for r in test if r[1].startswith("2010-")]
    sub = score(train, s2010, ("mixed",))
    diagnostics = dict(dates=len(vals), first_only=int((a & ~b).sum()),
                       last_only=int((b & ~a).sum()), both_wrong=int((a & b).sum()),
                       different_correctness=disc, first_minus_last=vals.mean(),
                       low=limits[0], high=limits[1], min_deletion=minimum,
                       max_deletion=max(r["difference"] for r in removed),
                       raw=contrast(data, "raw").mean(),
                       only_2010=contrast(sub).mean(), verdict=verdict)
    save(out/"contrast.csv", [diagnostics])
    for r in totals:
        print(r["mode"], r["view"], r["errors"], "/", r["n"], "kept errors",
              r["kept_errors"], "/", r["kept"], "date risk", round(r["date_risk"], 6))
    print(diagnostics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    run(**vars(parser.parse_args()))
