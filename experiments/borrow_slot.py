"""Reproduce the numeric labels from the Haifa S05 segment timings only."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
import hashlib
from pathlib import Path
import sys

def compare(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != 'a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7':
        raise ValueError('Check Haifa_annotations.csv version')
    groups = defaultdict(list)
    truth = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            start = Decimal(row['TfS'])
            end = start + sum(Decimal(row[f'ICI{k}']) for k in range(1,40))
            groups[row['Recording']].append((start, i, end))
            truth[i] = int(row['SegmentWhale'])
    for sort, inclusive, nearest_ns in [
            ('original', True, True), ('original', False, True),
            ('reverse', True, True), ('original', True, False)]:
        predicted = {}
        for rec, calls in groups.items():
            active = []
            for t, i, end in sorted(calls, key=lambda a: (a[0], a[1] if sort=='original' else -a[1])):
                if nearest_ns:
                    t, end = round(t*10**9), round(end*10**9)
                active = [(finish, level) for finish, level in active
                           if finish > t or (inclusive and finish == t)]
                label = 1 + max((level for _, level in active), default=0)
                predicted[i] = label
                active.append((end,label))
        wrong = [i for i in truth if truth[i]!=predicted[i]]
        print('nearest ns', nearest_ns, 'tie order', sort, 'inclusive', inclusive, 'segments',len(groups),
              'exact',len(truth)-len(wrong),'of',len(truth),
              'binary',sum((truth[i]==1)==(predicted[i]==1) for i in truth),
              'errors',wrong[:10])
    print('Observed counts', sorted(Counter(truth.values()).items()))

if __name__ == '__main__':
    compare(Path(sys.argv[1]))
