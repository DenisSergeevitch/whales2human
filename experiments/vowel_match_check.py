"""Independent check of the vowel-match mirror control (post hoc, T-168 review).

Reads the raw S19A and S58B tables itself (no code shared with
vowel_match.py) and, for every unit listed by `vowel_match.py --details`,
re-selects the mirror coda as the frozen plan states: A's first labelled,
undisputed focal coda starting after b.end within 10 s. It then compares
that vowel with the scorer's mirror column and recounts mirror agreement.

    python3 -I experiments/vowel_match.py "$D" --details > details.txt
    python3 -I experiments/vowel_match_check.py "$D" details.txt [--auto]
    python3 -I experiments/vowel_match_check.py --self-test

Offsets are taken from the scorer's printed clock lines (millisecond
precision); units are taken from its row list. Standard library only.
"""
import csv
import sys
from pathlib import Path


def clock(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 3600 + m * 60 + s


def read(root, auto):
    root = Path(root)
    lab = {}
    with open(root / "S58B/codamd.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lab[r["codanum"]] = [r["handv"], float(r["Duration"])]
    if auto:
        with open(root / "S58B/codasp.csv", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["codanum"] in lab:
                    lab[r["codanum"]][0] = r["autovbycoda"]
                else:
                    lab[r["codanum"]] = [r["autovbycoda"], None]
    rows = {}
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            if not r["TagOnTime"]:
                continue
            k = int(float(r["nClicks"]))
            ici = [float(r["ICI%d" % j]) for j in range(1, min(k, 41))]
            t = clock(r["TagOnTime"]) + float(r["TsTo"])
            v, dur = lab.get(r["codaNUM2018"], ["", None])
            if dur is not None and abs(dur - float(r["Duration"])) > 0.001:
                v = ""   # label row describes a different coda
            if v not in ("a", "i"):
                v = None
            rows[i] = dict(tag=r["Tag"], focal=r["Focal"] == "1.0", k=k, ici=ici,
                           t=t, end=t + sum(ici), v=v)
    return rows


def twin(c, d):
    return (c["k"] >= 3 and c["k"] == d["k"]
            and all(abs(x - y) <= 0.002 for x, y in zip(c["ici"], d["ici"])))


def pick(cands, b_end, disputed):
    """First focal coda with a label, not disputed, starting in (b_end, b_end + 10]."""
    ok = sorted((c for c in cands if c["focal"] and c["v"] and not disputed(c)
                 and b_end < c["t"] <= b_end + 10.0), key=lambda c: c["t"])
    return ok[0]["v"] if ok else None


def self_test():
    def c(t, v, bad=False):
        return dict(focal=True, t=t, v=v, bad=bad)
    dis = lambda c: c["bad"]
    assert pick([c(2, None), c(5, "i")], 1.0, dis) == "i"
    assert pick([c(2, "a", True), c(5, "i")], 1.0, dis) == "i"
    assert pick([c(12, "i")], 1.0, dis) is None
    assert pick([c(0.5, "i"), c(3, "a")], 1.0, dis) == "a"
    print("self-test passed")


def main(argv):
    if "--self-test" in argv:
        self_test()
        return
    auto = "--auto" in argv
    root, details = [a for a in argv if not a.startswith("--")]
    rows = read(root, auto)
    offs, units, on = {}, [], False
    for line in open(details, encoding="utf-8"):
        w = line.split()
        if line.startswith("clock ") and "none" not in line:
            x, y = w[1].rstrip(":").split("/")
            offs[x, y] = float(w[3])
        elif line.startswith("exchange t_s"):
            on = True
        elif on and len(w) == 13:
            units.append((w[2], int(w[5]), w[8], w[9]))
    by_tag = {}
    for r in rows.values():
        by_tag.setdefault(r["tag"], []).append(r)

    def pair(tag):
        for (x, y), o in offs.items():
            if tag in (x, y):
                return x, y, o
        raise SystemExit("no clock for " + tag)

    def common(r, x, o):
        """Time on tag x's clock (the scorer's common clock)."""
        return r["t"] - (0.0 if r["tag"] == x else o)

    agree = same = n = 0
    for d, b_row, b_v, scorer in units:
        a_tag, b_tag = d.split(">")
        x, y, o = pair(a_tag)
        b = rows[b_row]
        b_end = b["end"] - (0.0 if b_tag == x else o)
        other = by_tag[b_tag]
        A = [dict(r, t=common(r, x, o)) for r in by_tag[a_tag]]
        B = [dict(r, t=common(r, x, o)) for r in other if r["focal"]]

        def disputed(c):
            return any(abs(e["t"] - c["t"]) <= 1 and twin(c, e) for e in B)

        m = pick(A, b_end, disputed)
        same += (m or "-") == scorer
        if m:
            n += 1
            agree += m == b_v
    print(f"units {len(units)}; mirror vowel equals scorer column in {same}/{len(units)}; "
          f"mirror agreement {agree}/{n}")


if __name__ == "__main__":
    main(sys.argv[1:])
