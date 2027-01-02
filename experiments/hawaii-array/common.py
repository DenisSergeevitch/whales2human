"""Write local derived reports."""

import csv


def table(out, name, rows, columns=None):
    out.mkdir(exist_ok=True, parents=True)
    with (out / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, fieldnames=columns or list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)
