"""In which files of OOI's broadband hydrophones do packet headers stand among the samples?

python3 survey.py days OUT.csv      the first megabyte of a file every two hours from 24 January to 12 February 2022, for each of the six hydrophones
python3 survey.py edges OUT.csv     the whole files around the first and the last one with headers
python3 survey.py weeks OUT.csv     the first megabyte of one file of each week from September 2015 to December 2026, a random one

From https://rawdata.oceanobservatories.org. OUT is a file outside the repository. Run it again after a break, what is there stays. sha256 is that of the bytes that were read
"""

import concurrent.futures as cf
import csv
import hashlib
import io
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

import numpy as np

import mend

HERE = pathlib.Path(__file__).resolve().parent
ROOT = "https://rawdata.oceanobservatories.org/files/"
PLACES = {
    "HYDBBA102": ("RS01SLBS/LJ01A/", "HYVM1"),
    "HYDBBA103": ("RS01SBPS/PC01A/", "HYVM2"),
    "HYDBBA105": ("CE04OSBP/LJ01C/", "HYEA1"),
    "HYDBBA106": ("CE02SHBP/LJ01D/", "HYEA2"),
    "HYDBBA302": ("RS03AXBS/LJ03A/", "AXVM1"),
    "HYDBBA303": ("RS03AXPS/PC03A/", "AXVM2"),
}
CLOSED = {"HYDBBA105": (("2024-01-08", "2024-03-24"), ("2025-01-01", "2099-12-31"))}  # ../oregon-pair (T-1778) keeps them for a later test, nobody opens them here
PIECE = 1 << 20  # bytes, whole records of the MiniSEED files, 4 to 15 seconds
FAR = 500_000  # counts from the median


def get(url, piece=False):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes=0-{PIECE - 1}"} if piece else {}), timeout=120) as f:
                data = f.read()
                if len(data) == int(f.headers["Content-Length"] or len(data)) and (not piece or (f.status == 206 and f.headers["Content-Range"].startswith("bytes 0-"))):
                    return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except OSError:
            pass
        time.sleep(2**k)
    raise SystemExit(f"{url} does not come")


def listed(name, day, least=5.0):
    """The files of a day of so many MB or more: time and name"""
    place, station = PLACES[name]
    page, out = get(f"{ROOT}{place}{name}/{day.replace('-', '/')}/"), {}
    for file, size, unit in re.findall(r'href="(?:\./)?([^"/]+\.mseed)".*?(\d+(?:\.\d+)?)([KM])', (page or b"").decode("utf8", "replace")):
        file = file.replace("%3A", ":")
        at = re.search(r"T(\d\d:\d\d:\d\d)", file)
        if at and station in file and "-T1-" not in file and float(size) / (1000 if unit == "K" else 1) >= least:
            out[at[1]] = file
    return out


def look(name, day, file, piece=True):
    """Samples, headers in an unbroken chain of more than a second, all samples with one of their two values, other samples far off, and the rms of the rest"""
    import obspy

    raw = get(f"{ROOT}{PLACES[name][0]}{name}/{day.replace('-', '/')}/{file}", piece)
    x = np.concatenate([q.data for q in obspy.read(io.BytesIO(raw))])
    at = mend.headers(x)
    far = np.abs(x.astype("f8") - np.median(x)) > FAR
    rest = x[~far].astype("f8")
    return dict(file=file, samples=len(x), headers=len(at), header_values=int(np.isin(x, list(mend.PACKETS)).sum()), others_far=int(far.sum() - far[at].sum()), rms=round(float(rest.std()), 1), sha256=hashlib.sha256(raw).hexdigest()), at


def closed(name, day):
    return any(a <= day <= b for a, b in CLOSED.get(name, ()))


def keep(out, todo, one, connections=4, more=()):
    """Asks for what is not there yet and writes each answer at once"""
    names = ["hydrophone", "asked", "date", "time", "file", "samples", "headers", "header_values", "others_far", "rms", *more, "sha256"]
    there, new = {(r["hydrophone"], r["asked"]) for r in csv.DictReader(open(out))} if out.exists() else set(), not out.exists()
    with open(out, "a", newline="") as f, cf.ThreadPoolExecutor(connections) as pool:
        w = csv.DictWriter(f, names)
        if new:
            w.writeheader()
        for row in pool.map(one, [t for t in todo if (t[0], t[1]) not in there]):
            w.writerow(row)
            f.flush()


def weeks(out):
    first = np.datetime64("2015-09-07")
    r, todo = np.random.default_rng(476), []
    for name in PLACES:
        for k in range(589):
            days = [str(first + np.timedelta64(int(7 * k + d), "D")) for d in r.permutation(7)]
            todo.append((name, f"week {k}", [d for d in days if d <= "2026-12-20" and not closed(name, d)], float(r.random())))

    def one(t):
        name, week, days, where = t
        for day in days:  # the first day of the week, in random order, that has files
            files = listed(name, day)
            if files:
                at = sorted(files)[int(where * len(files))]
                return dict(hydrophone=name, asked=week, date=day, time=at) | look(name, day, files[at])[0]
        return dict(hydrophone=name, asked=week)

    keep(out, todo, one)


def days(out):
    todo = [(name, f"{np.datetime64('2022-01-24') + np.timedelta64(d, 'D')} {h:02d}") for name in PLACES for d in range(20) for h in range(0, 24, 2)]
    pages = {}

    def one(t):
        name, asked = t
        day, hour = asked.split()
        if (name, day) not in pages:
            pages[name, day] = listed(name, day)
        files = pages[name, day]
        at = next((x for x in sorted(files) if int(hour) <= int(x[:2]) < int(hour) + 2), None)
        return dict(hydrophone=name, asked=asked) | (dict(date=day, time=at) | look(name, day, files[at])[0] if at else {})

    keep(out, todo, one)


def edges(out):
    todo = []
    for name in PLACES:
        for day, a, b in (("2022-01-25", "16:10:00", "24"), ("2022-01-26", "00", "24"), ("2022-01-27", "00", "20:30:00"), ("2022-02-10", "19:40:00", "20:05:00")):
            todo += [(name, f"{day} {t}", file) for t, file in sorted(listed(name, day, 0).items()) if a <= t <= b]

    def one(t):
        name, asked, file = t
        day, at = asked.split()
        row, h = look(name, day, file, piece=False)
        return dict(hydrophone=name, asked=asked, date=day, time=at, first_header_s=round(h[0] / 64000, 2) if len(h) else "", last_header_s=round(h[-1] / 64000, 2) if len(h) else "", seconds=round(row["samples"] / 64000, 2)) | row

    keep(out, todo, one, 2, ("seconds", "first_header_s", "last_header_s"))


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]).resolve()
    if HERE.parents[1] in out.parents:
        raise SystemExit("OUT is a file outside the repository")
    {"weeks": weeks, "days": days, "edges": edges}[sys.argv[1]](out)
