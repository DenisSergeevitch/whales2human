"""The observer lines behind this study as one small table. Added after the score, at the request of @DenisSergeevitch.

python3 -I line_table.py unpack LINES.tsv PRESENT.tsv    writes the two files that stay.py, after.py and check_same_trip.py read
python3 -I line_table.py pack LINES.tsv PRESENT.tsv      how observer-lines.csv.gz was made from the two outputs of lines.py

One row per fishing line: ship (A to ..., our letters in the order of the codes in the source), time as written, latitude, longitude, and for
sperm whales, killer whales, seals, other mammals and birds: 0 no row in the archive, 1 noted, 2 only rows that the archive marks "absent".
LINES.tsv takes a 2 as seen, as the score did. PRESENT.tsv takes it as not seen. Numbers of animals are left out: no program here uses them.
The credit and the licence of the rows (CC BY-NC 4.0) stand at the top of the table itself.
"""
import csv
import gzip
import os
import sys

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "observer-lines.csv.gz")
CREDIT = """\
# Naretto J, Contreras V, Munizaga J L, Bujes D, Oyaneder M (2025). Biodiversidad asociada a principales pesquerias de recursos demersales del
# Programa Asesoria Integral para la Toma de Decisiones en Pesca y Acuicultura. Version 1.5. Subsecretaria de Pesca y Acuicultura, Chile.
# https://doi.org/10.15468/5zpesc  Observers of the Instituto de Fomento Pesquero (IFOP).
# Licence of these rows: CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/  Not for commercial use. The MIT licence of this repository does not cover them.
# Changed by us: only lines of the fishery "Pesq.Dem.S-A  Esp.Bacalao", ship codes replaced by letters, positions rounded to 5 decimals,
# species summed up in five groups, 0 = no row, 1 = noted, 2 = only rows marked "absent". Made by line_table.py.
"""
HEAD = "ship time lat lon sperm killer seal other bird".split()


def read(path):
    with open(path) as f:
        return [r.rstrip("\n").split("\t") for r in f]


def main(what, all_rows, present):
    if what == "pack":
        a, p = read(all_rows), read(present)
        assert [r[:4] for r in a] == [r[:4] for r in p]
        ships = {s: chr(65 + i) for i, s in enumerate(sorted({r[0] for r in a}))}
        rows = [[ships[r[0]], *r[1:4], *(0 if int(x) == 0 else 1 if int(y) else 2 for x, y in zip(r[4:], q[4:]))] for r, q in zip(a, p)]
        text = CREDIT + "\n".join(",".join(map(str, r)) for r in [HEAD, *sorted(rows, key=lambda r: (r[0], r[1], float(r[2]), float(r[3])))]) + "\n"
        with open(TABLE, "wb") as f:
            f.write(gzip.compress(text.encode(), 9, mtime=0))
    with gzip.open(TABLE, "rt", newline="") as f:
        rows = list(csv.reader(x for x in f if not x.startswith("#")))
    assert rows.pop(0) == HEAD
    if what == "unpack":
        for path, seen in ((all_rows, "12"), (present, "1")):
            with open(path, "x") as f:
                for r in rows:
                    print(*r[:4], *(int(x in seen) for x in r[4:]), sep="\t", file=f)
    print(len(rows), "lines,", len({r[0] for r in rows}), "ships |", *(f"{h}: {sum(r[4 + i] == '1' for r in rows)} noted, {sum(r[4 + i] == '2' for r in rows)} only absent |" for i, h in enumerate(HEAD[4:])))


if __name__ == "__main__":
    main(*sys.argv[1:4])
