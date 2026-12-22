"""T-1026. Can the other EC2 dates supply replies or check the acoustic cue?"""

import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clan_pause as cp

BOOKS = {
    "S82R": ("allcodas", "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"),
    "S28V": ("FULL", "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"),
}


def workbook(root, source):
    sheet, checksum = BOOKS[source]
    with (root/(source+".xlsx")).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError(f"Check {source} version")
        stream.seek(0)
        book = load_workbook(stream, read_only=True, data_only=True)
        rows = iter(book[sheet].values)
        header = next(rows)
        if source == "S28V":
            print("FULL columns before ICI1", header[:header.index("ICI1")])
        for row in rows:
            yield dict(zip(header, row))
        book.close()


def audit(root):
    keys = {int(r["codaNUM2018"]): r for _, r in cp.rows(root, "S01/DominicaCodas.csv")
            if r["Clan"] == "EC2"}
    timed = {int(r["codaNUM2018"]): r for _, r in cp.rows(root, "retag.csv")
             if r["Tag"] == "sw103a"}
    seen, early, late = set(), [], []
    for r in workbook(root, "S82R"):
        k = r["codaNUM2018"]
        if k not in keys:
            continue
        old = keys[k]
        day = datetime.strptime(old["Date"].replace("-", "/"), "%d/%m/%Y")
        if (k in seen or day != r["Date"] or old["Unit"] != r["Unit"]
                or int(old["IDN"]) != r["IDN"]):
            raise ValueError(f"Bad join at {k}")
        seen.add(k)
        if int(old["nClicks"]) != r["nClicks"]:
            print("count conflict", k, old["nClicks"], r["nClicks"], "last gap", r["ICI3"])
        if day.year <= 2012:
            early.append(r)
        else:
            late.append(r)
            if k not in timed:
                near = [j for j, q in timed.items() if q["REC"] == r["REC"]
                        and float(q["TsTo"]) <= r["TsTo"]+12
                        and float(q["TsTo"])+sum(float(q[f"ICI{i}"]) for i in (1, 2, 3))
                        >= r["TsTo"] and int(q["nClicks"]) >= 4 and q["Focal"] == "0.0"]
                print("only in catalogue", k, "clicks", r["nClicks"], "nearby A keys", near)
            else:
                q = timed[k]
                if (q["REC"] != r["REC"] or abs(float(q["TsTo"])-r["TsTo"]) > .0001
                        or int(q["Whale"]) != r["Whale"] or float(q["Focal"]) != r["Focal"]
                        or int(q["nClicks"]) != r["nClicks"]):
                    raise ValueError(f"Check S19A match at {k}")
    if seen != keys.keys() or not timed.keys() <= {r["codaNUM2018"] for r in late}:
        raise ValueError("Unmatched keys")
    for group in [early, late]:
        print("EC2 rows, dates, REC", len(group), len({r["Date"] for r in group}),
              len({r["REC"] for r in group}), "nonblank / nonzero",
              {k: sum(bool(r[k]) for r in group) for k in ("Tag", "TsTo", "Whale")},
              "focal and IDN", Counter((r["Focal"], r["IDN"]) for r in group))
    print("S19A links", len(timed))


def transfer(root):
    ref, _ = cp.catalogue(root)
    units, days, clans, _ = ref
    # Use the named EC2 units from Vachon et al. Table S3.
    ec2 = {"K", "P", "X", "H", "Y"}
    groups = defaultdict(list)
    for r in workbook(root, "S28V"):
        u = r["FVUnit"]
        if (r["Year"] in (2019, 2020) and u in ("A", "J", "N", "K")
                or r["Year"] > 2012 and u in ec2):
            groups[u].append(r)
    if set(groups) != {"A", "J", "N", "K", "H", "X"}:
        raise ValueError("Check unit labels")
    scores = defaultdict(list)
    for u, group in sorted(groups.items()):
        rows = [(date(r["Year"], r["Month"], r["Day"]), [r[f"ICI{i}"] for i in (1, 2, 3)])
                for r in group if r["NumClicks"] >= 4 and min(r[f"ICI{i}"] for i in (1, 2, 3)) >= .015]
        day, gaps = map(np.asarray, zip(*rows))
        keep = ~np.isin(days, days[units == u])
        other = tuple(col[keep] for col in ref)
        clan = "EC2" if u in ec2 else "EC1"
        if (u in ("H", "X")) != keep.all() or set(clans[units == u]) - {clan}:
            raise ValueError("Check historical units and clans")
        p = cp.support(cp.similarities(gaps, other), cp.membership(other))
        err = (p if clan == "EC2" else 1-p)**2
        by_day = [err[day == d].mean(axis=0) for d in np.unique(day)]
        for d, loss in zip(np.unique(day), by_day):
            print(u, d, sum(day == d), *loss)
        sample = clan if u in units else "additional EC2"
        scores[sample].append(np.mean(by_day, axis=0))
        print(u, "used / rows, REC, dates, errors", len(rows), len(group),
              len({r["REC"] for r in group}), len(by_day), *scores[sample][-1])
    for clan, mses in scores.items():
        print(clan, "unit-balanced error at clicks 3 and 4", *np.mean(mses, axis=0))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    audit(root)
    transfer(root)
