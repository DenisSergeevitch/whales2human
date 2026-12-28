"""Summarize either replay's stdout after a successful run."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--faults", type=Path, help="matching post-hoc JSON report")
args = parser.parse_args()

groups = ['037 038', '086', '104', '116', '157', '181 184', '239']
grid = Path(__file__).with_name('grid.csv').read_text().splitlines()
for line in grid:
    if input() != line:
        raise ValueError('development grid differs')
files = {}
for line in sys.stdin:
    name, data = line.split(' ', 1)
    files[name] = json.loads(data)
assert len(files) == 36


def pool(names, hz):
    counts = Counter()
    for name in names:
        for k, value in files[name].items():
            if isinstance(value, dict):
                counts.update({k + '_' + metric: v for metric, v in value.items()})
            else:
                counts[k] += value
    for method in ('gap_', 'level_'):
        hits = counts[method+'hits']
        late = counts[method+'late']
        assert counts[method+'alarms'] == hits + late + counts[method+'false']
        assert counts['rows'] == hits + late + counts[method+'ungrouped'] + counts[method+'missing']
        counts[method+'only'] = hits - counts['both']
        counts[method+'per_hour'] = counts[method+'false'] * 3600 * hz / counts['samples']
    counts['seconds'] = counts['samples']/hz
    counts['gain_pp'] = 100*(counts['level_hits']-counts['gap_hits'])/counts['rows']
    return counts


dev = pool([n for n in files if n.startswith('sw140')], 60000)
may = pool([n for n in files if n.startswith('sw143')], 60000)
remote = {n for n in files if n.startswith('CETI')}
far = pool(remote, 96000)
cap = int(next(line for line in grid if line.startswith('gap,16,')).split(',')[3])
budget = cap * 3600 / dev['seconds']
print('Budget per hour', budget)
for panel, result in [('Dev', dev), ('May 23', may), ('Remote', far)]:
    print(panel, json.dumps(result, sort_keys=True))
    if panel != 'Dev':
        print('Level rejected:', result['gain_pp'] <= 0 or
              result['level_per_hour'] > min(result['gap_per_hour'], budget),
              'Gap over budget:', result['gap_per_hour'] > budget)
for group in groups:
    names = {'CETI23-'+s for s in group.split()}
    item, rest = pool(names, 96000), pool(remote-names, 96000)
    print(group, 'rows, Gap and Level hits, Gap and Level unmatched, omitted gain pp:',
          *(item[k] for k in ['rows', 'gap_hits', 'level_hits', 'gap_false', 'level_false']),
          round(rest['gain_pp'], 3))


def fault_summary(audit):
    if audit.keys() != files.keys():
        raise ValueError('fault report roster differs')
    print('Post hoc only, frozen settings and original budget')
    for prefix in ('sw140', 'sw143'):
        names = [n for n in files if n.startswith(prefix)]
        kept = [n for n in names if not audit[n]['file_flag']]
        print(prefix, 'flagged peaks', sum(audit[n]['flagged_peaks'] for n in names))
        metrics = ('seconds', 'rows', 'gap_hits', 'level_hits', 'gap_false', 'level_false',
                   'gap_per_hour', 'level_per_hour')
        if kept:
            subset = pool(kept, 60000)
            print('Files without saturation', kept, {k: subset[k] for k in metrics})
        else:
            print('Files without saturation: empty')
        rows = sum(files[n]['rows'] for n in names)
        seconds = sum(files[n]['samples'] for n in names)/60000
        safe = sum(audit[n]['safe_rows'] for n in names)
        for arm in ('gap', 'level'):
            print(prefix, arm, 'unflagged marks, hits/rows',
                  sum(audit[n][arm]['safe_hits'] for n in names), safe)
            for kind in ('flagged', 'veto', 'regroup'):
                totals = Counter()
                for n in names:
                    totals.update(audit[n][arm][kind])
                print(prefix, arm, kind, 'hits/rows, late, unmatched, per hour',
                      totals['hits'], rows, totals['late'], totals['false'],
                      round(totals['false'] * 3600 / seconds, 3))
    print('Remote distinct rows', sum(audit[n]['rows'] for n in remote))
    for arm in ('gap', 'level'):
        totals = Counter()
        for n in remote:
            totals.update(audit[n][arm])
        print(arm, json.dumps(totals, sort_keys=True))


if args.faults:
    fault_summary(json.loads(args.faults.read_text()))
