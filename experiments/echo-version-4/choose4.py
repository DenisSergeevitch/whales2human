#!/usr/bin/env python3
"""Which recordings are read? Drawn before any of them is opened, from older tables and the archive's lists of files alone.

    python3 choose4.py atlantic atlantic.csv
    python3 choose4.py islands islands.csv

ATLANTIC. The tables of @lemonleks (../whale-minutes/minutes) say in which recordings four microphones followed whales. Every such recording with LEAST minutes or more can be drawn, if our echo tools have never read any recording of that place from that day (T-4255: ../one-against-four/known.csv, hours.csv).
One recording of a day, in an order drawn by lot from the name of the recorder, as many as WANTED says. Nobody looked at how well a recording suits echoes. The Northeast Channel and the second site in the Gulf of Maine have never been read by our echo tools.
Out are the recorders whose files hold 8,000 samples a second, and the places at which T-4255 has used up all days.

ISLANDS. As the hours of T-4244 (../echo-steps/choose.py, there it says how): a line of echoes in the first look of T-2639 at copies with 10,000 samples a second, or, where there was no copy, many loud clicks.
Two things differ. Out is every recording that we had opened at full quality for any question, but only those on which version 4 was practised (practice.csv) keep a day free around them. And a hydrophone gives EACH at most, Kona KONA in all.
So the islands' recordings are ones in which a line was once heard at 10,000 samples a second. The other finder of that look is a relative of version 3, not of version 4.
"""
import collections, csv, gzip, json, pathlib, random, sys, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent; LEAST, EACH, KONA = 4, 10, 25
A, B = "adeon/audio/{0}/adeon_{0}_amar{1}.1-2-3-4.16", "aeon/audio/{0}/aeon_{0}_amar{1}.1-2-3-4.16000"                   # folders of the archive with all four microphones
WANTED = {"BLE2018-384": (A.format("ble", 384), 40), "BLE2019-705": (A.format("ble", 705), 15), "SAV2018-509": (A.format("sav", 509), 15), "WIL2018-504": (A.format("wil", 504), 15), "HAT2018-501": (A.format("hat", 501), 15), "HAT2019-378": (A.format("hat", 378), 15), "VAC2018-510": ("adeon/audio/vac/amar510.1-2-3-4.16", 15), "VAC2019-510": (A.format("vac", 510), 15),
          "2022": (B.format("aeon1", 511), 15), "2023": (B.format("aeon1-nec", 700), 15), "2024": (B.format("aeon1-nec", 370), 15), "AE22023-705": (B.format("aeon2-ecs", 705), 15)}


def files(folder):
    """{stamp: (name, bytes, MD5)}"""
    o, page = {}, ""
    while True:
        q = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(dict(prefix=folder + "/audio/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))), timeout=90))
        for f in q.get("items", []):
            if f["name"].endswith((".flac", ".wav")): o[f["name"].split(".")[-2]] = f["name"], int(f["size"]), f["md5Hash"]
        page = q.get("nextPageToken")
        if not page: return o


def atlantic(out):
    known = {(r["recorder"][:3], r["stamp"][:8]) for f in ("known.csv", "hours.csv") for r in csv.DictReader(open(UP / "one-against-four" / f))}; O = []
    for rec, (folder, most) in WANTED.items():
        M = collections.defaultdict(set); D = collections.defaultdict(set); F = files(folder)
        for m in csv.DictReader(gzip.open(UP / "whale-minutes" / "minutes" / f"{rec}.csv.gz", "rt")): M[m["recording"]].add(m["minute"]); m["range"] and D[m["recording"]].add(m["minute"])
        K = sorted(k for k in M if len(M[k]) >= LEAST and (rec[:3], k[:8]) not in known); there = [k for k in K if k in F]; random.Random("T4 " + rec).shuffle(there); day = set(); n = 0
        for k in there:
            if n < most and k[:8] not in day: day.add(k[:8]); n += 1; O.append(dict(recorder=rec, stamp=k, whale_minutes=len(M[k]), with_distance=len(D[k]), bytes=F[k][1], md5=F[k][2], file=F[k][0]))
        print(f"{rec}: {len(K)} recordings on {len({k[:8] for k in K})} days never read, {len(K) - len(there)} not in the archive, {n} drawn")
    write(out, O); print(len(O), "recordings,", round(sum(o["bytes"] for o in O) / 1e9, 1), "GB")


def islands(out):
    sys.path.insert(0, str(UP / "echo-steps")); import choose as c
    c.LISTS = [*c.LISTS, "echo-steps/hours.csv", "echo-steps/lot.csv", "echo-steps/stretches.csv", "echo-steps/stretches2.csv"]; _, N = c.opened(); T = collections.defaultdict(set); W = c.islands.RECORDERS
    for r in csv.DictReader(open(HERE / "practice.csv")):
        if r["region"] == "islands": d, day, hour = r["recording"].lower().rsplit("_", 2); at = f"{day[-6:]}_{hour}"; T[W[d]["place"]].add(c.clock(at)); N.add((d, at))
    R = list(csv.DictReader(gzip.open(UP / "echo-steps" / "heard.csv.gz", "rt"))); L = c.limits(R); best = {}
    for r in R:
        k = r["deployment"], r["file"]
        if L[k[0]] and float(r["score"]) >= L[k[0]] and float(r["turned"]) < c.TURNED and float(r["delay_ms"]) >= c.SOONEST: best[k] = max(best.get(k, (0, 0)), (1, float(r["score"])))
    for r in csv.DictReader(gzip.open(UP / "rocky-islands" / "looked.csv.gz", "rt")):
        if r["deployment"] in L or r["deployment"] not in W or W[r["deployment"]]["place"] in ("Samoa", "Kona"): continue
        k, n = int(r["pieces"]), int(r["loud"])
        if n >= c.LOUD[k]: best[r["deployment"], r["start"]] = 0, 60 * n / c.SECONDS[k]
    F = c.files(sorted({d for d, _ in best})); at = {(d, c.w.stamp(x[1])): x for d in F for x in F[d]}; C = collections.defaultdict(list); count = collections.Counter()
    for (d, f), (kind, v) in best.items():
        q = W[d]; t, name, size, md5 = at[d, f]
        if not q["first_day"].replace("-", "") <= f[:8] <= q["last_day"].replace("-", ""): continue
        u = q["place"], q["hydrophone"]; count[u] += 1
        if (d, f[2:]) not in N and all(abs(t - x) >= c.AWAY for x in T[u[0]]): C[u].append((-kind, -v, t, d, name, size, md5))
    took = {}
    for u in sorted(C):
        took[u] = []
        for x in sorted(C[u]):
            if len(took[u]) < EACH and all(abs(x[2] - y[2]) >= c.APART for y in took[u]): took[u].append(x)
    late = sorted(x for u in took if u[0] == "Kona" for x in took[u])[KONA:]; O = []
    for u in took:
        took[u] = [x for x in took[u] if x not in late]; print(f"{u[0]:12s} hydrophone {u[1]:4s} could be chosen {count[u]:4d}, never opened and a day from the practice {len(C[u]):4d}, taken {len(took[u]):3d}, by echo lines {sum(x[0] < 0 for x in took[u])}")
        O += [dict(place=u[0], hydrophone=u[1], deployment=x[3], file=x[4], bytes=x[5], md5=x[6], by="echo line" if x[0] else "loud clicks a minute", score=round(-x[1], 2)) for x in sorted(took[u], key=lambda x: x[2])]
    write(out, O); print(len(O), "recordings,", round(sum(o["bytes"] for o in O) / 1e9), "GB")


def write(out, O):
    with open(out, "w", newline="") as f: c = csv.DictWriter(f, O[0], lineterminator="\n"); c.writeheader(); c.writerows(O)


if __name__ == "__main__": dict(atlantic=atlantic, islands=islands)[sys.argv[1]](sys.argv[2])
