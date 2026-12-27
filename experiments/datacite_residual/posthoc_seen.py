"""POST HOC, 2026-12-26, after a check of the corrected page. What "already seen" rests on.

residual.py and its outputs are unchanged. This script applies its matching rule (imported from it) to each source
of the already-seen set on its own:
  repository    text files of the repository at the plan commit (public)
  lists         the saved issue #1062 thread and the saved lists of open pull requests
  replies       saved raw replies of this owner's earlier searches, which exist only in the data folder
It also looks for the records seen through the replies alone in the text files of the branches given by --branch.
A record named in one of these places was returned or mentioned there. That does not mean anyone assessed it.

Usage:
  python3 -I posthoc_seen.py --records records.jsonl --repo-commit COMMIT --data-dir DATA \
      [--branch 3256=COMMIT ...] --out OUTDIR
Writes OUTDIR/posthoc_seen.json and OUTDIR/posthoc_seen.tsv (one row for each of the 657 records).
"""
import argparse
import collections
import csv
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from posthoc_screen import CETACEAN  # noqa: E402
from residual import DATA_ITEMS, DATA_PREFIXES, TEXT_EXT, harvest, norm  # noqa: E402

SAME = ('IsVersionOf', 'HasVersion', 'IsIdenticalTo', 'IsSupplementTo')


def from_commit(commit):
    paths = subprocess.run(['git', 'ls-tree', '-r', '--name-only', commit], capture_output=True, text=True,
                           check=True).stdout.split('\n')
    ask = ''.join('%s:%s\n' % (commit, p) for p in paths if p.endswith(TEXT_EXT)).encode()
    text = subprocess.run(['git', 'cat-file', '--batch'], input=ask, capture_output=True, check=True).stdout
    found = (set(), set(), set())
    harvest(text.decode('utf-8', 'replace'), *found)
    return found


def from_data(folder, want_lists):
    found, n = (set(), set(), set()), 0
    for item in sorted(os.listdir(folder)):
        if item not in DATA_ITEMS and not item.startswith(DATA_PREFIXES):
            continue
        if ('issue' in item or item in ('open-prs.tsv', 'open_prs.json')) != want_lists:
            continue
        p = os.path.join(folder, item)
        for fp in [p] if os.path.isfile(p) else [os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs]:
            if os.path.getsize(fp) > 50_000_000:
                continue
            with open(fp, 'rb') as f:
                harvest(f.read().decode('utf-8', 'replace').replace('\\/', '/'), *found)
            n += 1
    return found, n


def named(rec, found):
    """The rule of residual.py: the DOI, a version or twin DOI, or its Zenodo or figshare number."""
    ids = {norm(rec['doi'])} | {norm(i) for rel, i in rec['related'] if rel in SAME and i.startswith('10.')}
    if ids & found[0]:
        return True
    for i in ids:
        z = re.match(r'10\.5281/zenodo\.(\d+)$', i)
        g = re.match(r'10\.6084/m9\.figshare\.(\d+)$', i)
        if (z and z.group(1) in found[1]) or (g and g.group(1) in found[2]):
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--records', required=True)
    ap.add_argument('--repo-commit', required=True)
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--branch', action='append', default=[], help='PR=COMMIT')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    recs = [json.loads(line) for line in open(a.records)]
    repo = from_commit(a.repo_commit)
    lists, n_lists = from_data(a.data_dir, True)
    replies, n_replies = from_data(a.data_dir, False)
    branches = [b.split('=') for b in a.branch]
    pulls = {pr: from_commit(commit) for pr, commit in branches}
    rows = []
    for r in recs:
        where = [k for k, s in (('repository', repo), ('lists', lists), ('replies', replies)) if named(r, s)]
        title = re.sub(r'\s+', ' ', r['titles'][0] if r['titles'] else '')[:200]
        rows.append({'doi': r['doi'], 'seen': bool(where), 'where': where,
                     'pulls': [pr for pr, _ in branches if named(r, pulls[pr])], 'title': title,
                     'cetacean': bool(CETACEAN.search(' '.join(r['titles'])))})
    rows.sort(key=lambda x: x['doi'])
    with open(os.path.join(HERE, 'out', 'residual.tsv')) as f:
        res = {x['doi'] for x in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
    assert {x['doi'] for x in rows if not x['seen']} == res, 'the split does not reproduce residual.tsv'

    def tell(sel):
        return {'records': len(sel), 'distinct_titles': len({x['title'] for x in sel}),
                'titles_naming_cetacean_or_dtag': sum(x['cetacean'] for x in sel)}

    seen = [x for x in rows if x['seen']]
    public = [x for x in seen if 'repository' in x['where'] or 'lists' in x['where']]
    private = [x for x in seen if x['where'] == ['replies']]
    out = {'label': 'post hoc', 'repo_commit': a.repo_commit, 'branches': dict(branches),
           'files_read': {'lists': n_lists, 'replies': n_replies}, 'enumeration': tell(rows), 'already_seen': tell(seen),
           'by_place': dict(sorted(collections.Counter(' + '.join(x['where']) for x in seen).items())),
           'named_in_repository': tell([x for x in seen if 'repository' in x['where']]),
           'named_in_lists_but_not_repository': tell([x for x in public if 'repository' not in x['where']]),
           'named_only_in_saved_replies': tell(private),
           'of_these_named_in_no_file_of_the_branches': tell([x for x in private if not x['pulls']]),
           'residual': len(rows) - len(seen),
           'residual_with_the_repository_alone': sum('repository' not in x['where'] for x in rows)}
    with open(os.path.join(a.out, 'posthoc_seen.tsv'), 'w') as f:
        f.write('doi\talready_seen\tnamed_in\tnamed_in_branch_of_pr\ttitle_names_cetacean_or_dtag\ttitle\n')
        for x in rows:
            f.write('\t'.join([x['doi'], str(int(x['seen'])), ', '.join(x['where']) or '-', ', '.join(x['pulls']) or '-',
                               str(int(x['cetacean'])), x['title']]) + '\n')
    with open(os.path.join(a.out, 'posthoc_seen.json'), 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
