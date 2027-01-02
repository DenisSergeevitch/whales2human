#!/usr/bin/env python3
"""How often were the recordings behind a plan used before, and do table rows come from little-used ones?

  python3 -I tools/source_wear.py S01 S19A S06     earlier uses of each source
  python3 -I tools/source_wear.py plan.md          the same for every source a plan names
  python3 -I tools/source_wear.py --list 20        described sources used least
  python3 -I tools/source_wear.py --count          recount the tables in tools/source-wear.md from the CSV files
  python3 -I tools/source_wear.py --rebuild REF    rebuild source-wear.csv from git history up to REF

A use is a merged pull request with a row in the SOURCES.md use log that names the source ID. Few uses are not a mark of
quality: see tools/source-wear.md. source-kinds.csv says which IDs are recordings (R) by two readers. Exit code 2 if no
source is found. A new ID can hold old recordings: check "Which recordings overlap" in SOURCES.md. Standard library and
git only. Only --rebuild writes a file."""
import argparse, collections, csv, re, subprocess, sys
from datetime import datetime, timezone
from math import comb, erfc, sqrt
from pathlib import Path
WORN = 25
ROOT = Path(__file__).resolve().parents[1]
TABLE, GRADES, KINDS = (ROOT / 'tools' / x for x in ('source-wear.csv', 'source-wear-rows.csv', 'source-kinds.csv'))

def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True, check=True).stdout

def entries(text):
    """Source ID in capitals -> title, for every entry of the ledger."""
    return {m[1].upper(): m[2] for m in re.finditer(r'^## (S-?[A-Za-z0-9][\w-]*)(?:[ \t]+(.*))?$', text, re.M)}

def resolve(anchor, ids):
    """The longest ledger ID that a link anchor starts with, whole words only: s-azores-echo-surface -> S-AZORES-ECHO."""
    w = anchor.upper().split('-')
    return next((x for n in range(len(w), 0, -1) if (x := '-'.join(w[:n])) in ids), None)

def use_log(text):
    """Pull request number -> source IDs its use-log rows link or put in square brackets. Full IDs, checked against the ledger."""
    ids = entries(text)
    log = text[text.find('\n## Use log') + 1:]; log = log[:log.find('\n## ', 10)]; rows = {}
    for l in log.split('\n'):
        c = re.split(r'(?<!\\)\|', l)
        if not l.startswith('| 2026-') or len(c) < 4: continue
        m = re.search(r'/pull/(\d+)', c[2]) or re.search(r'#(\d+)', c[2])
        if not m: continue
        s = rows.setdefault(int(m[1]), set())
        s |= {resolve(x, ids) for x in re.findall(r'\]\((?:SOURCES\.md)?#([\w-]+)\)', l, re.I)} - {None}
        s |= {x.upper() for x in re.findall(r'\[(S[\w-]+)\]', l)} & set(ids)
    return rows

def kinds():
    """Three sets of IDs: with an entry, recordings by both readers, recordings by at least one."""
    K = [r.values() for r in csv.DictReader(KINDS.open())]; K = [tuple(r) for r in K]
    return {i for i, *_ in K}, {i for i, a, b in K if a == b == 'R'}, {i for i, a, b in K if 'R' in (a, b)}

def table_links(text):
    i = text.find('## Discoveries so far'); t = text[i:text.find('## How to join', i)] if i >= 0 else ''
    return [m[1] for l in t.split('\n') if (m := re.match(r'^\| \[.*?\]\((discoveries/[^)#]+|theories/[^)#]+)', l))]

def rebuild(ref):
    born = {}
    for l in git('log', '--first-parent', '--reverse', '--format=%H %s', ref, '--', 'README.md').splitlines():
        h, s = l.split(' ', 1); m = re.search(r'#(\d+)', s)
        for x in table_links(git('show', f'{h}:README.md')): born.setdefault(x, int(m[1]) if m else None)
    new = {n for n in born.values() if n}; rows = use_log(git('show', f'{ref}:SOURCES.md')); K = kinds(); used = [collections.Counter() for _ in K]; out = []
    for l in git('log', '--first-parent', '--reverse', '--format=%cI %s', ref).splitlines():
        m = re.match(r'(\S+) Merge pull request #(\d+) from ([^/]+)/', l)
        if not m or not rows.get(int(m[2])): continue
        s = [rows[int(m[2])] & k for k in K]; del rows[int(m[2])]
        out.append([m[2], datetime.fromisoformat(m[1]).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), m[3].lower(), *(min((u[x] for x in q), default='') for u, q in zip(used, s)), len(s[1]), int(int(m[2]) in new)])
        for u, q in zip(used, s): u.update(q)
    with TABLE.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow('pr merged owner least_any_id least_recording least_recording_one_reader recordings new_row'.split()); w.writerows(out)
    print(len(born), 'rows ever,', len(new), 'from a pull request,', sum(r[-1] for r in out), 'of these name a source;', len(out), 'pull requests written')

def fisher(a, n, b, m):
    N, K = n + m, a + b; p = lambda x: comb(n, x) * comb(m, K - x) / comb(N, K); q = p(a)
    return sum(p(x) for x in range(max(0, K - m), min(K, n) + 1) if p(x) <= q * (1 + 1e-9))

def cells(X, c):
    """Rows and pull requests: with a source under WORN earlier uses, then without one."""
    f, w = [t['new_row'] for t in X if t[c] < WORN], [t['new_row'] for t in X if t[c] >= WORN]
    return sum(f), len(f), sum(w), len(w)

def inside(groups):
    """Two-sided p of the difference, compared only inside groups (Mantel-Haenszel, continuity 0.5)."""
    d = v = 0
    for a, n, b, m in groups:
        t, k = n + m, a + b
        if n and m and k: d += a - n * k / t; v += n * m * k * (t - k) / t / t / (t - 1)
    return erfc(max(0, abs(d) - .5) / sqrt(2 * v)) if v else 1

def count():
    T = [{k: (v if k in ('merged', 'owner') else int(v) if v else None) for k, v in r.items()} for r in csv.DictReader(TABLE.open())]
    def split(X, key, c):
        g = collections.defaultdict(list)
        for t in X: g[key(t)].append(t)
        return [cells(x, c) for x in g.values()]
    for c, name in (('least_recording', 'recordings, both readers (main)'), ('least_recording_one_reader', 'recordings, at least one reader'), ('least_any_id', 'any source ID with an entry')):
        X = [t for t in T if t[c] is not None]; print(f'\n{name}; {len(T) - len(X)} pull requests name none')
        for who, Y in (('everybody', X), ('without @abarsegov', [t for t in X if t['owner'] != 'abarsegov'])):
            a, n, b, m = cells(Y, c); print(f'  {who:20s} under {WORN}: {a}/{n} = {100 * a / n:.2f}%   {WORN} or more: {b}/{m} = {100 * b / m:.2f}%   pooled p {fisher(a, n, b, m):.2g}   inside persons p {inside(split(Y, lambda t: t["owner"], c)):.2g}')
        for match, key in (('person', lambda t: t['owner']), ('person and day', lambda t: (t['owner'], t['merged'][:10])), ('person, day, number of recordings', lambda t: (t['owner'], t['merged'][:10], t['recordings']))):
            G = [g for g in split(X, key, c) if g[1] and g[3]]; h = [g[1] * g[3] / (g[1] + g[3]) for g in G]
            print(f'  matched on {match:34s} rows with a partner {sum(g[0] + g[2] for g in G):2d}   difference {100 * sum(w * (g[0] / g[1] - g[2] / g[3]) for w, g in zip(h, G)) / sum(h):+.2f} points   p {inside(G):.2g}')
    print('\nREADME rows by our reading:', dict(collections.Counter(r['kind'] + (' ' + r['standing']).rstrip() for r in csv.DictReader(GRADES.open()))))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('what', nargs='*'); a.add_argument('--list', type=int); a.add_argument('--count', action='store_true'); a.add_argument('--rebuild', metavar='REF')
    o = a.parse_args()
    if o.rebuild: return rebuild(o.rebuild)
    if o.count: return count()
    text = (ROOT / 'SOURCES.md').read_text(encoding='utf-8'); used = collections.Counter(s for v in use_log(text).values() for s in v)
    name = entries(text)
    if o.list:
        for s in sorted((s for s in name if used[s]), key=lambda s: (used[s], s))[:o.list]: print(f'{used[s]:5d}  {s:10s} {(name[s] or "")[:80]}')
        return 0
    ids = []
    for w in o.what:
        p = Path(w); ids += re.findall(r'(?<![\w-])S-?[A-Z0-9][A-Z0-9-]*\b', p.read_text(encoding='utf-8')) if p.is_file() else [w.upper()]
    ids = [s for s in dict.fromkeys(ids) if s in name]
    if not ids: print('no source ID of SOURCES.md found', file=sys.stderr); return 2
    kind = {r['source']: r['reader_1'] + r['reader_2'] for r in csv.DictReader(KINDS.open())}; word = {'RR': 'recording', 'NN': 'other', '': 'not sorted'}
    for s in sorted(ids, key=lambda s: used[s]): print(f'{used[s]:5d} earlier uses  {word.get(kind.get(s, ""), "unclear"):10s}  {s:10s} {(name.get(s) or "")[:70]}')
    return 0

if __name__ == '__main__': sys.exit(main())
