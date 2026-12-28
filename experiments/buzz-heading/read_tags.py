"""Read selected measurements, never load or evaluate the R workspace."""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
import hashlib
import struct

import numpy as np
import pymupdf

ARCHIVE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
PLOTS = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
MAIN = ("182a 182b", "186a 186b", "199a 199b 199c", "244a 245a", "255b 255c", "259a 259b")
CLOSE = ("241a 241b",)
MIN = 60_000
LEFT = int(datetime(2019, 8, 29, 11, tzinfo=timezone.utc).timestamp() * 1000)
SPAN = 270 * MIN


@dataclass
class Track:
    end: np.ndarray  # end of 60-second row, Unix ms
    h: np.ndarray    # heading, radians
    p: np.ndarray    # pitch, radians
    z: np.ndarray    # mean depth, metres
    audited: np.ndarray
    baseline: np.ndarray
    sonar: np.ndarray
    buzz: np.ndarray  # columns: start ms, end ms, one-based event row

    def shifted(self, ms):
        return replace(self, end=self.end + ms, buzz=self.buzz + [ms, ms, 0])


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong version of {path.name}")
    return path


def vector(f, offset, n):
    """Fixed XDR header positions in S2648R v1, following T-2648 and T-3375."""
    f.seek(offset)
    kind, length = struct.unpack(">II", f.read(8))
    kind &= 255
    if length != n or kind not in (10, 13, 14, 16):
        raise ValueError(f"Unexpected XDR vector at {offset}")
    if kind != 16:
        dtype = np.dtype(">f8" if kind == 14 else ">i4")
        return np.frombuffer(f.read(n * dtype.itemsize), dtype).astype(dtype.type)
    values = []
    for _ in range(n):
        flag, size = struct.unpack(">Ii", f.read(8))
        if flag & 255 != 9 or not -1 <= size < 65536:
            raise ValueError("Invalid XDR string")
        values.append(f.read(max(0, size)).decode("ascii"))
    return np.array(values)


def ms(seconds):
    if not np.isfinite(seconds).all():
        raise ValueError("Nonfinite time")
    return np.rint(1000 * seconds).astype(np.int64)


def archive(path):
    with gzip.open(checked(path, ARCHIVE)) as f:
        # mtab_all
        time, deploy, elapsed, z, p, h, audit, son, session, upas, aud_deploy = (
            vector(f, off, 37301) for off in (
                177151536, 177450028, 178084153, 178382569, 180769897, 181963561,
                185290117, 187975861, 188572693, 189185946, 222191607))
        # Event frame, with the factor levels of ind between ind and sfromtot.
        ind = vector(f, 527381907, 53567)
        names = vector(f, 527596191, 44)
        seconds, gmt, duration, label, focal = (
            vector(f, off, 53567) for off in (
                527596981, 528025525, 528454145, 528882689, 532313703))
    if len(set(names)) != 44 or ind.min() < 1 or ind.max() > 44:
        raise ValueError("Unexpected deployment codes")
    event_tag = names[ind - 1]
    sonar = (son > 0) | ~np.isin(upas, ["", "None"])
    native, alternate = {}, {}
    for key in " ".join(MAIN + CLOSE).split():
        year = "05" if key.startswith("199") else "17" if key[0] == "1" else "19"
        tag = f"sw{year}_{key}"
        m = deploy == tag
        r = np.flatnonzero((event_tag == tag) & (label == "BUZZ") & (focal == 1))
        if not len(r) or not np.all(duration[r] > 0):
            raise ValueError(tag)
        marks = np.column_stack((ms(gmt[r]), ms(gmt[r] + duration[r]), r + 1))
        if key == "241b":
            drawn_marks = marks
            continue
        t = ms(time[m]) + MIN
        origin = time[m] - elapsed[m]
        if (not len(t) or np.any(np.diff(t) != MIN) or np.ptp(origin) >= .001
                or np.any(aud_deploy[m] != tag)):
            raise ValueError(f"Check minute grid and audit key for {tag}")
        native[key] = Track(t, h[m], p[m], z[m], audit[m] == 1,
                            session[m] == "Baseline", sonar[m], marks)
        other = origin[0] + seconds[r]
        if key.startswith("199"):
            print("last BUZZ end h", key,
                  round(float(max(seconds[r] + duration[r]) / 3600), 5))
            if key == "199c":
                print("event 3301 elapsed s", seconds[3300])
        alternate[key] = replace(native[key], buzz=np.column_stack(
            (ms(other), ms(other + duration[r]), r + 1)))
        print("input", key, len(t), len(r), "max_clock_gap_s",
              round(float(np.max(abs(other - gmt[r]))), 6))
    print("input 241b chart only, marks", len(drawn_marks))
    return native, alternate, drawn_marks


def traces(page, a):
    """Vector panels from S300F. Return seconds from 11 UTC and calibrated values."""
    paths = [g for g in page.get_drawings() if g["type"] == "s" and len(g["items"]) > 1]

    def read(low, high, colors, zero, scale):
        xy = set()
        for g in paths:
            if g["rect"].y0 < low - .5 or g["rect"].y1 > high + .5:
                continue
            if any(max(abs(x - y) for x, y in zip(g["color"], c)) <= .02 for c in colors):
                xy.update((q.x, q.y) for line in g["items"] if line[0] == "l"
                          for q in line[1:3])
        x, y = np.array(sorted(xy)).T
        return (x - 69.171) * 16200 / (744.485 - 69.171), (y - zero) * scale

    black = (0, 0, 0)
    return (
        read(224, 295.25, [(.6,) * 3], (239.833 + 279.417) / 2,
             np.deg2rad(200) / (239.833 - 279.417)),
        read(307.25, 379.25, [black], 343.25, -np.pi / 72),
        read(391.25, 546.5, [black, (1, 0, 1)], 391.411 if a else 391.250,
             1000 / (534.203 - 391.411) if a else 1200 / (544.752 - 391.250)))


def minutes(lines, grid, shift=0):
    def measure(x, y, start, multiplier):
        i, j = np.searchsorted(x, [start, start + 60])
        if len(np.unique(x[i:j])) < 3:
            return np.nan
        gap = abs(x[i:j, None] - (start + np.arange(60) + .5))
        if gap.min(axis=0).max() > 6.1:
            return np.nan
        sample = y[i:j][gap.argmin(axis=0)]  # sorted (x,y) resolves ties
        if multiplier:
            return np.angle(np.exp(1j * multiplier * sample).mean()) / multiplier
        return sample.mean()

    starts = (grid - MIN - LEFT) / 1000
    return np.array([[measure(x + shift, y, s, factor) for s in starts]
                     for (x, y), factor in zip(lines, (1, 2, 0))])


def wrap(angle):
    return (angle + np.pi) % (2 * np.pi) - np.pi


def onset_check(page, marks):
    """After the score. Compare the blue symbols from T-2964 with the event clock."""
    centers = []
    for path in page.get_drawings():
        color, r = path["fill"], path["rect"]
        if path["type"] != "f" or not color or color[2] <= .9 or max(color[:2]) >= .1:
            continue
        if 4 < r.width < 14 and 4 < r.height < 14 and 390.25 <= (r.y0+r.y1)/2 <= 547.5:
            centers.append(SPAN * ((r.x0+r.x1)/2 - 69.171) / (744.485 - 69.171))
    times = np.sort([x for x in centers if 0 <= x < SPAN])
    start = marks[:, 0] - LEFT
    expected = np.sort(start[(start >= 0) & (start < SPAN)])
    print("onsets page", page.number + 1, len(times), len(expected), "max_gap_ms",
          round(float(max(abs(times - expected))), 4) if len(times) == len(expected) else "unmatched")


def close_pair(path, native, marks):
    a = native["241a"]
    window = (a.end - MIN >= LEFT) & (a.end <= LEFT + SPAN)
    a = Track(*(v[window] for v in (a.end, a.h, a.p, a.z, a.audited, a.baseline, a.sonar)),
              a.buzz)
    with pymupdf.open(checked(path, PLOTS)) as pdf:
        drawn = minutes(traces(pdf[183], True), a.end)
        lines = traces(pdf[196], False)
        onset_check(pdf[183], a.buzz)
        onset_check(pdf[196], marks)
    native_a = np.array([a.h, a.p, a.z])
    ok = np.isfinite(drawn).all(axis=0) & np.isfinite(native_a).all(axis=0)
    dh, dp, dz = (drawn - native_a)[:, ok]
    h50, h90 = np.quantile(abs(np.rad2deg(wrap(dh))), [.5, .9])
    p50, z50 = np.median(abs(np.rad2deg(dp))), np.median(abs(dz))
    passed = ok.sum() >= 100 and h50 <= 5 and h90 <= 20 and p50 <= 5 and z50 <= 5
    print("plot 241a", len(a.end), "matches", ok.sum(), "h50 h90 p50 z50",
          *np.round([h50, h90, p50, z50], 6), "pass", bool(passed))
    print("missing h p z 241a", *np.isnan(drawn).sum(axis=1))
    pairs = {}
    for shift in (0, -3, 3):
        data = minutes(lines, a.end, shift)
        print("missing h p z 241b", shift, *np.isnan(data).sum(axis=1))
        b = replace(a, h=data[0], p=data[1], z=data[2],
                    audited=np.ones(len(a.end), bool), buzz=marks)
        pairs[shift] = {"241a": a, "241b": b}
    pairs["both"] = dict(pairs[0], **{"241a": replace(a, h=drawn[0])})
    return pairs, bool(passed)
