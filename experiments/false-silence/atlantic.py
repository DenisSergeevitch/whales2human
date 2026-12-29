"""Has the table of the US east coast, S2760C, the slip of the Hawaiian one? It is set against the daily release of the same authors, which holds the labels.

python3 atlantic.py TABLES DAILY      the eleven *_5minBin.csv of Dryad 10.6076/D1WS32 and the 33 *_DailyTotals.mat of 10.6076/D1T59H"""

import pathlib
import sys
import h5py
import numpy as np
import pandas as pd

LABEL = {
    "Blainville": "Blainville",
    "Cuvier": "Cuvier",
    "Gervais": "AtlGervais+GomGervais",
    "Kogia": "Kogia",
    "RissoGg1": "Risso",
    "RissoGg2": "UD36",
    "ShortBeakedCommonDolphin": "UD28",
    "ShortFinnedPilotWhale": "UD26",
    "Sowerby": "Sowerby",
    "SpermWhale": "Sperm Whale",
    "True": "True",
}
START = pd.Timestamp("1970-01-01")


def daily(folder):
    """{(site, deployment): (first and last piece of five minutes, {label: pieces})}"""
    out = {}
    for p in sorted(pathlib.Path(folder).glob("*_DailyTotals.mat")):
        with h5py.File(p) as f:
            piece = lambda t: np.rint((t - 719529) * 288).astype(int)
            names = ["".join(map(chr, f[r][:].ravel())) for r in f["spNameList"][:, 0]]
            bins = [f[r] for r in f["labeledBins"][:, 0]]
            d = f["dailyTots"][0]
            out[tuple(p.stem.split("_")[:2])] = piece(d.min()), piece(d.max() + 1), {n: set(piece(b[0]).tolist()) if "MATLAB_empty" not in b.attrs else set() for n, b in zip(names, bins)}
    return out


def main(tables, folder):
    days = daily(folder)
    for kind, label in LABEL.items():
        t = pd.read_csv(pathlib.Path(tables) / f"{kind}_5minBin.csv")
        at = ((pd.to_datetime(t.Bin, format="%d-%b-%Y %H:%M:%S") - START) // pd.Timedelta("5min")).to_numpy()
        a = b = both = 0
        without = []
        for (site, number), (first, last, labels) in days.items():
            column = next(c for c in t.columns if c.split("_")[-1] == site)
            x = {i for i in at[(t[column].fillna(0) > 0).to_numpy()].tolist() if first <= i < last}
            y = {i for i in labels[label] if at[0] <= i <= at[-1]}
            a, b, both = a + len(x), b + len(y), both + len(x & y)
            if y and not x:
                without.append(f"{site} {number} ({len(y)})")
        print(
            f"{kind:25} {a:6} pieces with clicks, {both:6} of them with a label ({both / a:.1%}). Of {b:6} labels {both / b:.1%} are in the table. Labels, but nothing in the table: {', '.join(without) or 'nowhere'}"
        )


if __name__ == "__main__":
    main(*sys.argv[1:3])
