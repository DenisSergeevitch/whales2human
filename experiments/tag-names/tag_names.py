"""Which photographed whale wore a tag, and what did the camera clock read when its record began? See plan.md.

python3 -I tag_names.py PHOTOGRAPHS.xlsx DIVES.csv DEPLOYMENTS.csv S19A.csv [--score]
Without the last word: the naming rule on dive photographs, and how many surface photographs there are. --score: the check on surface photographs.
"""
import csv, hashlib, sys
from collections import Counter, defaultdict
import numpy as np
import openpyxl

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF", "NNF FCF", "NNFFCF", "F/D"}     # photograph codes of a dive (T-2511)
DAY = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29", "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31",
       "091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10", "133": "2016-05-12", "134": "2016-05-13"}
TWO = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}        # s by which a second camera read early on these days (T-2023)
FIT, HOURS = 5, (4 * 3600, 17.5 * 3600)                               # s from photograph to start of dive; hours in which a record may begin
NEW = ("sw15_061a", "sw15_061c", "sw15_090c")


def load(photographs, dives, deployments, codas):
    assert hashlib.sha256(open(photographs, "rb").read()).hexdigest() == SHA
    rows = openpyxl.load_workbook(photographs, read_only=True, data_only=True).active.iter_rows(values_only=True); h = list(next(rows)); c = [h.index(x) for x in ("DateTime", "Part", "IDN")]
    down, up = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for r in rows:
        t, part, whale = (r[k] for k in c); day = t.strftime("%Y-%m-%d"); part = str(part).upper()
        if day in DAY.values() and str(whale).isdigit() and str(whale) != "0":
            (down if part in DIVE else up)[day][str(whale)].append(t.hour * 3600 + t.minute * 60 + t.second)
    D, on, wearer = defaultdict(list), {}, defaultdict(Counter)
    for r in csv.DictReader(open(dives)):
        D[r["tag"]].append((float(r["start_s"]), float(r["end_s"])))
    for r in csv.DictReader(open(deployments)):
        on[r["tag"]] = (float(r["on_whale_s"]), float(r["off_whale_s"]))
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        if r["Focal"] not in ("", "0", "0.0"):
            wearer[r["Tag"][2:]][r["IDN"]] += 1
    return down, up, {t: np.array(v) for t, v in D.items() if t[5:8] in DAY}, on, {t: c.most_common(1)[0][0] for t, c in wearer.items()}


def moments(s, gap):
    s = np.unique(s); return s[np.r_[True, np.diff(s) > gap]] if len(s) else s


def table(o, tag, down, D, on):
    """[(fits less misses, fits, photographed dives while the tag was on, whale)], best first, if the record began at second o of the camera."""
    day = DAY[tag[5:8]]; cams = (0, TWO[day]) if day in TWO else (0,); T = []
    for w, s in down[day].items():
        x = moments(s, 20) - o; x = x[(x > on[tag][0] - FIT) & (x < on[tag][1])]
        if len(x):
            f = int((np.min([np.abs(x[:, None] + c - D[tag][None, :, 0]).min(1) for c in cams], 0) <= FIT).sum()); T.append((2 * f - len(x), f, len(x), w))
    return sorted(T, key=lambda r: (-r[0], -r[1], r[3]))


def name(tag, down, D, on):
    """Whale and clock together: the pair with the most fits less misses. The next best score of another whale, or of the same at another time."""
    day = DAY[tag[5:8]]; cams = (0, TWO[day]) if day in TWO else (0,)
    O = sorted({round(x + c - y) for s in down[day].values() for x in moments(s, 20) for y in D[tag][:, 0] for c in cams}); S = []
    for o in O:
        if HOURS[0] < o < HOURS[1]:
            T = table(o, tag, down, D, on)
            if T:
                S.append((T[0][0], o, T[0][3], T))
    top = max(S, key=lambda r: r[0]); same = [r[1] for r in S if r[0] == top[0] and r[2] == top[2] and abs(r[1] - top[1]) <= 2 * FIT]; o = int(np.median(same))
    rest = [r[0] for r in S if r[2] != top[2] or abs(r[1] - o) > 200] + [r[0] for r in table(o, tag, down, D, on) if r[3] != top[2]]
    return top[2], o, table(o, tag, down, D, on), max(rest)


def under(s, tag, o, D, on, apart):
    """Bouts of surface photographs while the tag was on: how many there are, and how many show the whale up while its tag is in a dive to 100 m."""
    day = DAY[tag[5:8]]; cams = (0, -TWO[day]) if day in TWO else (0,); x = np.unique(s) - o; x = x[(x > on[tag][0]) & (x < on[tag][1])]
    if apart:
        x = x[np.abs(x[:, None] - D[tag][None, :, 0]).min(1) > apart] if len(x) else x
    if not len(x):
        return 0, 0
    # in the middle of a dive, by every camera that may have taken the photograph
    deep = np.all([((x[:, None] - c > D[tag][None, :, 0] + 60) & (x[:, None] - c < D[tag][None, :, 1] - 60)).any(1) for c in cams], 0)
    bout = np.cumsum(np.r_[0, np.diff(x) > 60]); n = bout[-1] + 1; return n, int(sum(deep[bout == k].mean() > .5 for k in range(n)))


def main():
    down, up, D, on, wearer = load(*sys.argv[1:5]); score = "--score" in sys.argv; rng = np.random.default_rng(1); right = decided = 0; total = Counter()
    clock = lambda o: f"{o // 3600}:{o % 3600 // 60:02d}:{o % 60:02d}"
    for tag in sorted(D):
        w, o, T, rest = name(tag, down, D, on); known = wearer.get(tag[5:], "-"); yes = T[0][0] >= 3 and T[0][0] > rest        # the rule
        decided += yes and known != "-"; right += yes and known == w; day = DAY[tag[5:8]]
        line = f"{tag} S19A {known:4} | {'NAMED' if yes else 'open '} {w} {T[0][1]} of {T[0][2]} dives fit, record begins {clock(o)}, next best score {rest} | " + ", ".join(f"{r[3]} {r[1]}/{r[2]}" for r in T[1:4])
        if yes:
            n, k = under(up[day][w], tag, o, D, on, 0); line += f" | {n} bouts at the surface"
            if score:
                sh = [s * m for s in (-1, 1) for m in range(600, 7201, 30)]; c = np.array([(b / a if a else np.nan) for a, b in (under(up[day][w], tag, o + q, D, on, 0) for q in sh)]); c = c[np.isfinite(c)]
                oth = [under(v, tag, o, D, on, 0) for z, v in up[day].items() if z != w]; line += f", {k} with the tag in a dive; clock moved 10 to 120 min: {100 * np.mean(c):.0f}% in a dive, as few in {100 * np.mean(c <= k / n + 1e-9) if n else 100:.0f}% of shifts; other whales {sum(b for _, b in oth)} of {sum(a for a, _ in oth)}"
                total["new" if tag in NEW else "known" if known != "-" else "133b", 0] += n; total["new" if tag in NEW else "known" if known != "-" else "133b", 1] += k
        print(line)
    print(f"tags with a wearer in S19A that the rule names: {decided}, as in S19A: {right}")
    if score:
        for k in ("known", "new", "133b"):
            print(f"{k}: {total[k, 1]} of {total[k, 0]} bouts at the surface fall in a dive of the tag")


if __name__ == "__main__":
    main()
