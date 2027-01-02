"""Independent primary four-mark recount on already verified inputs."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

import xlrd


SECOND = 1_000_000_000
TAGS = set('sw106a sw114b sw100b sw133a sw134a sw119b sw078a sw085a '
           'sw090b sw091b sw097a sw061b sw103a sw115b'.split())


def ns(value):
    return round(Decimal(str(value)) * SECOND)


def streams(raw, may_root):
    groups = defaultdict(list)
    for line, row in raw.items():
        tag = row['Tag']
        if tag not in TAGS:
            continue
        start = ns(row['TsTo'])
        epoch = bisect_right((15000 * SECOND, 24000 * SECOND), start) if tag == 'sw061b' else 0
        is_b = row['Focal'] == '1.0' and row['Whale'] == '1'
        gaps = ()
        if row['Focal'] == '0.0' and row['Whale'] != '1' and int(row['nClicks']) >= 4:
            gaps = tuple(ns(v) for k in (1, 2, 3) if (v := row[f'ICI{k}'].strip()) not in ('', 'NA'))
        groups[tag, row['REC'], row['Bout'], epoch].append((start, line, is_b, gaps))
    for key, events in groups.items():
        yield key[0], events

    manifest = Path(__file__).resolve().parents[1] / 'inputs.sha256'
    for entry in manifest.read_text().splitlines():
        if not entry.strip():
            continue
        path = Path(entry.split(maxsplit=1)[1])
        if path.parent != Path('S04') or path.suffix != '.xls':
            continue
        if path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}:
            continue
        sheet = xlrd.open_workbook(str(Path(may_root) / path.name)).sheet_by_index(0)
        events = []
        for i in range(1, sheet.nrows):
            count, role = sheet.row_values(i, 0, 2)
            if count == '' or role == '':
                continue
            start = ns(sheet.cell_value(i, 4))
            gaps = ()
            if role == 0 and count >= 4:
                marks = (start, *(ns(x) for x in sheet.row_values(i, 5, 8)))
                gaps = tuple(b - a for a, b in pairwise(marks))
            events.append((start, i + 1, role == 1, gaps))
        yield path.stem, events


def recount(raw, may_root):
    """Return {(tag or stem, source line): (fast, B line or None)}; may_root holds the XLS files."""
    result = {}
    for name, events in streams(raw, may_root):
        events.sort()
        # Walk backwards: the next B includes simultaneous starts even on lower lines.
        replies = [(t, line) for t, line, is_b, _ in events if is_b]
        for i in reversed(range(len(events))):
            start, line, _, gaps = events[i]
            if i == len(events) - 1 or events[i + 1][0] - start > 20 * SECOND:
                end = start
            if len(gaps) != 3 or not all(15_000_000 <= x <= 600_000_000 for x in gaps):
                continue
            issue = start + sum(gaps)
            if end < issue + SECOND:
                continue
            # The interior check keeps the entire lookup window in this piece.
            j = bisect_left(replies, (start,))
            reply = None
            if j < len(replies):
                onset, b_line = replies[j]
                if onset <= issue:
                    continue
                if onset <= issue + SECOND:
                    reply = b_line
            result[name, line] = max(gaps) < 100_000_000, reply
    return result
