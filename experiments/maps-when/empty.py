"""Zeros that stand for "no data" in the tables of Cohen and others 2023 (10.6076/D1WS32), pieces of five minutes at eleven recorders. empty.csv lists them with the evidence, theories/current/maps-when.md tells how they were found

    python3 empty.py SpermWhale_5minBin.csv ...       what each of your files has there
    t = empty.mend(pandas.read_csv("SpermWhale_5minBin.csv"))       in a program: the same table with NaN there

Needs pandas"""

import pathlib
import sys

import pandas as pd

LIST = pd.read_csv(pathlib.Path(__file__).resolve().parent / "empty.csv", parse_dates=["first", "last"])


def cells(table):
    """For each line of the list: the line, its rows of the table and its columns"""
    t = pd.to_datetime(table.iloc[:, 0], format="%d-%b-%Y %H:%M:%S")
    for x in LIST.itertuples():
        yield x, t.between(x.first, x.last), list(table.columns[1:]) if x.column == "all" else [x.column]


def mend(table):
    """All that the list names becomes NaN. Where a place recorded in part, its clicks go too, or its share of time with clicks would be too high"""
    table = table.copy()
    for x, rows, columns in cells(table):
        if x.kind != "recorded in part" and (table.loc[rows, columns] > 0).any(axis=None):
            raise ValueError(f"clicks at {x.place} from {x.first} to {x.last}: this table is not the one that the list was made for")
        table[columns] = table[columns].astype(float).mask(rows)
    return table


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit(__doc__)
    for path in sys.argv[1:]:
        table = pd.read_csv(path)
        print(path)
        for x, rows, columns in cells(table):
            v = table.loc[rows, columns]
            print(f"   {x.place:<21} {x.first:%Y-%m-%d %H:%M} to {x.last:%Y-%m-%d %H:%M}, {x.kind}: {(v == 0).sum().sum():,} zeros, {(v > 0).sum().sum()} with clicks, {v.isna().sum().sum()} NaN")
