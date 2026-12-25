"""Replace just the Norwegian b devices' position estimates in the nine-hit check."""
from argparse import ArgumentParser
from hashlib import file_digest
from itertools import combinations, product
import math
from pathlib import Path
import sys

import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overdue_travel import S, START, chord, clicks, decisions, positions

PIN = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"


def tracks(root, origin):
    regular = positions(root)
    path = root/"S148M/Manuscript_mtab_etab.Rd"
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("unexpected S148M version")
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    minutes = rdata.read_rda(path, constructor_dict=classes)["mtab"]
    out = {}
    for tag in origin:
        part = minutes[minutes.Tag_ID == "sw17_"+tag]
        available = part.dropna(subset=["sfromtot", "Lat", "Lon", "depth_first"])
        print(tag, "complete minutes", len(available), "of", len(part))
        if tag.endswith("b"):
            points = {(round(r.sfromtot*S), (r.Lat, r.Lon, r.depth_first))
                      for r in available.itertuples()}
        else:
            points = {(u, point) for u, items in regular[tag, False][1].items()
                      for point, _ in items}
        out[tag] = sorted((u+origin[tag], point) for u, point in points
                          if all(map(math.isfinite, point)))
    return out


def check(a, b, anchors, marks, end, extra):
    pad = {k: extra if k.endswith("b") else 0 for k in (a, b)}
    for k, points in anchors.items():
        if not points:
            return "missing"
        for (t, x), (s, y) in combinations(points, 2):
            if chord(x, y) > 2000+10*(abs(t-s)+2+2*pad[k]):
                return "inconsistent"

    def excess(e, left, right):
        u, x = left
        v, y = right
        motion = 10*(abs(e-u)+abs(end-v)+4+extra)
        return chord(x, y)-2000-motion-1600*(end-e+2)

    return round(min(max(excess(e, x, y) for x, y in product(anchors[a], anchors[b]))
                     for e in marks), 6)


def main(root):
    data = clicks(root)
    origin = {k: v*S for k, v in START.items()}
    paths = tracks(root, origin)
    for b in START:
        a = b[:3]+("b" if b.endswith("a") else "a")
        for key, t, p, flag, hit in decisions(data, origin, a, b):
            if not (flag and hit):
                continue
            tick = round(p*S)
            marks = [(x+origin[a]-t)/S for x in data[a]
                     if 4*tick <= 5*(x+origin[a]-t) <= 6*tick]
            end = (min(u for u in data[b] if u+origin[b] > t)+origin[b]-t)/S
            anchors = {k: [((u-t)/S, x) for u, x in paths[k] if abs(u-t) <= 300*S]
                       for k in (a, b)}
            print("row", key, "B", b, "estimates A/B", len(anchors[a]), len(anchors[b]),
                  "extra minute / exact start (m)",
                  *(check(a, b, anchors, marks, end, extra) for extra in (60, 0)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    main(parser.parse_args().data)
