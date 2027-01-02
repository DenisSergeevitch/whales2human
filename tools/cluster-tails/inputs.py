"""Read one prespecified cluster partition. Never skip malformed rows."""
import csv
from fractions import Fraction
import re
from panel import Cluster, validate


def rational(text):
    if (len(text) > 32 or
            not re.fullmatch(r'(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[1-9][0-9]*)', text)):
        raise ValueError('use a decimal with a leading digit or an integer fraction')
    return Fraction(text)


def load(path):
    with path.open('rb') as src:
        raw = src.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError('CSV exceeds 1 MB')
    text = raw.decode('utf-8-sig')
    rows = []
    try:
        reader = csv.reader(text.splitlines(keepends=True), strict=True)
        if next(reader, []) != ['group', 'net', 'opportunities']:
            raise ValueError('expected group,net,opportunities')
        for fields in reader:
            if len(fields) != 3 or not all(re.fullmatch(r'-?[0-9]{1,13}', x)
                                            for x in fields[1:]):
                raise ValueError(f'bad counts or row length at line {reader.line_num}')
            rows.append(Cluster(fields[0], int(fields[1]), int(fields[2])))
            if len(rows) > 200:
                raise ValueError('more than 200 groups')
    except csv.Error as exc:
        raise ValueError(f'CSV error: {exc}') from exc
    validate(rows)
    return rows
