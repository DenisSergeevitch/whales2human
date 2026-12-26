"""Remove already-seen DOIs from the DataCite enumeration and apply the plan's keyword filter.

Usage:
  python3 -I residual.py --records records.jsonl --repo-commit COMMIT --data-dir DATA --out DIR

--repo-commit: the plan commit; the repository text is read from `git ls-tree` of that commit.
--data-dir: the shared data folder holding the saved issue thread, open-PR list and earlier screens' raw replies.
Writes DIR/summary.json, DIR/residual.tsv (every residual record with its filter flags) and DIR/candidates.tsv.
"""
import argparse
import json
import os
import re
import subprocess

DOI_RE = re.compile(r'10\.\d{4,9}/[^\s"\'<>()\[\]{}|,;\\`]+', re.I)
ZEN_RE = re.compile(r'zenodo[./:-]?(?:org/(?:records?|deposit)/|)(\d{5,9})', re.I)
FIG_RE = re.compile(r'figshare\.(?:\d+|com/[^\s"]*?/)(\d{6,9})', re.I)
TEXT_EXT = ('.md', '.tsv', '.txt', '.json', '.py', '.csv', '.sha256')
DATA_ITEMS = ['issue1062-comments-data-lane.json', 'tmp-data-lane-issue1062.json',
              'tmp-data-lane-issue1062-comments.json', 'tmp-datawho-issue1062.json',
              'open-prs.tsv', 'open_prs.json', 'archive-screen-2', 'data-captive-callers',
              'caller-truth-screen', 'caller-truth-screen-2', 'caller-truth-screen-review',
              'caller-located']
DATA_PREFIXES = ('tmp-data-lane-', 'tmp-datawho-')

SOUND = re.compile(r'call|whistle|coda|vocal|acoustic|sound|audio|click|hydrophone|recording|echolocat')
TWO = re.compile(r'simultaneous|concurrent|synchron|pair|dyad|mother.calf|mother and calf|group member|conspecific|'
                 r'both animals|two (?:whales|animals|individuals|tags)|multiple (?:tags|animals|individuals|whales)|'
                 r'array|localiz|localis|track')
MOVE = re.compile(r'tag|acousonde|depth|dive|acceleromet|movement|biologg|bio-logg|kinematic|position|gps')
EXCL = re.compile(r'stranding|necropsy|tissue|genetic|genom|microsatellite|isotope|skull|tooth|teeth|contaminant')
TWO_STRICT = re.compile(r'simultaneous|concurrent|synchron|paired|pair of|dyad|mother.calf|mother and calf|group member|'
                        r'both animals|two (?:whales|animals|individuals|tags)|multiple (?:tags|animals|individuals|whales)')
STRIP = '.)]}>,;:\'"'


def norm(doi):
    doi = doi.lower().rstrip(STRIP)
    doi = re.sub(r'\.v\d+$', '', doi)  # figshare version suffix
    return doi


def harvest(text, dois, zen, fig):
    for m in DOI_RE.finditer(text):
        dois.add(norm(m.group(0)))
    for m in ZEN_RE.finditer(text):
        zen.add(m.group(1))
    for m in FIG_RE.finditer(text):
        fig.add(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--records', required=True)
    ap.add_argument('--repo-commit', required=True)
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    dois, zen, fig = set(), set(), set()
    n_repo = 0
    paths = subprocess.run(['git', 'ls-tree', '-r', '--name-only', a.repo_commit], capture_output=True,
                           text=True, check=True).stdout.split('\n')
    paths = [p for p in paths if p.endswith(TEXT_EXT)]
    # one cat-file batch call reads every file at the plan commit
    inp = ''.join('%s:%s\n' % (a.repo_commit, p) for p in paths).encode()
    out = subprocess.run(['git', 'cat-file', '--batch'], input=inp, capture_output=True, check=True).stdout
    harvest(out.decode('utf-8', 'replace'), dois, zen, fig)
    n_repo = len(paths)
    n_data = 0
    for item in sorted(os.listdir(a.data_dir)):
        if item not in DATA_ITEMS and not item.startswith(DATA_PREFIXES):
            continue
        p = os.path.join(a.data_dir, item)
        files = [p] if os.path.isfile(p) else [os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs]
        for fp in files:
            if os.path.getsize(fp) > 50_000_000:
                continue
            with open(fp, 'rb') as f:
                t = f.read().decode('utf-8', 'replace')
            # JSON replies escape slashes; undo that before matching
            harvest(t.replace('\\/', '/'), dois, zen, fig)
            n_data += 1
    recs = [json.loads(l) for l in open(a.records)]
    rows, counts = [], {'records': len(recs)}
    seen_n = 0
    for r in recs:
        ids = {norm(r['doi'])}
        for rel, rid in r['related']:
            if rel in ('IsVersionOf', 'HasVersion', 'IsIdenticalTo', 'IsSupplementTo') and rid.startswith('10.'):
                ids.add(norm(rid))
        nums = set()
        for i in ids:
            m = re.match(r'10\.5281/zenodo\.(\d+)$', i)
            if m:
                nums.add(('z', m.group(1)))
            m = re.match(r'10\.6084/m9\.figshare\.(\d+)$', i)
            if m:
                nums.add(('f', m.group(1)))
        seen = bool(ids & dois) or any((k == 'z' and n in zen) or (k == 'f' and n in fig) for k, n in nums)
        title = ' '.join(r['titles']).lower()
        text = ' '.join(r['titles'] + r['descriptions'] + r['subjects']).lower()
        f_sound, f_two, f_move = bool(SOUND.search(text)), bool(TWO.search(text)), bool(MOVE.search(text))
        f_excl = bool(EXCL.search(title)) and not SOUND.search(title)
        cand = f_sound and f_two and f_move and not f_excl
        strict = cand and bool(TWO_STRICT.search(text))
        if seen:
            seen_n += 1
        rows.append((r['doi'], seen, f_sound, f_two, f_move, f_excl, cand, strict, r.get('client') or '',
                     str(r.get('year') or ''), (r['titles'][0] if r['titles'] else '').replace('\t', ' ').replace('\n', ' ')[:200]))
    res = [x for x in rows if not x[1]]
    cands = [x for x in res if x[6]]
    strict = [x for x in cands if x[7]]
    counts.update({'repo_files_read': n_repo, 'data_files_read': n_data, 'seen_dois': len(dois),
                   'seen_zenodo_ids': len(zen), 'seen_figshare_ids': len(fig), 'already_seen': seen_n,
                   'residual': len(res), 'candidates': len(cands), 'candidates_strict': len(strict),
                   'screened_set': 'all candidates' if len(cands) <= 60 else 'strict candidates only'})
    # recall check named in the plan
    known = ['10.5281/zenodo.7991775', '10.6084/m9.figshare.15050277', '10.5281/zenodo.13333019',
             '10.5281/zenodo.13328931', '10.5281/zenodo.13308835']
    got = {norm(r['doi']) for r in recs}
    rel = {norm(rid) for r in recs for _, rid in r['related']}
    counts['recall_known'] = {k: ('record' if k in got else ('related only' if k in rel else 'missing')) for k in known}
    os.makedirs(a.out, exist_ok=True)
    hdr = 'doi\talready_seen\tsound\ttwo\tmove\texcluded\tcandidate\tstrict\tclient\tyear\ttitle\n'
    with open(os.path.join(a.out, 'residual.tsv'), 'w') as f:
        f.write(hdr)
        for x in sorted(res):
            f.write('\t'.join(str(int(v)) if isinstance(v, bool) else v for v in x) + '\n')
    with open(os.path.join(a.out, 'candidates.tsv'), 'w') as f:
        f.write(hdr)
        for x in sorted(cands):
            f.write('\t'.join(str(int(v)) if isinstance(v, bool) else v for v in x) + '\n')
    with open(os.path.join(a.out, 'summary.json'), 'w') as f:
        json.dump(counts, f, indent=1)
    print(json.dumps(counts, indent=1))


if __name__ == '__main__':
    main()
