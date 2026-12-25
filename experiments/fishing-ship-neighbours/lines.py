"""Toothfish lines watched by IFOP observers off Chile, and what they noted. Shared by later studies of this table.

python3 -I lines.py ARCHIVE.zip LINES.tsv           reads the public archive once, writes a small local table (never commit it)
python3 -I lines.py ARCHIVE.zip LINES.tsv present   the same without the rows that the archive marks occurrenceStatus = absent

CAREFUL WITH "ABSENT" ROWS. The archive marks some whale and bird rows as absent. They have no number of animals, and nothing says
whether that is a true zero or only a missing number. The first form COUNTS THEM AS SEEN, as the score of T-2801 did before this was known.
The second leaves them out. Use both.
"""
import collections, csv, datetime, io, math, sys, zipfile

FISHERY = "Pesq.Dem.S-A  Esp.Bacalao"   # IFOP observers. "Sernap DemSur Austral Bacalao" is the ship's own logbook: no whales are written there
Line = collections.namedtuple("Line", "ship time lat lon sperm killer seal other bird")


def extract(archive, out, present_only=False):
    z = zipfile.ZipFile(archive)
    rows = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8", errors="replace"), delimiter="\t", quoting=csv.QUOTE_NONE)
    lines = {r["eventID"]: [0, 0, 0, 0, 0] for r in rows("event.txt") if r["datasetName"] == FISHERY}
    absent = 0
    for r in rows("occurrence.txt"):
        x = lines.get(r["id"])
        if x is None or r["class"] not in ("Mammalia", "Aves"):
            continue
        absent += r["occurrenceStatus"] == "absent"
        if present_only and r["occurrenceStatus"] == "absent":
            continue
        k = 4 if r["class"] == "Aves" else 0 if r["genus"] == "Physeter" else 1 if r["genus"] == "Orcinus" else 2 if r["family"] == "Otariidae" else 3
        x[k] = max(x[k], int(float(r["individualCount"] or 1)) or 1)
    with open(out, "w") as f:
        for e, x in sorted(lines.items()):
            _, _, ship, when, lat, lon = e.split("_")
            t = datetime.datetime.strptime(when, "%d-%m-%Y %H:%M")
            print(ship, t.isoformat(), round(float(lat), 5), round(float(lon), 5), *x, sep="\t", file=f)
    print("lines", len(lines), "| with sperm whales, killer whales, seals, other mammals, birds", *(sum(x[k] > 0 for x in lines.values()) for k in range(5)))
    print("rows of mammals and birds marked absent in the archive:", absent, "left out" if present_only else "COUNTED AS SEEN")


def load(path):
    """Trips: lists of lines of one ship in order of their written time, cut where seven days pass without a line."""
    ships = collections.defaultdict(list)
    for r in csv.reader(open(path), delimiter="\t"):
        ships[r[0]].append(Line(r[0], datetime.datetime.fromisoformat(r[1] + "+00:00").timestamp() / 3600, float(r[2]), float(r[3]), *map(int, r[4:])))
    trips = []
    for s in sorted(ships):
        cur = []
        for x in sorted(ships[s], key=lambda x: x[:4]):
            if cur and x.time - cur[-1].time > 7 * 24:
                trips.append(cur)
                cur = []
            cur.append(x)
        trips.append(cur)
    return trips


def watched(trip, i):
    """THE RULE ON EMPTY LINES. A line without a whale counts as 'no whale seen' only if a sea mammal of any kind
    was written at an EARLIER line of the same trip. Birds do not count: trips exist with many birds and no mammal.
    It looks back only, so it cannot depend on what comes later."""
    return any(x.sperm or x.killer or x.seal or x.other for x in trip[:i])


def km(a, b):
    return 111.2 * math.hypot(a.lat - b.lat, (a.lon - b.lon) * math.cos(math.radians((a.lat + b.lat) / 2)))


if __name__ == "__main__":
    extract(sys.argv[1], sys.argv[2], sys.argv[3:] == ["present"])
