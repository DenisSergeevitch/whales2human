"""Choose one AMAR511 recording per week from the published metadata and pre-counts."""
import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "slow-listeners"


def read(name):
    with (SOURCE / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def turn(x):
    return (x + 180) % 360 - 180


# dev/spent only in #1863 (4f9901a7), 2022 MMDD.
OPEN = set("""
0106 0107 0108 0109 0110 0111 0112 0113 0114 0115 0116 0117 0118 0119 0120 0121
0122 0123 0124 0125 0126 0127 0128 0129 0130 0131 0201 0202 0210 0212 0219 0225
0304 0311 0312 0317 0324 0328 0331 0406 0412 0413 0420 0426 0505 0506 0507 0508
0509 0510 0511 0512 0513 0514 0515 0516 0517 0518 0519 0520 0521 0522 0523 0524
0525 0605 0612 0613 0619 0625 0628 0702 0708 0713 0715 0722 0728 0729 0804 0811
0813 0817 0825 0826 0827 0828 0829 0830 0831 0901 0902 0903 0904 0905 0906 0907
0908 0909 0910 0911 0912 0913 0914 0926 0928 1003 1010 1020 1021 1022 1023 1024
1025 1026 1027 1028 1029 1030 1031 1101 1102 1103 1104 1105 1106 1107 1108 1109
1119 1125 1128 1202 1208 1214 1215 1222 1228 1229
""".split())


def sample():
    bouts = {}
    for b in read("2022-bouts"):
        bouts.setdefault(b["recording"], []).append(b)
    seconds = {r["recording"]: int(r["seconds"]) for r in read("2022-recordings")}
    candidates = {}
    for r in read("2022-listeners"):
        k = r["recording"]
        if k[12:16] not in OPEN:
            continue
        if r["who"] != "listener" or len(bouts[k]) != 1 or k[8:16] in ("20220507", "20220825"):
            continue
        b = bouts[k][0]
        a, ca, cb = float(b["begin"]), float(b["bearing"]), float(r["bearing"])
        if not 130 <= a <= seconds[k] - 45 or float(b["end"]) - a < 28 or abs(turn(ca - cb)) <= 21:
            continue
        i = int(a // 5)
        p = [int(c, 36) for c in r["clicks_in_5s"]]
        n, m = sum(p[i-8:i-4]), sum(p[i-24:i-20])
        if min(n, m) < 5:
            continue
        week = date.fromisoformat(k[8:16]).isocalendar().week
        rank = (min(n, m), n + m, k, cb)
        row = dict(week=week, recording=k, a=a, caller=ca, sector=cb, before=n, earlier=m)
        if week not in candidates or rank > candidates[week][0]:
            candidates[week] = rank, row

    return [candidates[w][1] for w in sorted(candidates)]


if __name__ == "__main__":
    for row in sample():
        print(*row.values())
