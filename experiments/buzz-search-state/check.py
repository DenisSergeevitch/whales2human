"""Recount from A's timestamps and compare individual forecasts using Newton fits."""
import argparse
import importlib.util
import sys
import tempfile
from pathlib import Path
from subprocess import run

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "buzz-layer"), str(ROOT / "buzz-search-state")]
import check as audit
import score as layer

spec = importlib.util.spec_from_file_location("search", Path(__file__).with_name("score.py"))
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)

KEY = ["pair", "a", "ar", "b", "br"]


def rebuild(table, pairs):
    f = pd.DataFrame(audit.recount(table, pairs),
                     columns=KEY + "lag gap largest x y strict own both".split())
    f[["ar", "br"]] = f[["ar", "br"]].astype(int)
    return f


def compare(train, test, truth, table):
    f = test.copy()
    for pair, g in f.groupby("pair"):
        source = train[train.pair != pair]
        for out, feature, outcome in [("H", "own", "y"), ("C", "both", "y"), ("q", "both", "x")]:
            f.loc[g.index, out] = audit.refit(source, g, feature, outcome)
    f["F"] = f.C + f.C * (1 - f.C) * (f.x - f.q) / (2 + f.gap / 50)
    f["Hplus"] = f.H + f.H * (1 - f.H) * (f.x - f.q) / (2 + f.gap / 50)
    f["state"] = "unmeasured"
    f["phase"] = f["changed"] = f["prior"] = np.nan
    for (a, b), rows in f.groupby(["a", "b"]):
        donor, rec = audit.series(table, a), audit.series(table, b)
        ia = dict(zip(donor.row.astype(int), donor.index))
        ib = dict(zip(rec.row.astype(int), rec.index))
        blocks = []
        last_a = last_b = None
        for row in rows.itertuples():
            j, i = ia[row.ar], ib[row.br]
            f.at[row.Index, "prior"] = rec.mark.iat[i - 1 - int(np.ceil((row.lag + 60) / 60))]
            if "RC_prop" in rec:
                prev = rec.iloc[i - 1]
                category = "other"
                if pd.isna(prev.RC_prop) or pd.isna(prev.BUZZ_prop):
                    category = "missing"
                elif prev.BUZZ_prop == 0 and 60 - 1e-6 <= prev.RC_prop <= 60 + 1e-6:
                    category = "search"
                f.at[row.Index, "state"] = category
            if not blocks or any(not (z.use & z.depth_first.ge(15).fillna(False)).all()
                                 for z in [donor.loc[last_a:j], rec.loc[last_b:i]]):
                blocks.append([])
            blocks[-1].append(row.Index)
            last_a, last_b = j, i
        for block in blocks:
            split = (len(block) + 1) // 2
            for here, other in zip(block, block[split:] + block[:split]):
                p = f.at[here, "C"]
                delta = f.at[other, "x"] - f.at[other, "q"]
                f.at[here, "phase"] = p + p * (1 - p) * delta / (2 + f.at[here, "gap"] / 50)
                f.at[here, "changed"] = int(f.at[other, "x"] != f.at[here, "x"])
    checked = f.merge(truth, on=KEY, suffixes=("", "_ref"), validate="one_to_one")
    assert len(checked) == len(f) == len(truth)
    assert (checked.state == checked.state_ref).all()
    cols = ["lag", "gap", "prior", "x", "y", "changed", "H", "C", "q", "F", "Hplus", "phase"]
    errors = [np.max(abs(checked[c].astype(float) - checked[c + "_ref"].astype(float))) for c in cols]
    assert max(errors) < 1e-6, dict(zip(cols, errors))
    print(truth.run.iat[0], len(f), "search", sum(f.state == "search"), "maximum error", max(errors))


def check(folder, ledger):
    # Share only plot extraction, input verification and the ten-dive repair.
    versions, _, old = search.sources(folder)
    obj = audit.source(folder / "Supplementary_data.Rdata", layer.PRIMARY_SHA)
    m = obj["mtab"]
    late = m.assign(use=obj["fitBool_baseline"], mark=m.BUZZ_pres, stroke=m.fluken)
    late.index = late.index.astype(int)
    early = old.assign(ind=old.Tag_ID, datetime=old.Start_UTC, use=old.Session == "Baseline",
                       mark=old.nBUZZ.clip(upper=1), stroke=old.fl_rate)
    earlier = rebuild(early, layer.TRANSFER)
    tables, pools = {}, {}
    for key, tags in versions.items():
        tab = late.copy()
        for tag in ("244a", "255b"):
            tab.loc[tags[tag].row, "mark"] = tags[tag].mark
            tab.loc[tags[tag].row, "use"] = tags[tag].base
        tables[key] = tab
        pools[key] = rebuild(tab, layer.PRIMARY)
    verified = pd.read_csv(ledger, dtype={"pair": str})
    for source, train in pools.items():
        for dest, test in {**pools, "transfer": earlier}.items():
            if dest not in (source, "transfer") and {source, dest} != {"published", "filled"}:
                continue
            truth = verified[verified.run == f"{source}/0/{dest}"]
            compare(train, test, truth, early if dest == "transfer" else tables[dest])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = args.ledger or Path(temp) / "rows.csv"
        if not args.ledger:
            run([sys.executable, "-I", str(Path(__file__).with_name("score.py")),
                 str(args.folder), "--ledger", str(path)], check=True)
        check(args.folder, path)
