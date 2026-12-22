"""Make ap.csv.gz from the GFZ file. Usage: python3 -I experiments/magnetic/table.py KP.txt

Keeps the date, the daily Ap and the eight three-hour ap values. Sunspot numbers are left out.
"""
import gzip
import pathlib
import sys

lines = ["date,Ap,ap1,ap2,ap3,ap4,ap5,ap6,ap7,ap8"]
for row in open(sys.argv[1], encoding="ascii"):
    if row[0] != "#":
        v = row.split()
        lines.append(",".join(["-".join(v[:3]), v[23], *v[15:23]]))
text = ("\n".join(lines) + "\n").encode()
pathlib.Path(__file__).with_name("ap.csv.gz").write_bytes(gzip.compress(text, 9, mtime=0))
print(len(lines) - 1, "days", lines[1][:10], "to", lines[-1][:10])
