"""Read the pinned tables. Keep names and joins in memory only."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv

T = 1_000_000
DIGEST = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
    "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304",
)


def rows(path, index):
    binary = Path(path).read_bytes()
    if index:
        binary = binary.replace(b"\r\n", b"\n")
    if sha256(binary).hexdigest() != DIGEST[index]:
        raise ValueError(f"Check file {index + 1} against plan.md")
    return csv.DictReader(binary.decode("utf-8-sig").splitlines())


def ticks(s):
    return round(T * Decimal(s.strip() or 0))


def read(source, folder):
    context = {int(r["row"]): r for r in rows(folder/"retag_context.csv", 1)}
    dates = {r["tag"]: date.fromisoformat(r["date"])
             for r in rows(folder/"deployments.csv", 2)}
    marks = defaultdict(list)
    for i, r in enumerate(rows(source, 0), 2):
        tag = r["Tag"].strip()
        c = context[i]
        assert c["tag"] == tag
        label = int(Decimal(r["Focal"].strip() or -1))
        center = None
        if label == 1 and c["dual_credit"] == "0" and c["motion"] == "ok":
            group = r["Name"].strip().upper()
            if group in ("", "NAN", "UNKNOWN", "UNK", "0"):
                group = ("tag", tag)
            center = group, Decimal(c["vertical_ms"]) > Decimal("0.2")
        pattern = (int(Decimal(r["nClicks"])),
                   tuple(ticks(r[f"ICI{k}"]) for k in range(1, 41)))
        marks[tag].append((ticks(r["TsTo"]), i, label, pattern, center))
    assert len(context) == 3933 and set(marks) == set(dates)
    return {t: (dates[t], sorted(m)) for t, m in marks.items()}


def same(t, pat, u, old):
    gap = abs(t-u)
    return gap < 1000 or (gap < 2*T and pat[0] == old[0] and
        all(abs(x-y) < 10_000 for x, y in zip(pat[1], old[1])))


def panel(table, late=False, clocks=False):
    """Emit (tag, date, all times, mobile times, candidate centers)."""
    drop_at = 30625*T
    suspect, = [tag for tag, (_, rows_) in table.items()
                if sum(z[2] == 1 for z in rows_) == 50 and
                Counter(z[2] for z in rows_ if z[0] >= drop_at) == {1:25, 0:34}]
    stats = Counter()
    runs = []
    for tag, (day, marks) in table.items():
        if clocks and day.year == 2015 and day.timetuple().tm_yday in (78, 91):
            stats["clock rows"] += len(marks)
            continue
        if late and tag == suspect:
            stats["late rows"] += sum(z[0] >= drop_at for z in marks)
            marks = [z for z in marks if z[0] < drop_at]
        stats["raw"] += len(marks)
        positives = [(t, p) for t, _, label, p, _ in marks if label == 1]
        stats["wearer marks"] += len(positives)
        outs = set()
        for t, _, label, p, _ in marks:
            if label == 0:
                if any(same(t, p, u, old) for u, old in positives):
                    stats["copies"] += 1
                elif t in outs:
                    stats["collapsed"] += 1
                else:
                    outs.add(t)
            elif label != 1:
                stats["missing role"] += 1
        stats["outside"] += len(outs)
        starts, center = [], []
        for t, _, _, _, key in marks:
            if not starts or t - starts[-1][-1] > 60*T:
                starts.append([])
                center.append([])
            if not starts[-1] or starts[-1][-1] != t:
                starts[-1].append(t)
            if key is not None:
                center[-1].append((t, *key))
                stats["centers"] += 1
                stats["sinking"] += key[1]
        stats['stretches'] += len(starts)
        for times, cues in zip(starts, center, strict=True):
            if cues:
                moving = tuple(t for t in times if t in outs)
                stats["with candidates"] += 1
                stats["with candidates and outside"] += bool(moving)
                runs.append((tag, day, tuple(times), moving, tuple(cues)))
    return stats, runs
