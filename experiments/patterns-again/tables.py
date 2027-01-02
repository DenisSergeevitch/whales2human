"""The codas of every table as tuples (group, day, recording, start, clicks, gaps in seconds, name of the type), 3 to 10 clicks.
day: the day of the recording, and where several recorders ran at once, the recorder with it. DominicaCodas.csv writes one day as 19/03/2015 and as 19-03-2015: read as one.
Groups: places and, at Dominica, clans. "pieces of rows": stretches of long click rows that the catalogue left out for that reason. They are no codas, and say what an ordinary row gives."""
import csv, collections, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; C, N = HERE.parent / "coda-catalogue", HERE.parent / "coda-new-places"
DOMINICA = {"EC1": "Dominica, clan EC1", "EC2": "Dominica, clan EC2"}
def load(path, name, grades=None):
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        n = int(r["nClicks"]); group = name(r)
        if not 3 <= n <= 10 or group is None or grades and r["grade"] not in grades: continue
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
        if not (g > 0).all(): continue
        if "Clan" in r: day = rec = r["Date"].replace("/", "-"); start = float(r["codaNUM2018"])
        else: day = r["recorder"] + ((r.get("utc") or r.get("date") or "")[:10] or r["recording"][:8]); rec = r["recording"]; start = float(r["start_s"])
        yield group, day, rec, start, n, g, r.get("CodaType", "")
def groups(dominica, more=()):
    """dict: name of the group -> its codas. more: also "likely" and "pieces" """
    near = lambda r: "Blake Escarpment" if r["place"] == "Blake Escarpment" else "Ladd Seamount" if r["place"].startswith("Ladd") else None
    A = list(load(dominica, lambda r: DOMINICA.get(r["Clan"])))
    for f, n in (("gulf", "Gulf of Mexico"), ("pacific", "Pacific Islands")):
        A += load(C / f"codas-{f}.csv", lambda r: n, {"clear"})
        if "likely" in more: A += load(C / f"codas-{f}.csv", lambda r: n + ", likely ones", {"likely"})
        if "pieces" in more: A += load(C / f"left-out-{f}.csv", lambda r: n + ", pieces of rows", {"piece of a row"})
    A += load(N / "codas.csv", near); A += load(N / "also-in-the-project.csv", near)
    O = collections.OrderedDict((k, []) for k in ("Gulf of Mexico", "Pacific Islands", "Blake Escarpment", "Ladd Seamount", *DOMINICA.values()))
    for a in A: O.setdefault(a[0], []).append(a)
    return O
def days(X):
    D = collections.defaultdict(list)
    for x in X: D[x[1]].append(x)
    return D
def boot(D, f, rng, times=1000):
    """f of the days, and its 95% range with the days drawn again"""
    K = list(D); return f([D[k] for k in K]), *np.nanquantile([f([D[K[i]] for i in rng.integers(len(K), size=len(K))]) for _ in range(times)], [.025, .975])
