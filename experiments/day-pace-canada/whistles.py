"""Do whistles confirm the clocks of stations 16 and 17? The rule is in whistles-plan.md.

  python3 whistles.py power REPORT.pdf  how much is needed, on weeks of figure 61
  python3 whistles.py seen REPORT.pdf   the same rule on figure 61, which we had read before
  python3 whistles.py count REPORT.pdf  marks and weeks in figures 55 and 60, without their hours
  python3 whistles.py read REPORT.pdf   the hours
"""

import collections
import datetime
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

BEHIND = 3.75  # hours by which the axis of the figures is behind the names, from figure 70
EAST = dict(stn13=-54.19, stn14=-53.46, stn15=-49.20, stn16=-53.27, stn17=-48.73, stn19=-47.95, stn20=-50.0)
SURE, ASKED = ("stn14", "stn15", "stn19"), ("stn13", "stn16", "stn17")
NEAR, FAR = 1.25, 5.25  # the middle of the marks: up to NEAR hours off is world time, from there to FAR hours early is local
CLEAR = 2  # hours to which the 95% range may reach towards the other answer
WEEKS, CHANCE, DRAWS = 15, 0.01, 4000
FIRM = ("world time", "local time", "neither")
DARK = 45  # ink of a mark
FIGURES = {  # page, width, lines of the months from September 2015, 24 h and 0 h of each station: from the grid alone, before any mark was read
    "dolphins, figure 60": (70, 1484, [164, 223, 283, 342, 402, 463, 519, 580, 638, 699, 757, 818, 875, 929, 986, 1040, 1097, 1153, 1204, 1261, 1315, 1372, 1426],
                            dict(stn13=(131, 174), stn14=(190, 233), stn15=(367, 410), stn16=(841, 883), stn17=(604, 647), stn19=(426, 469))),
    "pilot whales, figure 55": (66, 1430, [156, 212, 271, 327, 385, 444, 499, 557, 614, 672, 729, 787, 842, 895, 949, 1002, 1056, 1111, 1160, 1215, 1268, 1322, 1375],
                                dict(stn13=(123, 164), stn14=(180, 221), stn15=(294, 336), stn16=(694, 736), stn17=(522, 565), stn19=(351, 393)))}
ROWS = np.array([v for v in np.arange(1, 23.01, 0.5) if abs(v - 12) > 1])
FIT = np.linalg.pinv(np.c_[np.ones(len(ROWS)), np.cos(2 * np.pi * ROWS / 24), np.sin(2 * np.pi * ROWS / 24)])


def picture(report, page, width):
    """Ink of the marks. The red lines, where a recorder was put out or taken in, are no marks."""
    import pypdf

    image = next(m.image for m in pypdf.PdfReader(report).pages[page - 1].images if m.image.size[0] == width and m.image.mode == "RGBA")
    rgb = np.asarray(image.convert("RGB")).astype(float)
    return np.where(np.ptp(rgb, axis=2) > 30, 0, 255 - rgb.mean(2))


def late(day, east):
    """Hours from the axis of the figure to solar time on this day of the year."""
    b = 2 * np.pi * (day - 81) / 364
    return BEHIND + east / 15 + (9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)) / 60


def middle(z):
    """Hours from noon or midnight, whichever is nearer, to the middle of the marks."""
    return (np.angle(z) * 12 / np.pi + 6) % 12 - 6


def judge(z, seed=0):
    """z: one complex number for each week, its length the strength of the daily rhythm and its angle the hour."""
    z = z[np.abs(z) > 0]
    if len(z) < WEEKS:
        return "too few weeks", np.nan, (np.nan, np.nan), np.nan, len(z)
    r = np.random.default_rng(seed)
    turned = np.abs((z * np.exp(2j * np.pi * r.random((DRAWS, len(z))))).mean(1))
    p = (1 + (turned >= abs(z.mean())).sum()) / (1 + DRAWS)
    e = middle(z.mean())
    drawn = z[r.integers(len(z), size=(DRAWS, len(z)))].mean(1)
    lo, hi = e + np.percentile((np.angle(drawn / z.mean())) * 12 / np.pi, [2.5, 97.5])
    if p >= CHANCE:
        word = "no rhythm"
    elif abs(e) <= NEAR:
        word = "world time" if -CLEAR < lo and hi < CLEAR else "no answer"
    else:
        early = e if e < 0 else e - 12
        a, b = early - (e - lo), early + (hi - e)
        if early >= -FAR:
            word = "local time" if b < CLEAR - 2.5 and a > -FAR - NEAR else "no answer"
        else:
            word = "neither" if a > -12 + NEAR and b < -FAR + NEAR else "no answer"
    return word, e, (lo, hi), p, len(z)


def weeks_of(ink, top, bottom, months, first, station):
    """The strength and the hour of the marks of every week, turned from the axis of the figure to solar time."""
    out = {}
    row = np.round(bottom - (bottom - top) * ROWS / 24).astype(int)
    for i in range(len(months) - 1):
        year, month = first[i]
        start = datetime.date(year, month, 1)
        days = (datetime.date(year + month // 12, month % 12 + 1, 1) - start).days
        for x in range(int(months[i]) + 3, int(months[i + 1]) - 2):
            day = start + datetime.timedelta(days=(x - months[i]) / (months[i + 1] - months[i]) * days)
            _, b, c = FIT @ (ink[row, x] > DARK)
            z, n = out.get(day.toordinal() // 7, (0, 0))
            out[day.toordinal() // 7] = z + (b + 1j * c) * np.exp(2j * np.pi * late(day.timetuple().tm_yday, EAST[station]) / 24), n + (ink[row, x] > DARK).sum()
    return out


def clicks(report):
    import clock

    ink = picture(report, 71, 1484)
    return {s: weeks_of(ink, top, bottom, clock.MONTHS, clock.FIRST, s) for s, (top, bottom, _) in clock.DOLPHIN.items()}


def years(w):
    split = datetime.date(2016, 7, 21).toordinal() // 7
    yield "both years", [w[v][0] for v in w]
    yield "first year", [w[v][0] for v in w if v < split]
    yield "second year", [w[v][0] for v in w if v >= split]


def tell(name, z):
    word, e, (lo, hi), p, n = judge(np.array(z))
    print(f"  {name:24s} {word:13s} middle {e:+.1f} h from noon or midnight ({lo:+.1f} to {hi:+.1f}), chance {p:.4f}, {n} weeks")
    return word


def seen(report):
    print("Figure 61, clicks of dolphins, read before this rule was written")
    for station, w in clicks(report).items():
        for name, z in years(w):
            tell(f"{station} {name}", z)


def power(report):
    known = {s: np.array([z for z, _ in w.values() if abs(z) > 0]) for s, w in clicks(report).items()}
    known = {s: z * np.exp(-1j * np.angle(z.mean() ** 2) / 2) for s, z in known.items()}
    print("Weeks of figure 61 drawn at random, 1,000 made-up stations a line. Loose: this share of weeks gets a random hour")
    for loose in (0, 0.5, 0.75):
        for weeks in (10, 15, 20, 30, 50, 80):
            r, line = np.random.default_rng(1), []
            for name, tilt in (("world time", 0), ("local, 2.5 h", -2.5), ("local, 3.5 h", -3.5)):
                tally = collections.Counter()
                for k in range(1000):
                    z = r.choice(known[list(known)[k % len(known)]], weeks)
                    z = z * np.exp(2j * np.pi * np.where(r.random(weeks) < loose, 24 * r.random(weeks), tilt) / 24)
                    tally[judge(z)[0]] += 1
                line.append(f"true {name}: " + ", ".join(f"{w} {c / 10:.0f}%" for w, c in tally.most_common()))
            print(f"  loose {100 * loose:.0f}%, {weeks} weeks. " + "; ".join(line))
    r = np.random.default_rng(2)
    tally = collections.Counter(judge(r.choice(known[list(known)[k % len(known)]], 40) * np.exp(2j * np.pi * r.random()))[0] for k in range(3000))
    print("A clear rhythm with an hour of its own, any hour:", ", ".join(f"{k} {v / 30:.0f}%" for k, v in tally.most_common()))
    w = tally["world time"] / 3000
    print(f"  two such stations both pass as known in {100 * w ** 2:.1f}%, three in {100 * w ** 3:.1f}%")


def whistles(report, hours):
    import clock

    for species, (page, width, months, panels) in FIGURES.items():
        ink = picture(report, page, width)
        weeks = {s: weeks_of(ink, *panels[s], months, clock.FIRST, s) for s in SURE + ASKED}
        print(species)
        if not hours:
            for s, w in weeks.items():
                print(f"  {s}: {sum(n > 0 for _, n in w.values())} weeks with marks, {sum(n for _, n in w.values())} dark points")
            continue
        known = [[tell(f"{s} {name}", z) for name, z in years(weeks[s])][0] for s in SURE]
        if known.count("world time") < 2 or "local time" in known or "neither" in known:
            print("  the known clocks do not come out: stop, the other stations are not read")
            continue
        for s in ASKED:
            both, *each = [tell(f"{s} {name}", z) for name, z in years(weeks[s])]
            print(f"  {s}: {both if all(v == both for v in each if v in FIRM) else 'no answer, the years differ'}".upper())


if __name__ == "__main__":
    if sys.argv[1] == "power":
        power(sys.argv[2])
    elif sys.argv[1] == "seen":
        seen(sys.argv[2])
    else:
        whistles(sys.argv[2], sys.argv[1] == "read")
