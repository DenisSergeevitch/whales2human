"""Rebuild the two named subsets in #3181, with #4027's time links."""
import csv
import hashlib
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_EVEN, localcontext
from pathlib import Path

SCALE = 10**12
MONTHS = "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split()
PINS = {
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "links": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}


@dataclass(frozen=True)
class Call:
    line: int
    date: str
    cell: tuple
    x: int
    y: int


def records(path, name):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"{name} checksum mismatch")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from enumerate(csv.DictReader(handle), 2)


def iso(raw):
    text = raw.strip().replace("/", "-")
    for i, month in enumerate(MONTHS, 1):
        text = text.replace(month, str(i))
    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def read(path, table):
    rows = []
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 60, ROUND_HALF_EVEN
        for line, item in records(path, table):
            if table == "S19A" and D(item["Focal"] or 0) != 1:
                continue
            try:
                whale, n = D(item["IDN"] or 0), D(item["nClicks"] or 0)
            except InvalidOperation:
                continue
            if not whale.is_finite() or whale <= 0 or int(whale) != whale:
                continue
            if not n.is_finite() or n != int(n) or not 4 <= n <= 10:
                continue
            typ = item["guy_coda_type" if table == "S19A" else "CodaType"].strip()
            if typ.lower() in {"", "noise", "i", "na", "#n/a"} or typ.lower().endswith("-noise"):
                continue
            date = iso(item["Date"])
            gaps = [D(item[f"ICI{k}"] or 0) for k in range(1, int(n))]
            if not date or any(not v.is_finite() or v < D(".015") for v in gaps):
                continue
            x = round((sum(gaps[:-2])/(len(gaps)-2)).ln() * SCALE)
            y = round(gaps[-1].ln() * SCALE)
            rows.append(Call(line, date, (int(whale), typ), x, y))
    return rows


def links(rows, table, path=None):
    path = path or Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
    ids = {c.line: c for c in rows}
    both, any_link, drop, opposite = set(), set(), set(), set()
    pairs = discordant = 0
    for _, link in records(path, "links"):
        if link["table"] != ("S19A" if table == "S19A" else "DominicaCodas"):
            continue
        i, j = int(link["line"]), int(link["other_line"])
        any_link.update((i, j))
        if i not in ids or j not in ids:
            continue
        assert ids[i].date == ids[j].date
        pairs += 1
        discordant += ids[i].cell[0] != ids[j].cell[0]
        both.update((i, j))
        out = int(link["click_twice"] or max(i, j))
        drop.add(out)
        opposite.add(i+j-out)
    return both, any_link.intersection(ids), drop, opposite, pairs, discordant
