"""Download the pinned S63W (Watkins, Internet Archive item wmmsdb) inputs and check SHA-256.

usage: python3 -I fetch.py MANIFEST D [--seed DIR ...] [--check-only]

MANIFEST lines are `sha256  file  url`. Each file ends up in D only if its SHA-256 matches.
A file already in D with the right hash is kept. With --seed, a local copy with the right
hash is copied instead of downloaded. --check-only downloads nothing and reports.
Standard library only. Exit status 1 if any file is missing or differs.
The audio and catalogue are for personal or academic use only (WHOI terms): keep D outside
any repository and never repost them.
"""
import hashlib
import os
import shutil
import sys
import time
import urllib.request


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def download(url, dest):
    part = dest + '.part'
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'whales2human-replay/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r, open(part, 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 20)
            os.replace(part, dest)
            return True
        except Exception as e:  # network errors: retry with backoff
            print('retry', os.path.basename(dest), attempt + 1, repr(e)[:100], flush=True)
            time.sleep(3 + 5 * attempt)
    if os.path.exists(part):
        os.remove(part)
    return False


def main(argv):
    man, D = argv[1], argv[2]
    seeds, check_only, i = [], False, 3
    while i < len(argv):
        if argv[i] == '--seed':
            seeds.append(argv[i + 1]); i += 2
        elif argv[i] == '--check-only':
            check_only = True; i += 1
        else:
            raise SystemExit('unknown argument ' + argv[i])
    os.makedirs(D, exist_ok=True)
    rows = [l.split() for l in open(man) if l.strip() and not l.startswith('#')]
    ok = bad = fetched = seeded = 0
    t0 = time.time()
    for h, name, url in rows:
        dest = os.path.join(D, name)
        if os.path.exists(dest) and sha256(dest) == h:
            ok += 1; continue
        if check_only:
            print('MISSING' if not os.path.exists(dest) else 'DIFFERS', name); bad += 1; continue
        src = next((os.path.join(s, name) for s in seeds if os.path.exists(os.path.join(s, name))), None)
        if src is not None and sha256(src) == h:
            shutil.copyfile(src, dest); seeded += 1
        elif not download(url, dest):
            print('FAILED', name, url); bad += 1; continue
        else:
            fetched += 1
        if sha256(dest) != h:
            print('HASH MISMATCH', name); os.remove(dest); bad += 1; continue
        ok += 1
        if (fetched + seeded) % 20 == 0:
            print('progress', ok, 'of', len(rows), round(time.time() - t0), 's', flush=True)
    print(f'verified {ok}/{len(rows)} (downloaded {fetched}, copied from seed {seeded}, failed {bad})')
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
