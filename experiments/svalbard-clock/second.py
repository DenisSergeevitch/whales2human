"""Second scorer, written from plan.md alone.

usage: python3 -I second.py table.xlsx [more.xlsx ...]

Sun: low-precision formula of the Astronomical Almanac (ecliptic longitude ->
right ascension; hour angle from sidereal time), checked against Spencer's
1971 Fourier series. Neither is the NOAA calculator.
"""
import re
import sys
import zipfile
import datetime as dt
import xml.etree.ElementTree as ET

import numpy as np
from scipy import stats

SITE = "Eastern_Fram_Strait"
SPLIT_HOUR = (dt.date(2018, 1, 1) - dt.date(1899, 12, 30)).days * 24
RECORDERS = {1: (79.0002, 5.6687), 2: (79.1665, 6.3327)}   # latitude, longitude
SEASONS = {"DN": "day and night", "PN": "polar night", "MS": "midnight sun"}
JD0 = 2415018.5                      # Julian date of 30 Dec 1899, 00:00 UT
EPOCH = dt.date(1899, 12, 30)


# ---------------------------------------------------------------- reading
def read_xlsx(path):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(ns + "si"):
                shared.append("".join(t.text or "" for t in si.iter(ns + "t")))
        sheets = sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
        rows = []
        with z.open(sheets[0]) as f:
            for _, el in ET.iterparse(f):
                if el.tag != ns + "row":
                    continue
                row = {}
                for c in el.findall(ns + "c"):
                    col = re.match(r"[A-Z]+", c.get("r")).group()
                    kind = c.get("t", "n")
                    v = c.find(ns + "v")
                    if kind == "s" and v is not None:
                        val = shared[int(v.text)]
                    elif kind == "inlineStr":
                        val = "".join(t.text or "" for t in c.iter(ns + "t"))
                    else:
                        val = None if v is None else v.text
                    row[col] = val
                rows.append(row)
                el.clear()
    head = {name: col for col, name in rows[0].items() if name}
    return [{k: r.get(col) for k, col in head.items()} for r in rows[1:]], len(sheets)


def number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def site_hours(rows, site):
    """hour number -> heard; blanks out first, then doubles."""
    seen, info = {}, dict(rows=0, blank=0, no_time=0, max_off=0.0, doubles=0, clash=0, values=set(), texts=set())
    for r in rows:
        if (r["location"] or "").strip().replace(" ", "_") != site:
            continue
        info["rows"] += 1
        t, w = number(r["dttime"]), number(r["sperm_whale"])
        if t is None:
            info["no_time"] += 1
            continue
        if w is None:
            info["blank"] += 1
            info["texts"].add(r["sperm_whale"])
            continue
        h = int(np.floor(t * 24 + 0.5))
        info["max_off"] = max(info["max_off"], abs(t * 24 - h))
        info["values"].add(w)
        seen.setdefault(h, []).append(w > 0)
    out = {}
    for h, v in seen.items():
        if len(v) > 1:
            info["doubles"] += 1
        if len(set(v)) == 1:
            out[h] = v[0]
        else:
            info["clash"] += 1
    hours = np.array(sorted(out))
    return hours, np.array([out[h] for h in hours], bool), info


# ---------------------------------------------------------------- the sun
def sun_almanac(days):
    """declination (deg) and equation of time (minutes) at UT days since 30 Dec 1899."""
    n = np.asarray(days, float) + JD0 - 2451545.0
    L = 280.460 + 0.9856474 * n
    g = np.radians(357.528 + 0.9856003 * n)
    lam = np.radians(L + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g))
    eps = np.radians(23.439 - 0.0000004 * n)
    ra = np.degrees(np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam)))
    dec = np.degrees(np.arcsin(np.sin(eps) * np.sin(lam)))
    eot = 4 * ((L - ra + 180) % 360 - 180)
    return dec, eot


def sun_spencer(days):
    days = np.asarray(days, float)
    d = np.floor(days).astype(int)
    doy = np.array([(EPOCH + dt.timedelta(days=int(x))).timetuple().tm_yday for x in d.ravel()]).reshape(d.shape)
    x = 2 * np.pi * (doy - 1 + (days - d) - 0.5) / 365
    dec = (0.006918 - 0.399912 * np.cos(x) + 0.070257 * np.sin(x) - 0.006758 * np.cos(2 * x)
           + 0.000907 * np.sin(2 * x) - 0.002697 * np.cos(3 * x) + 0.00148 * np.sin(3 * x))
    eot = 229.18 * (0.000075 + 0.001868 * np.cos(x) - 0.032077 * np.sin(x)
                    - 0.014615 * np.cos(2 * x) - 0.040849 * np.sin(2 * x))
    return np.degrees(dec), eot


def altitude(days, lat, lon):
    """height of the sun's centre, no refraction, from sidereal time."""
    n = np.asarray(days, float) + JD0 - 2451545.0
    dec, eot = sun_almanac(days)
    L = 280.460 + 0.9856474 * n
    ra = L - eot / 4
    gmst = 280.46062 + 360.98564737 * n
    ha = np.radians(gmst + lon - ra)
    la, de = np.radians(lat), np.radians(dec)
    return np.degrees(np.arcsin(np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(ha)))


def solar_clock(days, lon, sun):
    """solar time as days since 30 Dec 1899: whole part = solar date."""
    return days + lon / 360 + sun(days)[1] / 1440


def day_season(date, lat, lon, sun, edge):
    noon = np.asarray(date, float) + 0.5 - lon / 360
    noon = noon - sun(noon)[1] / 1440
    dec = sun(noon)[0]
    top = 90 - np.abs(lat - dec)
    low = np.abs(lat + dec) - 90
    return np.where(top <= edge, "PN", np.where(low >= edge, "MS", "DN")), top, low


def prepare(hours, heard, shift=0, edge=0.0, sun=sun_almanac, block=4):
    """one record per recorded hour of the deciding site."""
    rec = np.where(hours < SPLIT_HOUR, 1, 2)
    utc = (hours - shift) / 24.0
    out = dict(rec=rec, heard=heard, utc=utc)
    n = len(hours)
    sol, sea, blk, top, alt = np.zeros(n), np.empty(n, "U2"), np.zeros(n, int), np.zeros(n), np.zeros(n)
    table, next_block = [], 0
    for r, (lat, lon) in RECORDERS.items():
        m = rec == r
        if not m.any():
            continue
        s = solar_clock(utc[m] + 5 / 1440, lon, sun)
        d = np.floor(s).astype(int)
        days = np.arange(d.min(), d.max() + 1)      # every calendar day, also unrecorded ones
        lab, tp, lw = day_season(days, lat, lon, sun, edge)
        ids = np.zeros(len(days), int)
        start = 0
        for i in range(len(days) + 1):
            if i == len(days) or lab[i] != lab[start]:
                ids[start:i] = next_block + np.arange(i - start) // block
                next_block = ids[i - 1] + 1
                table.append((r, lab[start], days[start], days[i - 1], i - start,
                              len(np.intersect1d(days[start:i], d))))
                start = i
        k = d - days[0]
        sol[m], sea[m], blk[m], top[m] = s, lab[k], ids[k], tp[k]
        alt[m] = altitude(utc[m], lat, lon)          # start of the hour
    day = np.floor(sol).astype(int)
    hod = (sol - day) * 24
    out.update(day=day, hod=hod, season=sea, block=blk, top=top, alt=alt,
               noon=(hod >= 6) & (hod < 18), runs=table)
    return out


# ---------------------------------------------------------------- the score
def score(p, pick, side=None, drop=None):
    side = p["noon"] if side is None else side
    pick = pick if drop is None else pick & (p["block"] != drop)
    day, blk, heard, up = p["rec"][pick] * 10**6 + p["day"][pick], p["block"][pick], p["heard"][pick], side[pick]
    res = dict(rec=len(day), heard=int(heard.sum()), days=len(np.unique(day)),
               up=(int((heard & up).sum()), int(up.sum())), down=(int((heard & ~up).sum()), int((~up).sum())))
    u, inv = np.unique(day, return_inverse=True)
    cnt = lambda m: np.bincount(inv, m, minlength=len(u))
    a, b, c, d = cnt(heard & up), cnt(~heard & up), cnt(heard & ~up), cnt(~heard & ~up)
    n = a + b + c + d
    blk_of_day = np.zeros(len(u), int)
    blk_of_day[inv] = blk
    A, B = a * d / n, b * c / n
    res["wdays"] = int(((A + B) > 0).sum())
    ub, ib = np.unique(blk_of_day, return_inverse=True)
    A, B = np.bincount(ib, A, minlength=len(ub)), np.bincount(ib, B, minlength=len(ub))
    keep = A + B > 0
    A, B, ub = A[keep], B[keep], ub[keep]
    K = len(A)
    res.update(K=K, blocks=ub, SA=A.sum(), SB=B.sum())
    res["abstain"] = K < 8 or A.sum() == 0 or B.sum() == 0
    res["OR"] = res["lo"] = res["hi"] = res["df"] = res["se"] = np.nan
    if K and A.sum() > 0 and B.sum() > 0:
        res["OR"] = A.sum() / B.sum()
        w = A + B
        res["df"] = w.sum() ** 2 / (w ** 2).sum() - 1
        if K > 1 and res["df"] > 0:
            x = A / A.sum() - B / B.sum()
            res["se"] = np.sqrt((x ** 2).sum() * K / (K - 1))
            half = stats.t.ppf(0.975, res["df"]) * res["se"]
            res["lo"], res["hi"] = res["OR"] * np.exp(-half), res["OR"] * np.exp(half)
    return res


def ratio(x, y):
    out = dict(OR=x["OR"] / y["OR"], df=min(x["df"], y["df"]), se=np.hypot(x["se"], y["se"]),
               abstain=x["abstain"] or y["abstain"])
    half = stats.t.ppf(0.975, out["df"]) * out["se"]
    out["lo"], out["hi"] = out["OR"] * np.exp(-half), out["OR"] * np.exp(half)
    return out


def reading(t1, t2):
    if t1["abstain"]:
        return "Test 1: ABSTAIN. Test 2 not read."
    if t1["lo"] > 1:
        s = "Test 1: HELD. Heard more around noon while day and night alternate. "
        if t2["abstain"]:
            return s + "Test 2: ABSTAIN; whether it is smaller stays open."
        if t2["lo"] > 1:
            return s + "Test 2: the difference is SMALLER IN THE POLAR NIGHT."
        return s + "Test 2: whether it is smaller STAYS OPEN."
    if t1["hi"] < 1:
        return "Test 1: REVERSED. Test 2 not read."
    return "Test 1: NOT CONFIRMED. Twofold odds are %sexcluded. Test 2 not read." % ("" if t1["hi"] < 2 else "NOT ")


# ---------------------------------------------------------------- printing
HEAD = "%-34s %6s %5s %4s %5s %4s %11s %11s %8s %8s %8s %8s" % (
    "", "hours", "heard", "days", "wdays", "wblk", "noon", "midnight", "OR", "low", "high", "df")


def line(name, r):
    return "%-34s %6d %5d %4d %5d %4d %11s %11s %8.4f %8.4f %8.4f %8.4f%s" % (
        name, r["rec"], r["heard"], r["days"], r["wdays"], r["K"], "%d/%d" % r["up"], "%d/%d" % r["down"],
        r["OR"], r["lo"], r["hi"], r["df"], "  ABSTAIN" if r["abstain"] else "")


def rline(name, r):
    return "%-34s %66s %8.4f %8.4f %8.4f %8.4f%s" % (name, "", r["OR"], r["lo"], r["hi"], r["df"],
                                                    "  ABSTAIN" if r["abstain"] else "")


def both(p, extra=True, tag=""):
    t1, t0 = (score(p, (p["season"] == s) & extra) for s in ("DN", "PN"))
    t2 = ratio(t1, t0)
    print(line(tag + "day and night", t1)); print(line(tag + "polar night", t0)); print(rline(tag + "season ratio", t2))
    return t1, t0, t2


def date(d):
    return (EPOCH + dt.timedelta(days=int(d))).isoformat()


def main(path):
    print("=" * 150 + "\n" + path.split("/")[-1])
    rows, sheets = read_xlsx(path)
    hours, heard, info = site_hours(rows, SITE)
    print("rows of %s: %d; blank whale cell %d %s; no time %d; hours listed twice %d (dropped, rows disagree: %d); "
          "largest distance from a whole hour %.6f h; whale values %s; sheets in file %d"
          % (SITE, info["rows"], info["blank"], sorted(map(str, info["texts"])), info["no_time"], info["doubles"], info["clash"], info["max_off"],
             sorted(info["values"])[:8], sheets))
    p = prepare(hours, heard)
    for r in RECORDERS:
        h = hours[p["rec"] == r]
        gaps = np.diff(h)
        print("recorder-year %d: %s %02d:00 to %s %02d:00 UT, %d hours recorded and kept, %d breaks, longest %d h" % (
            r, date(h[0] // 24), h[0] % 24, date(h[-1] // 24), h[-1] % 24, len(h), (gaps > 1).sum(), gaps.max() - 1))
    print("\nseason runs (recorder-year, season, first, last, solar days, of which with a recorded hour)")
    for r, s, a, b, n, k in p["runs"]:
        print("  %d  %-14s %s  %s  %4d  %4d" % (r, SEASONS[s], date(a), date(b), n, k))

    print("\nMAIN\n" + HEAD)
    t1, t0, t2 = both(p)
    print("READING: " + reading(t1, t2))

    print("\nEACH RECORDER-YEAR ALONE\n" + HEAD)
    for r in RECORDERS:
        x1, _, x2 = both(p, p["rec"] == r, "year %d, " % r)
        print("  -> " + reading(x1, x2))

    print("\nPAPER'S CLASSES (sun's centre at the start of the hour), heard/recorded")
    up, dark = p["alt"] > 0, p["alt"] < -24
    for s in ("DN", "PN", "MS"):
        m = p["season"] == s
        print("  %-14s " % SEASONS[s] + "; ".join("%s %d/%d" % (nm, (heard & m & k).sum(), (m & k).sum()) for nm, k in
              (("above 0", up), ("0 to -24", ~up & ~dark), ("below -24", dark)))
              + "; lowest sun %.2f" % p["alt"][m].min())
    print("SUN UP AGAINST SUN DOWN WITHIN A SOLAR DATE (noon = up, midnight = down)\n" + HEAD)
    print(line("day and night, sun up/down", score(p, p["season"] == "DN", up)))

    print("\nVARIANTS\n" + HEAD)
    for nm, kw in (("blocks of 1 day, ", dict(block=1)), ("blocks of 7 days, ", dict(block=7)),
                   ("clock 1 h ahead, ", dict(shift=1)), ("clock 2 h ahead, ", dict(shift=2)),
                   ("sunrise -0.833, ", dict(edge=-0.833))):
        both(prepare(hours, heard, **kw), tag=nm)
    for nm, m in (("polar night, noon sun > -6", p["top"] > -6), ("polar night, -6 to -12", (p["top"] <= -6) & (p["top"] > -12)),
                  ("polar night, -12 and below", p["top"] <= -12)):
        print(line(nm, score(p, (p["season"] == "PN") & m)))
    print(line("midnight sun", score(p, p["season"] == "MS")))
    loo = [score(p, p["season"] == "DN", drop=b) for b in t1["blocks"]]
    if loo:
        print("test 1 without each block in turn: odds ratio %.4f to %.4f; low end %.4f to %.4f; high end %.4f to %.4f" % (
            *(f(x[k] for x in loo) for k in ("OR", "lo", "hi") for f in (min, max)),))

    q = prepare(hours, heard, sun=sun_spencer)
    dist = np.minimum(np.abs(p["hod"] - 6), np.abs(p["hod"] - 18)) * 60
    print("\nSUN CHECK, second formula (Spencer): hours in another half %d, on another solar date %d, in another season %d" % (
        (p["noon"] != q["noon"]).sum(), (p["day"] != q["day"]).sum(), (p["season"] != q["season"]).sum()))
    print("  nearest hour to 6 or 18 solar time: " + ", ".join(
        "%s %.1f min" % (SEASONS[s], dist[p["season"] == s].min()) for s in ("DN", "PN", "MS")))
    print("  sun at the season borders (noon height, or midnight height for midnight sun), last day before / first day after:")
    for k in range(1, len(p["runs"])):
        r0, s0, _, d0, _, _ = p["runs"][k - 1]
        r1, s1, d1, _, _, _ = p["runs"][k]
        if r0 != r1:
            continue
        lat, lon = RECORDERS[r0]
        out = []
        for f in (sun_almanac, sun_spencer):
            _, tp, lw = day_season(np.array([d0, d1]), lat, lon, f, 0.0)
            out.append("%+.3f / %+.3f" % tuple(tp if "PN" in (s0, s1) else lw))
        print("    %s -> %s, %s | %s: almanac %s, Spencer %s" % (SEASONS[s0], SEASONS[s1], date(d0), date(d1), *out))


if __name__ == "__main__":
    np.seterr(invalid="ignore", divide="ignore")
    for f in sys.argv[1:]:
        main(f)
