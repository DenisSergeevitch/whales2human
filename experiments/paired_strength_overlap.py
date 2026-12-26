"""Post hoc overlap check on saved predictions, with no refitting."""
import json
from statistics import mean
import sys


def main(stream):
    cases = []
    for line in stream:
        r = json.loads(line)
        if r['kind'] == 'case' and r['run'] == 'main':
            cases.append((r['key'], r['reference_key']))
        if r['kind'] == 'summary' and r['global_id'] in (3735, 4058, 6529, 7659, 14749, 15735, 16530, 19349):
            if r['global_id'] == 3735:
                current, reference = map(set, zip(*cases))
                print('current, reference, shared', len(current), len(reference),
                      len(current & reference))
            used = set()
            by_date = {}
            for (key, ref), gain in zip(cases, r['case_gains'], strict=True):
                if key in used or ref in used:
                    continue
                used.update((key, ref))
                by_date.setdefault(key[:3], []).append(gain)
            print(r['global_id'], [(d, len(g), round(mean(g)*1000, 3))
                                   for d, g in sorted(by_date.items())])


if __name__ == '__main__':
    main(sys.stdin)
