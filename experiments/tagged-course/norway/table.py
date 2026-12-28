"""Write the minute table of S2648R (Pipeline/experiment_clean.RData, OSF g698z, CC BY 4.0, SHA-256 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9) as npz.

    python3 table.py RDATA NEW.csv.gz   headings.csv.gz, the small table: tag, minute, heading, sonar, usable
    python3 table.py RDATA out.npz   the columns that norway.py and drawn.py need
    python3 table.py RDATA fine      its mean heading against the 5 Hz record of the one whale that has both"""
import csv
import datetime
import gzip
import hashlib
import io
import struct
import sys

import numpy as np

HASH, AT, FINE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9", 177151528, 640432406
KEEP = ("Deploy", "datetime", "sfromtot", "tagstart_str", "tagon", "depth_mean", "depth_min", "depth_max", "head_mean", "pitch_mean", "Session", "UPAS", "SON", "DW_pres", "nBUZZ", "CODA", "Lat", "Lon", "Vis_lat", "Vis_lon")


def item(d, i):
    """one item of R's binary format: (value, next byte). An item with attributes gives (value, list of its attributes)"""
    flags = struct.unpack(">i", d[i:i + 4])[0]
    i, kind, attr, tag = i + 4, flags & 255, flags & 512, flags & 1024
    if kind in (254, 253, 252, 251, 242, 241):
        return None, i
    if kind == 255:
        return None, i if flags >> 8 else i + 4
    if kind == 1:
        return item(d, i)
    if kind == 9:
        n = struct.unpack(">i", d[i:i + 4])[0]
        return (None if n < 0 else d[i + 4:i + 4 + n].decode("latin1")), i + 4 + max(n, 0)
    if kind == 2:
        out = []
        while kind == 2:
            for skip in (attr, tag):
                if skip:
                    i = item(d, i)[1]
            v, i = item(d, i)
            out.append(v)
            flags = struct.unpack(">i", d[i:i + 4])[0]
            i, kind, attr, tag = i + 4, flags & 255, flags & 512, flags & 1024
        return out, i
    n, i = struct.unpack(">i", d[i:i + 4])[0], i + 4
    if kind == 14:
        v, i = np.frombuffer(d, ">f8", n, i).astype(float), i + 8 * n
    elif kind in (10, 13):
        v, i = np.frombuffer(d, ">i4", n, i).astype(float), i + 4 * n
        v[v == -2 ** 31] = np.nan
    elif kind in (16, 19):
        v = []
        for _ in range(n):
            x, i = item(d, i)
            v.append(x)
    else:
        raise ValueError(f"unknown kind {kind} at {i}")
    if attr:
        a, i = item(d, i)
        v = v, [x for x in a if isinstance(x, list)]
    return v, i


def frame(d, at, keep):
    (columns, attributes), _ = item(d, at)
    names, out = next(x for x in attributes if len(x) == len(columns)), {}
    for k in keep:
        c = columns[names.index(k)]
        c, extra = c if isinstance(c, tuple) else (c, [])
        if "factor" in sum(extra, []):
            c = [next(x for x in extra if "factor" not in x)[int(x) - 1] if np.isfinite(x) else "" for x in c]
        out[k] = np.array(["" if x is None else x for x in c]) if isinstance(c, list) else c
    return out


NO_COMPASS = ("sw16", "sw17_184a")               # no working compass sensor
CARE = ("sw05", "sw08_152a", "sw09_153a", "sw10_147a", "sw17_182")     # cannot be checked, fits poorly, or (182a, b) 5 degrees off
NO_DEPTH = "sw19_255d"                          # tools/known-faults.csv
SILENT = ("Baseline", "NSF", "NSS")             # NSF, NSS: the ship passes without sonar. All else that does not begin with Post is a source that sounds


def small(m, path):
    """one row a minute, as csv"""
    # Round first, then wrap: values just below 360 otherwise print as 360.0.
    turn = np.round(np.degrees(m["head_mean"]) % 360, 1) % 360
    with io.StringIO(newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("tag", "start_utc", "heading_deg", "pitch_deg", "least_depth_m", "sonar", "session", "usable"))
        base, test = {}, 0
        for k, tag in enumerate(m["Deploy"]):
            s = m["Session"][k]
            sonar = m["UPAS"][k] not in ("", "None") or m["SON"][k] > 0 or not (s in SILENT or s.startswith("Post"))
            test += s in ("TSF", "TSS")
            if s == "Baseline" and sonar:
                base[str(tag)] = base.get(str(tag), 0) + 1
            w.writerow((tag, str(np.datetime64(round(m["datetime"][k] * 1000), "ms"))[:-2], f"{turn[k]:.1f}", f"{np.degrees(m['pitch_mean'][k]):.1f}",
                        "" if tag == NO_DEPTH else f"{m['depth_min'][k]:.1f}", "yes" if sonar else "no", s, "no" if tag.startswith(NO_COMPASS) else "care" if tag.startswith(CARE) else "yes"))
        raw = f.getvalue().encode()
    with open(path, "wb") as f:
        f.write(gzip.compress(raw, 9, mtime=0))
    print(len(m["Deploy"]), "minutes of", len(set(m["Deploy"])), f"tags, {len(raw)} bytes unpacked, SHA-256 of the unpacked text", hashlib.sha256(raw).hexdigest())
    kind = {t: "no" if t.startswith(NO_COMPASS) else "care" if t.startswith(CARE) else "yes" for t in m["Deploy"]}
    for u in ("yes", "care", "no"):
        print(f"usable {u}:", sum(v == u for v in kind.values()), "tags,", sum(kind[t] == u for t in m["Deploy"]), "minutes")
    gaps = {str(t): [int(x) for x in np.round(np.diff(m["datetime"][m["Deploy"] == t]) / 60 - 1) if x > 0] for t in kind}
    print("minutes missing between rows:", {t: g for t, g in gaps.items() if g})
    first = {t: np.flatnonzero(m["Deploy"] == t)[0] for t in kind}
    on = lambda k: datetime.datetime.strptime(m["tagstart_str"][k] + " +0000", "%d-%b-%Y %H:%M:%S %z").timestamp() + m["tagon"][k]
    wait = [(m["datetime"][k] - on(k)) / 60 for k in first.values()]
    print(f"first row after the tag went on (tagstart_str plus tagon): {min(wait):.0f} to {max(wait):.0f} minutes, median {np.median(wait):.0f}, {len(wait)} tags")
    print("in the same source table: buzzes counted in", int((m["nBUZZ"] > 0).sum()), "minutes, CODA above zero in", int((m["CODA"] > 0).sum()), "minutes of", len(set(m["Deploy"][m["CODA"] > 0])), "tags, largest value", np.nanmax(m["CODA"]))
    print("Baseline:", int((m["Session"] == "Baseline").sum()), "minutes,", sum(base.values()), "with a mark of a sonar:", base, "| TSF and TSS:", test, "minutes")


def fine(d):
    f, m = frame(d, FINE, ("datetime", "whale", "pitch", "head")), frame(d, AT, KEEP)
    whale, = set(f["whale"])
    i = m["Deploy"] == whale
    turn = lambda x: np.degrees(np.angle(np.exp(1j * x)))
    print(whale, i.sum(), "minutes. The heading of the fine record runs from", *np.degrees([f["head"].min(), f["head"].max()]).round(2), "degrees")
    circle, plain, cross, true, pitch = [], [], [], [], []
    for t in m["datetime"][i]:
        a, b = np.searchsorted(f["datetime"], (t - 1e-6, t + 60 - 1e-6))
        h, q = f["head"][a:b], f["pitch"][a:b]
        circle.append(np.angle(np.exp(1j * h).mean()))
        plain.append(h.mean())
        cross.append((abs(np.diff(h)) > np.pi).any())
        pitch.append((np.angle(np.exp(2j * q).mean()) / 2, q.mean()))
        true.append((np.cos(q) * np.exp(1j * h)).mean())
    head, cross, true = m["head_mean"][i], np.array(cross), np.array(true)
    for name, x in (("circular", circle), ("ordinary", plain)):
        e = abs(turn(np.array(x) - head))
        print(f"head_mean against the {name} mean of the minute that begins at datetime: largest difference {e.max():.1f} degrees, "
              f"{e[cross].max():.1f} in the {cross.sum()} minutes that cross 180 degrees")
    e = np.degrees(abs(np.array(pitch) - m["pitch_mean"][i][:, None])).max(0)
    print(f"pitch_mean against half the circular mean of the doubled pitch: largest difference {e[0]:.1f} degrees, against the ordinary mean {e[1]:.1f}")
    ours, deep = np.cos(m["pitch_mean"][i]) * np.exp(1j * head), m["depth_min"][i] > 100
    print(f"our vector of a minute against that of the 5 Hz record, {deep.sum()} minutes below 100 m: "
          f"{(true * ours.conj()).real[deep].sum() / (abs(true) * abs(ours))[deep].sum():+.3f}")


if __name__ == "__main__":
    raw = open(sys.argv[1], "rb").read()
    assert hashlib.sha256(raw).hexdigest() == HASH, "another version of the file"
    d = gzip.decompress(raw)
    if sys.argv[2] == "fine":
        fine(d)
    elif sys.argv[2].endswith(".csv.gz"):
        small(frame(d, AT, KEEP), sys.argv[2])
    else:
        out = frame(d, AT, KEEP)
        np.savez(sys.argv[2], **out)
        print(len(out["Deploy"]), "minutes of", len(set(out["Deploy"])), "tags")
