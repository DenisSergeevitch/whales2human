from collections import Counter
import collections, hashlib, itertools, openpyxl
H="eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"

def training(w):
    """Keep the first 4,930 old records, exclude historical comparison units K and P and invalid interval vectors."""
    assert hashlib.sha256(w.read_bytes()).hexdigest() == H
    rr = openpyxl.load_workbook(w, read_only=True, data_only=True)['allcodas'].values
    head = next(rr)
    train = []
    excluded = collections.Counter()
    for row in itertools.islice(rr, 4930):
        z = dict(zip(head, row))
        n = z['nClicks']
        u = z['Unit']
        d = z['Date'].date().isoformat()
        if u in ('P', 'K'):
            excluded['other_clan'] += 1
            continue
        g = tuple((z['ICI%d' % j] for j in range(1, n)))
        if not g or any((x is None or x <= 0 for x in g)):
            excluded['bad_gap'] += 1
            continue
        train.append((g, z['ELKI2name'].split()[-1].upper(), u, d))
    return (train, excluded)
