"""Audit matched cases with group identifiers. See README for the CSV contract."""
import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import audit, number, read_csv


def display(result):
    print('mode', result['mode'], 'margin', result['margin'])
    print('cases', result['cases'], 'groups', len(result['groups']),
          'better', result['better'], 'worse', result['worse'], 'tied', result['tied'])
    for kind in ('per_case', 'per_group'):
        row = result[kind]
        print(kind, 'reference', row['reference'], 'candidate', row['candidate'],
              'gain', row['gain'])
        omitted = row['erase']
        if omitted is None:
            print('  above margin in every nonempty subset')
        else:
            print('  minimum removals', len(omitted), 'witness', repr(omitted))
    print('group | n | better | worse | tied | mean gain | case gain without | group gain without')
    for key, g in result['groups'].items():
        print(repr(key), g['cases'], g['better'], g['worse'], g['tied'], g['gain'],
              result['per_case']['omit'][key]['gain'],
              result['per_group']['omit'][key]['gain'], sep=' | ')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--mode', required=True, choices=('hits', 'loss'))
    parser.add_argument('--margin', default='0', help='strict advantage required, decimal')
    parser.add_argument('--json', action='store_true', help='keep exact ratios as strings')
    args = parser.parse_args()
    try:
        with args.file.open('r', encoding='utf-8-sig', newline='') as stream:
            result = audit(read_csv(stream, args.mode), number(args.margin))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    result['mode'] = args.mode
    if args.json:
        print(json.dumps(dict(schema=1, **result), sort_keys=True, default=str))
    else:
        display(result)


if __name__ == '__main__':
    main()
