"""T01 #378. Read Fig. 2 b–d in Oliveira et al. (2013) on the S23 clock."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
import pymupdf

PAPER = "2bc4c8d9592f68213277fa16a3365528c160f3ddac654ffec554d24b6989f2e1"
TABLE = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
# Left, right, duration (h), 0 and 2000 m ticks. Letters are tag suffixes.
AXES = {"a": (1161, 2089, 20, 57, 513), "b": (86, 1014, 14, 663, 1090),
        "c": (1161, 2089, 14, 634, 1090)}


def read(folder):
    pdf = folder / "slow.pdf"
    table = folder / "spermwhale_sonar_state_series.csv"
    for p, sha in [(pdf, PAPER), (table, TABLE)]:
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Check release of {p.name}")
    with pymupdf.open(pdf) as doc:
        obj, = doc[3].get_images()
        pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(doc, obj[0]))
        rgb = np.frombuffer(pix.samples, np.uint8).reshape((1766, 2105, 3)).astype(int)
    by_tag = {}
    with table.open(newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["tagid"]
            minute = round(float(r["sfromtot"])/60)
            assert abs(float(r["sfromtot"])-60*minute) < .001
            if tag.startswith("sw05_199"):
                tag = tag[-1]
            rows = by_tag.setdefault(tag, {})
            assert minute not in rows
            rows[minute] = (float(r["depth"]), r["experiment"])
    return rgb, by_tag


def locate(rgb, by_tag):
    onset = {}
    red = (rgb[:, :, 0]-rgb[:, :, 1:].max(axis=2)) > 60
    ink = rgb.min(axis=2) < 185
    for tag, (left, right, hours, top, bottom) in AXES.items():
        step = 3600*hours/(right-left)
        col = np.where(red[top-5:top+round(.2*(bottom-top)), left:right].any(0))[0]
        heads = col[np.r_[True, np.diff(col)*step > 300]]
        onset[tag] = [(int(x+left), x*step, step) for x in heads]
        print("tag, first red columns, seconds per pixel", tag, heads+left, step)
        # Exclude bottom axis and ticks. Upper frame lies above zero depth.
        offsets = (-1800, 0, 1800)
        err = []
        for m, (depth, _) in by_tag[tag].items():
            xx = [left+round((m*60+offset)/step) for offset in offsets]
            if min(xx) < left+12 or max(xx) > right-12:
                continue
            row = []
            for x in xx:
                y = np.where(ink[top-1:bottom-11, x-1:x+2].any(1))[0]-1
                metres = y*2000/(bottom-top)
                if x > right-.2*(right-left):
                    metres = metres[metres < 1550]
                row.append(np.min(abs(metres-depth), initial=2000))
            err.append(row)
        means, med = np.mean(err, axis=0), np.median(err, axis=0)
        print("clock", tag, len(err), "mean", means.round(3), "median", med.round(3))
        if not (med[1] < 30 and means[1] < min(means[0], means[2])):
            raise ValueError(f"Review elapsed time for {tag}")
    return onset


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    locate(*read(ap.parse_args().folder))
